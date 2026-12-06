"""Đánh giá mô hình trên tập VAL (không dùng test) -> runs/<run>/eval/ và docs/high_loss_review.md.

Đầu ra (trong <run_dir>/eval/):
  metrics.json, per_class.csv, per_source.csv, confusion_matrix.csv, confusion_matrix.png, top_confusions.csv,
  confusable_pairs.md (ma trận nhầm con + tỉ lệ nhầm cho các cặp trong cột cap_de_nham của classes.csv),
  val_predictions.csv, eval_report.md.
Cảnh báo nếu một bộ nguồn có độ chính xác >= --leak_warn (mặc định 0.99).
high_loss_review.md: 30 ảnh loss cao nhất mỗi lớp (chỉ để soát nhãn; không tự xóa/đổi nhãn).

Chạy: python -I src/eval_val.py --run_dir runs/<run_name>
Kaggle: python src/eval_val.py --run_dir /kaggle/working/runs/baseline --data_roots data_meta/data_roots_kaggle.json \
        --docs_dir /kaggle/working/runs/baseline
"""
import argparse
import csv
import json
import sys
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np
import torch

sys.path.insert(0, str(Path(__file__).resolve().parent))  # chạy được với python -I
from data_common import ROOT, ImageRows, build_transforms, load_roots, load_split_rows, resolve_path, subsample


def write_csv(path, header, rows):
    with Path(path).open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(header)
        w.writerows(rows)


def plot_cm(cm, names, out):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    norm = cm / np.maximum(cm.sum(1, keepdims=True), 1)
    fig, ax = plt.subplots(figsize=(13, 11))
    im = ax.imshow(norm, cmap="Blues", vmin=0, vmax=1)
    ax.set_xticks(range(len(names)), names, rotation=90, fontsize=8)
    ax.set_yticks(range(len(names)), names, fontsize=8)
    ax.set_xlabel("Dự đoán")
    ax.set_ylabel("Nhãn thật")
    ax.set_title("Ma trận nhầm lẫn trên val (chuẩn hóa theo hàng)")
    for i in range(len(names)):
        for j in range(len(names)):
            if cm[i, j]:
                ax.text(j, i, str(cm[i, j]), ha="center", va="center", fontsize=5,
                        color="white" if norm[i, j] > 0.5 else "black")
    fig.colorbar(im, ax=ax, fraction=0.03)
    fig.tight_layout()
    fig.savefig(out, dpi=150)
    plt.close(fig)


def main(argv=None):
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser()
    ap.add_argument("--run_dir", required=True)
    ap.add_argument("--checkpoint", default="best.pt")
    ap.add_argument("--data_roots", help="mặc định: data_roots trong config của run")
    ap.add_argument("--docs_dir", default=str(ROOT / "docs"))
    ap.add_argument("--device", default="auto")
    ap.add_argument("--batch_size", type=int, default=64)
    ap.add_argument("--num_workers", type=int)
    ap.add_argument("--max_samples", type=int, default=None, help="chạy thử: số ảnh val")
    ap.add_argument("--leak_warn", type=float, default=0.99)
    ap.add_argument("--top_loss", type=int, default=30)
    args = ap.parse_args(argv)

    import timm
    from sklearn.metrics import f1_score
    run_dir = Path(args.run_dir)
    out_dir = run_dir / "eval"
    out_dir.mkdir(parents=True, exist_ok=True)
    device = torch.device("cuda" if args.device == "auto" and torch.cuda.is_available()
                          else ("cpu" if args.device == "auto" else args.device))
    amp = device.type == "cuda"
    ck = torch.load(run_dir / args.checkpoint, map_location=device, weights_only=False)
    cfg, classes = ck["config"], ck["classes"]
    names = [c[1] for c in classes]
    cid_to_label = {c[0]: i for i, c in enumerate(classes)}
    model = timm.create_model(cfg["model"], pretrained=False, num_classes=len(classes))
    model.load_state_dict(ck["model"])
    model.to(device).eval()

    roots_path = Path(args.data_roots or cfg["data_roots"])
    roots = load_roots(roots_path if roots_path.is_absolute() else ROOT / roots_path)
    rows = subsample(load_split_rows()["val"], args.max_samples, cfg["seed"])
    dc = cfg["data_config"]
    ds = ImageRows([resolve_path(r, roots) for r in rows], [cid_to_label[r["class_id"]] for r in rows],
                   build_transforms(cfg["img_size"], dc["mean"], dc["std"], train=False))
    nw = args.num_workers if args.num_workers is not None else cfg["num_workers_cuda" if amp else "num_workers_cpu"]
    dl = torch.utils.data.DataLoader(ds, batch_size=args.batch_size, shuffle=False, num_workers=nw, pin_memory=amp)

    probs = np.zeros((len(rows), len(classes)), dtype=np.float32)
    with torch.no_grad():
        for k, (x, _, idx) in enumerate(dl, 1):
            with torch.autocast(device_type=device.type, dtype=torch.float16, enabled=amp):
                out = model(x.to(device, non_blocking=True))
            probs[idx.numpy()] = torch.softmax(out.float(), 1).cpu().numpy()
            if k % 20 == 0 or k == len(dl):
                print(f"đánh giá {k}/{len(dl)} batch", flush=True)
    y = np.array(ds.labels)
    pred = probs.argmax(1)
    top3 = np.argsort(-probs, 1)[:, :3]
    loss = -np.log(np.clip(probs[np.arange(len(y)), y], 1e-12, None))
    K = len(classes)
    cm = np.zeros((K, K), dtype=int)
    np.add.at(cm, (y, pred), 1)

    metrics = {"checkpoint": str(run_dir / args.checkpoint), "epoch": ck["epoch"] + 1, "n_val": int(len(y)),
               "top1": float((pred == y).mean()), "top3": float((top3 == y[:, None]).any(1).mean()),
               "macro_f1": float(f1_score(y, pred, average="macro", labels=list(range(K)), zero_division=0)),
               "val_loss": float(loss.mean())}
    per_class = []
    for i, (cid, nm, _) in enumerate(classes):
        n = int(cm[i].sum())
        per_class.append([cid, nm, n, int(cm[i, i]), round(cm[i, i] / n, 4) if n else ""])
    write_csv(out_dir / "per_class.csv", ["class_id", "ten_viet", "n_val", "dung", "do_chinh_xac"], per_class)
    by_src = defaultdict(lambda: [0, 0])
    for r, yy, pp in zip(rows, y, pred):
        by_src[r["bo_nguon"]][0] += 1
        by_src[r["bo_nguon"]][1] += int(yy == pp)
    per_src = []
    warn = []
    for bo in sorted(by_src, key=lambda b: int(b[1:])):
        n, c = by_src[bo]
        acc = c / n
        flag = acc >= args.leak_warn
        if flag:
            warn.append(f"{bo}: {acc:.2%} (n={n}) >= {args.leak_warn:.0%} — nghi rò rỉ/ảnh quá dễ, cần kiểm tra")
        per_src.append([bo, n, c, round(acc, 4), "CANH_BAO" if flag else ""])
    write_csv(out_dir / "per_source.csv", ["bo_nguon", "n_val", "dung", "do_chinh_xac", "canh_bao"], per_src)
    metrics["per_source_warning"] = warn
    write_csv(out_dir / "confusion_matrix.csv", ["that\\du_doan"] + names,
              [[names[i]] + cm[i].tolist() for i in range(K)])
    plot_cm(cm, names, out_dir / "confusion_matrix.png")
    off = [(int(cm[i, j]), i, j) for i in range(K) for j in range(K) if i != j and cm[i, j]]
    off.sort(reverse=True)
    top_conf = [[names[i], names[j], n, round(n / cm[i].sum(), 4)] for n, i, j in off[:15]]
    write_csv(out_dir / "top_confusions.csv", ["that", "du_doan", "so_anh", "ti_le_trong_lop_that"], top_conf)
    write_csv(out_dir / "val_predictions.csv",
              ["image_id", "bo_nguon", "duong_dan", "nhan", "du_doan", "p_nhan", "p_du_doan", "loss", "top3"],
              [[r["image_id"], r["bo_nguon"], r["duong_dan"], names[yy], names[pp], f"{probs[k, yy]:.4f}",
                f"{probs[k, pp]:.4f}", f"{loss[k]:.4f}", "|".join(names[t] for t in top3[k])]
               for k, (r, yy, pp) in enumerate(zip(rows, y, pred))])

    # cặp dễ nhầm (quy tắc 11): nhóm theo giá trị trong cap_de_nham
    groups = defaultdict(list)
    for i, (_, _, cap) in enumerate(classes):
        for g in filter(None, (cap or "").split("|")):
            groups[g.strip()].append(i)
    P = ["# Cặp dễ nhầm trên val", "",
         "Theo cột cap_de_nham của classes.csv. Ma trận con: hàng = nhãn thật, cột = dự đoán (chỉ trong nhóm) + "
         "'khác' (dự đoán ra lớp ngoài nhóm). Tỉ lệ nhầm trong nhóm = số ảnh của nhóm bị dự đoán sang lớp khác "
         "TRONG nhóm / tổng ảnh của nhóm. Chỉ báo số đo được.", ""]
    for g, idx in sorted(groups.items()):
        tot = sum(int(cm[i].sum()) for i in idx)
        within = sum(int(cm[i, j]) for i in idx for j in idx if i != j)
        P += [f"## {g}", "", "| thật \\ dự đoán | " + " | ".join(names[j] for j in idx) + " | khác | n |",
              "|---|" + "---|" * (len(idx) + 2)]
        for i in idx:
            other = int(cm[i].sum()) - sum(int(cm[i, j]) for j in idx)
            P.append(f"| {names[i]} | " + " | ".join(str(cm[i, j]) for j in idx) + f" | {other} | {int(cm[i].sum())} |")
        P += ["", f"Tỉ lệ nhầm trong nhóm: {within}/{tot} = {within / tot:.2%}" if tot else "Không có ảnh val.", ""]
        for i in idx:
            for j in idx:
                if i != j and cm[i].sum():
                    P.append(f"- {names[i]} → {names[j]}: {cm[i, j]}/{int(cm[i].sum())} = {cm[i, j] / cm[i].sum():.2%}")
        P.append("")
    (out_dir / "confusable_pairs.md").write_text("\n".join(P) + "\n", encoding="utf-8")

    # ảnh loss cao
    H = ["# Ảnh loss cao trên val (soát nhãn)", "",
         f"Run: {run_dir.name}, checkpoint epoch {ck['epoch'] + 1}. {args.top_loss} ảnh loss cao nhất mỗi lớp. "
         "Chỉ để soát nhãn sai — KHÔNG tự xóa hay đổi nhãn. Đặc biệt chú ý S9.", ""]
    for i, (cid, nm, _) in enumerate(classes):
        ks = [k for k in np.argsort(-loss) if y[k] == i][:args.top_loss]
        H += [f"## {cid} {nm} (n_val={int(cm[i].sum())}, S9 trong top: {sum(rows[k]['bo_nguon'] == 'S9' for k in ks)})", "",
              "| # | image_id | bộ | đường dẫn | nhãn | dự đoán | p(nhãn) | loss |", "|---|---|---|---|---|---|---|---|"]
        H += [f"| {n} | {rows[k]['image_id']} | {rows[k]['bo_nguon']} | {rows[k]['duong_dan']} | {nm} | "
              f"{names[pred[k]]} | {probs[k, i]:.3f} | {loss[k]:.3f} |" for n, k in enumerate(ks, 1)]
        H.append("")
    docs = Path(args.docs_dir)
    docs.mkdir(parents=True, exist_ok=True)
    (docs / "high_loss_review.md").write_text("\n".join(H) + "\n", encoding="utf-8")

    (out_dir / "metrics.json").write_text(json.dumps(metrics, ensure_ascii=False, indent=1), encoding="utf-8")
    R = ["# Đánh giá trên val", "", f"Run {run_dir.name}, epoch {metrics['epoch']}, n_val = {metrics['n_val']}.", "",
         f"- top-1: {metrics['top1']:.4f}", f"- top-3: {metrics['top3']:.4f}", f"- macro-F1: {metrics['macro_f1']:.4f}",
         f"- val loss: {metrics['val_loss']:.4f}", "", "## Theo bộ nguồn", "", "| Bộ | n | đúng | độ chính xác | |",
         "|---|---|---|---|---|", *[f"| {a} | {b} | {c} | {d} | {e} |" for a, b, c, d, e in per_src], "",
         "Cảnh báo: " + ("; ".join(warn) if warn else "không có bộ nào ≥ " + f"{args.leak_warn:.0%}."), "",
         "## Theo lớp", "", "| class_id | lớp | n | đúng | độ chính xác |", "|---|---|---|---|---|",
         *[f"| {a} | {b} | {c} | {d} | {e} |" for a, b, c, d, e in per_class], "",
         "## 15 cặp nhầm nhiều nhất", "", "| thật | dự đoán | số ảnh | tỉ lệ trong lớp thật |", "|---|---|---|---|",
         *[f"| {a} | {b} | {c} | {d:.2%} |" for a, b, c, d in top_conf], "",
         "Cặp dễ nhầm: xem confusable_pairs.md. Ma trận nhầm: confusion_matrix.csv / .png."]
    (out_dir / "eval_report.md").write_text("\n".join(R) + "\n", encoding="utf-8")
    print(json.dumps(metrics, ensure_ascii=False, indent=1))
    print(f"ghi {out_dir} và {docs / 'high_loss_review.md'}")
    return metrics


if __name__ == "__main__":
    main()
