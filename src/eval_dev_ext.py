"""Phần B: hiệu chỉnh + đánh giá một run trên dev_ext (ảnh ngoài công khai, đã duyệt). KHÔNG đụng test_ext.

- Chỉ lấy dòng split_ext == "dev_ext" trong data_meta/external_split.csv; gặp dòng test_ext trong danh sách cần trích
  thì dừng (assert). Đệm logits riêng: <run_dir>/cache/dev_ext.npz (không dùng cache/external.npz cũ vì có ảnh test_ext).
- Hiệu chỉnh: temperature scaling khớp trên TOÀN BỘ val_sạch (val bỏ ảnh gần trùng train theo val_audit.csv), từ đệm
  logits <run_dir>/cache/val.npz (thứ tự image_id phải khớp metadata). ECE (15 bin) + NLL trước/sau đo trên ảnh trong
  phạm vi của dev_ext.
- Phân loại (182 ảnh của 30 lớp): top-1, top-3, macro-F1 (trên lớp có mặt), theo lớp, theo nguồn, cặp dễ nhầm (quy tắc 11).
- Từ chối: ảnh trong phạm vi của dev_ext vs ảnh ngoài phạm vi của dev_ext (trọng số 1/số ảnh mỗi nhóm tu_khoa, mỗi nhóm
  tổng trọng số 1), điểm msp / margin (softmax(logits/T)) và energy (logsumexp(logits)); AUROC, FPR@TPR95; tách gần / xa.
- Ngưỡng chọn trên dev_ext (theo đúng 3 quy tắc của data_meta/thresholds.json): can_bang = cực đại TPR − FPR (Youden J);
  uu_tien_khong_nhan_nham = ngưỡng nhỏ nhất có FPR ≤ 1%; uu_tien_khong_bo_sot = TPR 95%. Chọn và đo trên cùng dev_ext ->
  số tại ngưỡng lạc quan; dev_ext nhỏ (51 ảnh ngoài phạm vi) -> sai số lớn.

Đầu ra: <run_dir>/dev_ext/summary.json, per_class.csv, confusable.md, predictions.csv.
Chạy: python -I src/eval_dev_ext.py --run_dir runs/<run>
"""
import argparse
import csv
import json
import sys
from collections import Counter
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from calibrate import at_tpr, auroc, ece, fit_temperature, nll, rej_metrics  # noqa: E402
from data_common import load_split_rows, load_val_near_dup  # noqa: E402
from infer_common import cached_extract, load_model, pick_device  # noqa: E402
from metrics_common import cls_metrics, confusable_md, confusable_summary, confusion, scores, softmax  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
SPLIT = ROOT / "data_meta/external_split.csv"
META = ROOT / "data_meta/external_metadata.csv"
EXT_ROOTS = {"EXT": {"prefix": "data/raw/external", "root": "data/raw/external"}}


def dev_rows(split=SPLIT, meta=META):
    with Path(meta).open(encoding="utf-8-sig") as f:
        m = {r["image_id"]: r for r in csv.DictReader(f)}
    with Path(split).open(encoding="utf-8-sig") as f:
        sp = list(csv.DictReader(f))
    rows = [{**m[r["image_id"]], "bo_nguon": "EXT"} for r in sp if r["split_ext"] == "dev_ext"]
    assert all(r["trang_thai"] != "loai" for r in rows)
    rows.sort(key=lambda r: r["image_id"])
    return rows


def weights_by(names):
    c = Counter(names)
    return np.array([1.0 / c[n] for n in names])


def bootstrap_ci(correct, n_boot=2000, seed=42, alpha=0.05):
    """Khoảng tin cậy percentile bootstrap (lấy lại ảnh có hoàn lại) cho tỉ lệ đúng."""
    correct = np.asarray(correct, dtype=float)
    if len(correct) == 0:
        return None
    rng = np.random.default_rng(seed)
    m = correct[rng.integers(0, len(correct), size=(n_boot, len(correct)))].mean(1)
    return [float(np.quantile(m, alpha / 2)), float(np.quantile(m, 1 - alpha / 2))]


def theo_dang_anh(rows_in, correct):
    """Độ chính xác lớp 27 mít / 28 sầu riêng tách theo dang_anh (nguyen_qua / mui) trong external_metadata.csv."""
    out = {}
    for cid in ("27", "28"):
        for d in ("nguyen_qua", "mui"):
            c = [float(x) for r, x in zip(rows_in, correct) if r["class_id"] == cid and r.get("dang_anh") == d]
            out[f"{cid}_{d}"] = {"n": len(c), "dung": int(sum(c)), "top1": (sum(c) / len(c)) if c else None,
                                 "ci95_bootstrap": bootstrap_ci(c)}
        thieu = sum(1 for r in rows_in if r["class_id"] == cid and r.get("dang_anh") not in ("nguyen_qua", "mui"))
        assert thieu == 0, f"lớp {cid}: {thieu} ảnh chưa có dang_anh"
    return out


def pick_thresholds(s_in, correct_in, s_out, w_out):
    """3 quy tắc như thresholds.json, chọn trên chính (s_in, s_out)."""
    cand = np.unique(np.r_[s_in, s_out])
    tpr = np.array([(s_in >= t).mean() for t in cand])
    fpr = np.array([(w_out * (s_out >= t)).sum() / w_out.sum() for t in cand])
    out = {}
    j = int(np.argmax(tpr - fpr))
    out["can_bang"] = {"cach_chon": "cực đại TPR − FPR (Youden J) trên dev_ext", **rej_metrics(s_in, correct_in, s_out, w_out, cand[j])}
    ok = np.nonzero(fpr <= 0.01)[0]
    t = cand[ok].min() if len(ok) else cand.max()
    out["uu_tien_khong_nhan_nham"] = {"cach_chon": "ngưỡng nhỏ nhất có FPR (trọng số theo nhóm) ≤ 1% trên dev_ext",
                                      **rej_metrics(s_in, correct_in, s_out, w_out, t)}
    t = at_tpr(s_in, 0.95)
    out["uu_tien_khong_bo_sot"] = {"cach_chon": "TPR = 95% ảnh trong phạm vi của dev_ext được chấp nhận",
                                   **rej_metrics(s_in, correct_in, s_out, w_out, t)}
    return out


def main(argv=None):
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--run_dir", required=True)
    ap.add_argument("--device", default="cpu")
    ap.add_argument("--batch_size", type=int, default=32)
    a = ap.parse_args(argv)
    run_dir = Path(a.run_dir)
    device = pick_device(a.device)
    model, cfg, ck = load_model(run_dir, device=device)
    classes = ck["classes"]
    K = len(classes)
    lab = {c[0]: i for i, c in enumerate(classes)}

    # 1. T trên toàn bộ val_sạch (từ đệm logits val).
    va = load_split_rows()["val"]
    z = np.load(run_dir / "cache/val.npz", allow_pickle=False)
    assert (z["ids"] == np.array([r["image_id"] for r in va])).all(), "đệm val.npz không khớp thứ tự metadata"
    lv, yv = z["logits"].astype(np.float64), np.array([lab[r["class_id"]] for r in va])
    near = load_val_near_dup()
    clean = np.array([r["image_id"] not in near for r in va])
    T = fit_temperature(lv[clean], yv[clean])

    # 2. Logits dev_ext (chỉ dev_ext).
    rows = dev_rows()
    _, lo = cached_extract(run_dir, "dev_ext", rows, model, cfg, EXT_ROOTS, device, batch_size=a.batch_size,
                           num_workers=0, log_every=5)
    lo = lo.astype(np.float64)
    ins = np.array([r["class_id"] != "oos" for r in rows])
    y = np.array([lab[r["class_id"]] if r["class_id"] != "oos" else -1 for r in rows])
    li, yi = lo[ins], y[ins]
    pred = li.argmax(1)
    correct = (pred == yi).astype(float)

    res = {"run": run_dir.name, "model": cfg["model"], "T_val_sach": T, "n_val_sach": int(clean.sum()),
           "n": {"dev_trong_pham_vi": int(ins.sum()), "dev_ngoai_pham_vi": int((~ins).sum()),
                 "nhom_ngoai_pham_vi": len({r["tu_khoa"] for r in rows if r["class_id"] == "oos"})}}
    res["phan_loai"] = cls_metrics(li, yi, K)
    res["phan_loai"]["top1_ci95_bootstrap"] = bootstrap_ci(correct)
    res["bootstrap"] = {"n_boot": 2000, "seed": 42, "kieu": "percentile, lấy lại ảnh có hoàn lại"}
    res["theo_nguon"] = {s: cls_metrics(li[m], yi[m], K) for s in ("wikimedia", "inaturalist")
                         for m in [np.array([r["nguon"] == s for r in rows])[ins]] if m.any()}
    res["theo_dang_anh"] = theo_dang_anh([r for r in rows if r["class_id"] != "oos"], correct)
    cal = {}
    for tag, t in (("truoc", 1.0), ("sau", T)):
        p = softmax(li / t)
        cal[tag] = {"ece": ece(p.max(1), correct)[0], "nll": nll(li, yi, t)}
    res["hieu_chinh_dev_ext"] = cal

    s = scores(lo, T)
    names = [r["tu_khoa"] for r in rows if r["class_id"] == "oos"]
    gan = np.array([r["muc_gan"] == "gan" for r in rows if r["class_id"] == "oos"])
    w = weights_by(names)
    rej = {}
    for k in ("msp", "energy", "margin"):
        si, so = s[k][ins], s[k][~ins]
        t95 = at_tpr(si, 0.95)
        rej[k] = {"auroc": auroc(si, so, w), "fpr_at_tpr95": float((w * (so >= t95)).sum() / w.sum())}
        for g, m in (("gan", gan), ("xa", ~gan)):
            rej[k][f"auroc_{g}"] = auroc(si, so[m], weights_by([n for n, b in zip(names, m) if b])) if m.any() else None
    res["tu_choi"] = rej
    res["diem_tot_nhat"] = max(rej, key=lambda k: rej[k]["auroc"])
    res["nguong"] = {k: pick_thresholds(s[k][ins], correct, s[k][~ins], w) for k in ("msp", "energy", "margin")}

    cm = confusion(yi, pred, K)
    res["cap_de_nham"] = confusable_summary(cm, classes)
    nham = [(int(cm[i, j]), classes[i][0], classes[i][1], classes[j][0], classes[j][1])
            for i in range(K) for j in range(K) if i != j and cm[i, j]]
    nham.sort(key=lambda t: (-t[0], int(t[1]), int(t[3])))
    res["cap_nham_nhieu_nhat"] = [{"so_anh": n, "that": f"{a} {an}", "du_doan": f"{b} {bn}",
                                   "n_lop_that": int(cm[int(lab[a])].sum())} for n, a, an, b, bn in nham[:10]]
    out = run_dir / "dev_ext"
    out.mkdir(parents=True, exist_ok=True)
    (out / "summary.json").write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    (out / "confusable.md").write_text("\n".join(confusable_md(cm, classes, f"Cặp dễ nhầm — {run_dir.name}, dev_ext")),
                                       encoding="utf-8")
    with (out / "per_class.csv").open("w", encoding="utf-8-sig", newline="") as f:
        wr = csv.writer(f)
        wr.writerow(["class_id", "ten_viet", "n", "dung", "top1", "ci95_thap", "ci95_cao"])
        for i, (cid, nm, _) in enumerate(classes):
            n = int(cm[i].sum())
            ci = bootstrap_ci(correct[yi == i]) if n else None
            wr.writerow([cid, nm, n, int(cm[i, i]), f"{cm[i, i] / n:.4f}" if n else "",
                         f"{ci[0]:.4f}" if ci else "", f"{ci[1]:.4f}" if ci else ""])
    p = softmax(lo / T)
    with (out / "predictions.csv").open("w", encoding="utf-8-sig", newline="") as f:
        wr = csv.writer(f)
        wr.writerow(["image_id", "tu_khoa", "class_id", "du_doan", "msp", "energy", "margin"])
        for r, pp, e, mg in zip(rows, p, s["energy"], s["margin"]):
            wr.writerow([r["image_id"], r["tu_khoa"], r["class_id"], classes[int(pp.argmax())][0], f"{pp.max():.6f}",
                         f"{e:.4f}", f"{mg:.6f}"])
    print(json.dumps({"run": res["run"], "T": round(T, 4), **res["phan_loai"], "ece": cal,
                      "auroc": {k: round(v["auroc"], 4) for k, v in rej.items()}}, ensure_ascii=False))
    return res


if __name__ == "__main__":
    main()
