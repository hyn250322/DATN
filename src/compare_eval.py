"""Đánh giá một run để so sánh mô hình (Việc 7). KHÔNG dùng test tự chụp, KHÔNG dùng de_danh của OOS.

Tập (cố định cho mọi mô hình):
  - val đầy đủ (6 210) và val_sạch = val bỏ ảnh gần trùng train (cos_max >= 0.95 theo data_meta/val_audit.csv, đặc trưng
    baseline-mnv3; quyết định sau Việc 8: val_sạch là số chính). Thêm: hai tập trên khi bỏ S4 và S12.
  - val_A / val_B và OOS_A / OOS_B: cùng cách chia (seed 42) như calibrate.py.
Chỉ số:
  - top-1 / top-3 / macro-F1 trên 4 tập; theo bộ nguồn và theo lớp trên val_sạch; cặp dễ nhầm (quy tắc 11).
  - Hiệu chỉnh: T khớp trên val_A_sạch; ECE (15 bin) + NLL trước/sau trên val_B_sạch (và val_B đầy đủ để tham khảo).
  - Từ chối: val_B_sạch vs OOS_B (trọng số theo tên): AUROC + FPR@TPR95 cho msp, energy, margin; tách OOS gần/xa.
Đầu ra: <run_dir>/compare/summary.json, per_class.csv.

Chạy: python -I src/compare_eval.py --run_dir runs/<run> [--data_roots ...]
"""
import argparse
import csv
import json
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))  # chạy được với python -I
from calibrate import at_tpr, auroc, ece, fit_temperature, nll, oos_weights, split_oos, split_val  # noqa: E402
from data_common import NEAR_DUP_COS, OOS, load_split_rows, load_val_near_dup, subsample  # noqa: E402
from infer_common import cached_extract, load_model, pick_device, resolve_roots  # noqa: E402
from metrics_common import cls_metrics, confusable_summary, confusion, scores, softmax  # noqa: E402

EXCL = ("S4", "S12")


def rej_block(s_in, s_out, w_out):
    if len(s_in) == 0 or len(s_out) == 0:
        return {"auroc": None, "fpr_at_tpr95": None}
    t = at_tpr(s_in, 0.95)
    return {"auroc": auroc(s_in, s_out, w_out), "fpr_at_tpr95": float((w_out * (s_out >= t)).sum() / w_out.sum())}


def main(argv=None):
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser()
    ap.add_argument("--run_dir", required=True)
    ap.add_argument("--checkpoint", default="best.pt")
    ap.add_argument("--data_roots")
    ap.add_argument("--device", default="auto")
    ap.add_argument("--batch_size", type=int, default=128)
    ap.add_argument("--num_workers", type=int, default=2)
    ap.add_argument("--max_samples", type=int, help="chạy thử: số ảnh val (OOS cũng ngần ấy); KHÔNG để kết luận")
    ap.add_argument("--seed", type=int, default=42)
    ap.add_argument("--near_dup_cos", type=float, default=NEAR_DUP_COS)
    args = ap.parse_args(argv)

    run_dir = Path(args.run_dir)
    full = args.max_samples is None
    sfx = "" if full else f"_n{args.max_samples}"
    device = pick_device(args.device)
    model, cfg, ck = load_model(run_dir, args.checkpoint, device)
    classes = ck["classes"]
    K = len(classes)
    lab = {c[0]: i for i, c in enumerate(classes)}
    roots = resolve_roots(cfg, args.data_roots)
    near = load_val_near_dup(args.near_dup_cos)

    va_all = load_split_rows()["val"]
    with OOS.open(encoding="utf-8-sig") as f:
        oos_all = [r for r in csv.DictReader(f) if r["split_oos"] == "oos_val"]  # KHÔNG dùng de_danh
    vsplit, osplit = split_val(va_all, args.seed), split_oos(oos_all, args.seed)
    va = subsample(va_all, args.max_samples, args.seed)
    oos = subsample(oos_all, args.max_samples, args.seed)
    kw = dict(batch_size=args.batch_size, num_workers=args.num_workers)
    _, lv = cached_extract(run_dir, "val" + ("" if full else f"_c{args.max_samples}"), va, model, cfg, roots, device, **kw)
    _, lo = cached_extract(run_dir, "oos_val" + sfx, oos, model, cfg, roots, device, **kw)

    yv = np.array([lab[r["class_id"]] for r in va])
    clean = np.array([r["image_id"] not in near for r in va])
    no412 = np.array([r["bo_nguon"] not in EXCL for r in va])
    A = np.array([vsplit[r["image_id"]] == "A" for r in va])
    B = ~A
    oB = np.array([osplit[r["image_id"]] == "B" for r in oos])
    gan = np.array([r["muc_gan"] == "gan" for r in oos])
    oname = np.array([r["ten_chuan"] for r in oos])

    res = {"run": run_dir.name, "model": cfg["model"], "label_smoothing": cfg.get("label_smoothing"),
           "epoch": ck["epoch"] + 1, "params": int(sum(p.numel() for p in model.parameters())),
           "chay_thu": None if full else args.max_samples, "near_dup_cos": args.near_dup_cos, "phan_loai": {}}
    for name, m in (("val_sach", clean), ("val_day_du", np.ones(len(va), bool)),
                    ("val_sach_khong_S4_S12", clean & no412), ("val_day_du_khong_S4_S12", no412)):
        res["phan_loai"][name] = cls_metrics(lv[m], yv[m], K)
    res["theo_bo_val_sach"] = {}
    for bo in sorted({r["bo_nguon"] for r in va}, key=lambda b: int(b[1:])):
        m = clean & np.array([r["bo_nguon"] == bo for r in va])
        res["theo_bo_val_sach"][bo] = cls_metrics(lv[m], yv[m], K)
    cm_c = confusion(yv[clean], lv[clean].argmax(1), K)
    cm_f = confusion(yv, lv.argmax(1), K)
    res["cap_de_nham_val_sach"] = confusable_summary(cm_c, classes)
    res["cap_de_nham_val_day_du"] = confusable_summary(cm_f, classes)

    # hiệu chỉnh: T trên val_A_sạch
    mA, mB = A & clean, B & clean
    T = fit_temperature(lv[mA], yv[mA])
    cal = {"T": T, "n_val_A_sach": int(mA.sum())}
    for name, m in (("val_B_sach", mB), ("val_B_day_du", B)):
        for tag, t in (("truoc", 1.0), ("sau", T)):
            p = softmax(lv[m] / t)
            cal[f"{name}_{tag}"] = {"n": int(m.sum()), "ece": ece(p.max(1), (p.argmax(1) == yv[m]).astype(float))[0],
                                   "nll": nll(lv[m], yv[m], t)}
    res["hieu_chinh"] = cal

    # từ chối: val_B_sạch vs OOS_B
    sv, so = scores(lv, T), scores(lo, T)
    rej = {}
    for sname in ("msp", "energy", "margin"):
        rej[sname] = {}
        for gname, gm in (("tat_ca", oB), ("gan", oB & gan), ("xa", oB & ~gan)):
            rej[sname][gname] = rej_block(sv[sname][mB], so[sname][gm], oos_weights(list(oname[gm])))
        rej[sname]["val_B_day_du_vs_tat_ca"] = rej_block(sv[sname][B], so[sname][oB], oos_weights(list(oname[oB])))
    valid = {k: v["tat_ca"]["auroc"] for k, v in rej.items() if v["tat_ca"]["auroc"] is not None}
    res["tu_choi"] = rej
    res["diem_tot_nhat"] = max(valid, key=valid.get) if valid else None
    res["n"] = {"val": len(va), "val_sach": int(clean.sum()), "val_B_sach": int(mB.sum()), "oos_B": int(oB.sum()),
                "oos_B_ten": int(len(set(oname[oB])))}

    out = run_dir / "compare"
    out.mkdir(parents=True, exist_ok=True)
    with (out / f"per_class{sfx}.csv").open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(["class_id", "ten_viet", "n_val_sach", "dung_val_sach", "top1_val_sach", "n_val", "dung_val", "top1_val"])
        for i, (cid, nm, _) in enumerate(classes):
            nc, nf = int(cm_c[i].sum()), int(cm_f[i].sum())
            w.writerow([cid, nm, nc, int(cm_c[i, i]), f"{cm_c[i, i] / nc:.4f}" if nc else "", nf, int(cm_f[i, i]),
                        f"{cm_f[i, i] / nf:.4f}" if nf else ""])
    (out / f"summary{sfx}.json").write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    pc = res["phan_loai"]
    print(json.dumps({k: pc[k] for k in pc}, ensure_ascii=False))
    print(f"T={T:.4f}; AUROC " + ", ".join(f"{k} {v:.4f}" for k, v in valid.items()) + f"; tốt nhất {res['diem_tot_nhat']}")
    print(f"ghi {out / f'summary{sfx}.json'}")
    return res


if __name__ == "__main__":
    main()
