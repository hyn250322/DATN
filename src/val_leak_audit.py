"""Kiểm tra rò rỉ train–val bằng đặc trưng của mô hình (Phần B sau baseline). Không xóa ảnh.

- Đặc trưng: lớp trước phân loại của best.pt (src/infer_common.py), chuẩn hóa L2.
- Mỗi ảnh val: cos_max = cosine lớn nhất tới ảnh train CÙNG lớp (+ ảnh train gần nhất);
  cos_max_khac_lop = cosine lớn nhất tới ảnh train KHÁC lớp.
- Ngưỡng tau (--tau_mode):
    p90_khac_lop (mặc định): tau = bách phân vị 90 của cos_max_khac_lop trên toàn val. Ý nghĩa: ảnh val có
      ảnh train cùng lớp giống nó hơn mức mà 90% ảnh val đạt được với ảnh train gần nhất của lớp KHÁC
      -> xếp "val_de" (gần như đã thấy khi train).
    fixed: tau = --tau_fixed (vd. 0.95).
  Báo cáo luôn kèm số liệu cho cả hai cách.
- val_kho = cos_max < tau, val_de = cos_max >= tau. Báo top-1/top-3/macro-F1 trên từng phần và theo bộ nguồn.
- Đầu ra: data_meta/val_audit.csv (chỉ khi chạy đủ, không --max_samples), <run_dir>/audit/ (báo cáo, hình,
  ảnh ghép cặp val–train), docs/val_leak_audit.md (chỉ khi chạy đủ).

Chạy (Kaggle): python src/val_leak_audit.py --run_dir /kaggle/working/runs/baseline-mnv3 --data_roots <ROOTS>
Thử local:     python -I src/val_leak_audit.py --run_dir runs/baseline-mnv3 --max_samples 300 --num_workers 2
"""
import argparse
import csv
import json
import random
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))  # chạy được với python -I
from data_common import ROOT, load_split_rows, resolve_path, subsample
from infer_common import cached_extract, load_model, pick_device, resolve_roots

AUDIT_CSV = ROOT / "data_meta/val_audit.csv"
DOC = ROOT / "docs/val_leak_audit.md"


def l2n(x):
    return x / np.maximum(np.linalg.norm(x, axis=1, keepdims=True), 1e-12)


def nn_same_other(fv, yv, ft, yt, chunk=256):
    """-> cos_max cùng lớp, chỉ số train gần nhất cùng lớp, cos_max khác lớp."""
    n = len(fv)
    same, arg, other = np.full(n, -1.0, np.float32), np.full(n, -1, np.int64), np.full(n, -1.0, np.float32)
    for s in range(0, n, chunk):
        sim = fv[s:s + chunk] @ ft.T
        m = yv[s:s + chunk, None] == yt[None, :]
        a = np.where(m, sim, -2.0)
        arg[s:s + chunk] = a.argmax(1)
        same[s:s + chunk] = a.max(1)
        other[s:s + chunk] = np.where(m, -2.0, sim).max(1)
    return same, arg, other


def scores(y, logits):
    import warnings
    from sklearn.metrics import f1_score
    warnings.filterwarnings("ignore", module="sklearn")
    if len(y) == 0:
        return {"n": 0, "top1": None, "top3": None, "macro_f1": None}
    top3 = np.argsort(-logits, 1)[:, :3]
    pred = top3[:, 0]
    return {"n": int(len(y)), "top1": float((pred == y).mean()), "top3": float((top3 == y[:, None]).any(1).mean()),
            # macro-F1 trên các lớp CÓ MẶT trong phần này (lớp vắng không tính 0)
            "macro_f1": float(f1_score(y, pred, average="macro", labels=sorted(set(y.tolist())), zero_division=0))}


def fmt(v):
    return "–" if v is None else f"{v:.4f}"


def main(argv=None):
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser()
    ap.add_argument("--run_dir", required=True)
    ap.add_argument("--checkpoint", default="best.pt")
    ap.add_argument("--data_roots")
    ap.add_argument("--device", default="auto")
    ap.add_argument("--batch_size", type=int, default=128)
    ap.add_argument("--num_workers", type=int, default=2)
    ap.add_argument("--max_samples", type=int, help="chạy thử: số ảnh train (val = 1/4)")
    ap.add_argument("--tau_mode", choices=["p90_khac_lop", "fixed"], default="p90_khac_lop")
    ap.add_argument("--tau_fixed", type=float, default=0.95)
    ap.add_argument("--seed", type=int, default=42)
    args = ap.parse_args(argv)

    run_dir = Path(args.run_dir)
    out = run_dir / "audit"
    out.mkdir(parents=True, exist_ok=True)
    device = pick_device(args.device)
    model, cfg, ck = load_model(run_dir, args.checkpoint, device)
    classes = ck["classes"]
    names = [c[1] for c in classes]
    lab = {c[0]: i for i, c in enumerate(classes)}
    roots = resolve_roots(cfg, args.data_roots)
    sp = load_split_rows()
    full = args.max_samples is None
    tr = subsample(sp["train"], args.max_samples, args.seed)
    va = subsample(sp["val"], None if full else max(1, args.max_samples // 4), args.seed)
    sfx = "" if full else f"_n{args.max_samples}"
    kw = dict(batch_size=args.batch_size, num_workers=args.num_workers)
    ft, _ = cached_extract(run_dir, "train" + sfx, tr, model, cfg, roots, device, **kw)
    fv, lv = cached_extract(run_dir, "val" + sfx, va, model, cfg, roots, device, **kw)
    yt = np.array([lab[r["class_id"]] for r in tr])
    yv = np.array([lab[r["class_id"]] for r in va])
    same, arg, other = nn_same_other(l2n(fv), yv, l2n(ft), yt)

    tau_p90 = float(np.quantile(other, 0.9))
    tau = tau_p90 if args.tau_mode == "p90_khac_lop" else args.tau_fixed
    de = same >= tau
    bos = sorted({r["bo_nguon"] for r in va}, key=lambda b: int(b[1:]))
    bo_arr = np.array([r["bo_nguon"] for r in va])

    # bảng phân bố cos_max theo bộ
    qs = [0.1, 0.25, 0.5, 0.75, 0.9]
    dist = []
    for bo in bos + ["Tất cả"]:
        m = np.ones(len(va), bool) if bo == "Tất cả" else bo_arr == bo
        dist.append((bo, int(m.sum()), np.quantile(same[m], qs), np.quantile(other[m], qs),
                     float((same[m] >= tau_p90).mean()), float((same[m] >= args.tau_fixed).mean()),
                     float((same[m] > other[m]).mean())))

    # chỉ số theo phần
    parts = {"val_kho": ~de, "val_de": de, "toàn bộ val": np.ones(len(va), bool)}
    res = {p: scores(yv[m], lv[m]) for p, m in parts.items()}
    res_bo = {(p, bo): scores(yv[m & (bo_arr == bo)], lv[m & (bo_arr == bo)])
              for p, m in parts.items() for bo in bos}
    alt = {}  # kết quả với cách chọn tau còn lại
    for name, t in (("p90_khac_lop", tau_p90), (f"fixed {args.tau_fixed}", args.tau_fixed)):
        d = same >= t
        alt[name] = (t, scores(yv[~d], lv[~d]), scores(yv[d], lv[d]))

    # lưu danh sách
    rows_out = [{"image_id": r["image_id"], "bo_nguon": r["bo_nguon"], "class_id": r["class_id"],
                 "cos_max": f"{same[k]:.4f}", "anh_train_gan_nhat": tr[arg[k]]["image_id"],
                 "duong_dan_train_gan_nhat": tr[arg[k]]["duong_dan"], "cos_max_khac_lop": f"{other[k]:.4f}",
                 "phan": "val_de" if de[k] else "val_kho"} for k, r in enumerate(va)]
    csv_path = AUDIT_CSV if full else out / f"val_audit{sfx}.csv"
    with csv_path.open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows_out[0]))
        w.writeheader()
        w.writerows(rows_out)

    # hình phân bố + ảnh ghép cặp (val | train gần nhất)
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    fig, ax = plt.subplots(figsize=(9, 4.5))
    bins = np.linspace(min(0.0, float(other.min())), 1.0, 60)
    for bo in bos:
        ax.hist(same[bo_arr == bo], bins=bins, histtype="step", density=True, label=f"{bo} cùng lớp")
    ax.hist(other, bins=bins, histtype="stepfilled", alpha=0.25, density=True, color="gray", label="khác lớp (tất cả)")
    ax.axvline(tau_p90, color="red", ls="--", label=f"tau p90 khác lớp = {tau_p90:.3f}")
    ax.axvline(args.tau_fixed, color="black", ls=":", label=f"tau cố định = {args.tau_fixed}")
    ax.set_xlabel("cosine lớn nhất tới ảnh train")
    ax.set_ylabel("mật độ")
    ax.legend(fontsize=7)
    fig.tight_layout()
    fig.savefig(out / f"cos_hist{sfx}.png", dpi=130)
    plt.close(fig)
    from contact_sheet import make_sheet
    rng = random.Random(args.seed)
    for tag, mask in (("de", de), ("kho", ~de)):
        idx = [k for k in range(len(va)) if mask[k]]
        pick = rng.sample(idx, min(10, len(idx)))
        cells = []
        for k in pick:
            cells += [resolve_path(va[k], roots), resolve_path(tr[arg[k]], roots)]
        if cells:
            make_sheet(cells, out / f"pairs_{tag}{sfx}.jpg")
            (out / f"pairs_{tag}{sfx}.txt").write_text("\n".join(
                f"{2 * i + 1}/{2 * i + 2}\t{va[k]['image_id']}\t{tr[arg[k]]['image_id']}\tcos={same[k]:.4f}"
                for i, k in enumerate(pick)) + "\n", encoding="utf-8")

    L = ["# Kiểm tra rò rỉ val bằng đặc trưng", "",
         f"Run `{run_dir.name}`, checkpoint epoch {ck['epoch'] + 1}. Train {len(tr)} ảnh, val {len(va)} ảnh"
         + ("" if full else f" (**CHẠY THỬ --max_samples {args.max_samples}, không dùng để kết luận**)") + ".",
         "Đặc trưng = lớp trước phân loại (1280 chiều), chuẩn hóa L2; cosine tới ảnh train (cùng lớp / khác lớp).",
         "Lưu ý: mô hình đã được huấn luyện trên chính ảnh train, nên ảnh train nằm sát nhau trong không gian đặc "
         "trưng hơn bình thường; cos cao nghĩa là 'giống ảnh đã thấy khi train', không nhất thiết là ảnh trùng.",
         "Lưu ý 2: cách chia theo cos cùng lớp **tương quan với đúng/sai theo cách xây dựng** (ảnh có hàng xóm train "
         "cùng lớp rất gần thì mô hình thường đoán đúng), nên top-1 cao ở val_de không tự nó chứng minh rò rỉ. Ngưỡng "
         "cố định cao (vd. 0.95) gần nghĩa 'gần trùng' hơn; nên xem cả ảnh ghép cặp ở mục 6.", "",
         "## 1. Chọn ngưỡng tau", "",
         f"- Cách mặc định (`p90_khac_lop`): tau = bách phân vị 90 của cos_max_khac_lop (cosine lớn nhất của mỗi ảnh val "
         f"tới ảnh train **khác lớp**) = **{tau_p90:.4f}**.",
         f"- Cách thay thế: tau cố định = {args.tau_fixed}.",
         f"- Đang dùng: **{args.tau_mode} → tau = {tau:.4f}**. val_de = cos_max ≥ tau: {int(de.sum())} ảnh "
         f"({de.mean():.1%}); val_kho: {int((~de).sum())} ảnh.", "",
         "## 2. Phân bố cos_max theo bộ nguồn", "",
         "| Bộ | n | cos cùng lớp p10 / p25 / p50 / p75 / p90 | cos khác lớp p10 / p25 / p50 / p75 / p90 | "
         f"≥ tau p90 ({tau_p90:.3f}) | ≥ {args.tau_fixed} | cùng lớp > khác lớp |", "|---|---|---|---|---|---|---|"]
    for bo, n, qa, qb, f1_, f2_, f3_ in dist:
        L.append(f"| {bo} | {n} | {' / '.join(f'{v:.3f}' for v in qa)} | {' / '.join(f'{v:.3f}' for v in qb)} | "
                 f"{f1_:.1%} | {f2_:.1%} | {f3_:.1%} |")
    L += ["", f"Hình: `audit/cos_hist{sfx}.png`.", "",
          "## 3. Chỉ số trên val_kho / val_de (tau đang dùng)", "",
          "| Phần | n | top-1 | top-3 | macro-F1 |", "|---|---|---|---|---|"]
    L += [f"| {p} | {v['n']} | {fmt(v['top1'])} | {fmt(v['top3'])} | {fmt(v['macro_f1'])} |" for p, v in res.items()]
    L += ["", "macro-F1 tính trên các lớp có mặt trong từng phần.", "", "### Theo bộ nguồn", "",
          "| Bộ | val_kho n | val_kho top-1 | val_de n | val_de top-1 | toàn bộ top-1 |", "|---|---|---|---|---|---|"]
    for bo in bos:
        a, b, c = res_bo[("val_kho", bo)], res_bo[("val_de", bo)], res_bo[("toàn bộ val", bo)]
        L.append(f"| {bo} | {a['n']} | {fmt(a['top1'])} | {b['n']} | {fmt(b['top1'])} | {fmt(c['top1'])} |")
    L += ["", "## 4. So sánh hai cách chọn tau", "",
          "| Cách | tau | val_kho n | val_kho top-1 | val_kho macro-F1 | val_de n | val_de top-1 |", "|---|---|---|---|---|---|---|"]
    for name, (t, a, b) in alt.items():
        L.append(f"| {name} | {t:.4f} | {a['n']} | {fmt(a['top1'])} | {fmt(a['macro_f1'])} | {b['n']} | {fmt(b['top1'])} |")
    L += ["", "## 5. Theo lớp: tỉ lệ val_de", "", "| lớp | n val | val_de | % |", "|---|---|---|---|"]
    for i, nm in enumerate(names):
        m = yv == i
        if m.sum():
            L.append(f"| {nm} | {int(m.sum())} | {int(de[m].sum())} | {de[m].mean():.1%} |")
    L += ["", "## 6. Ảnh ghép để xem bằng mắt", "",
          f"`audit/pairs_de{sfx}.jpg`, `audit/pairs_kho{sfx}.jpg`: 10 cặp ngẫu nhiên (seed {args.seed}) mỗi phần; ô lẻ = "
          "ảnh val, ô chẵn kế tiếp = ảnh train cùng lớp gần nhất. Danh sách + cosine ở file .txt cùng tên.", "",
          f"Danh sách đầy đủ: `{csv_path.relative_to(ROOT) if csv_path.is_relative_to(ROOT) else csv_path}` "
          "(image_id, cos_max, anh_train_gan_nhat, phan, ...)."]
    text = "\n".join(L) + "\n"
    (out / f"val_leak_audit{sfx}.md").write_text(text, encoding="utf-8")
    if full:
        DOC.parent.mkdir(parents=True, exist_ok=True)  # gói Kaggle không có docs/
        DOC.write_text(text, encoding="utf-8")
    summary = {"tau_mode": args.tau_mode, "tau": tau, "tau_p90_khac_lop": tau_p90, "tau_fixed": args.tau_fixed,
               "n_val": len(va), "n_val_de": int(de.sum()), **{f"{p}_{k}": v[k] for p, v in res.items() for k in v}}
    (out / f"summary{sfx}.json").write_text(json.dumps(summary, ensure_ascii=False, indent=1), encoding="utf-8")
    print(text)
    print(f"ghi {csv_path}, {out}" + (f", {DOC}" if full else ""))


if __name__ == "__main__":
    main()
