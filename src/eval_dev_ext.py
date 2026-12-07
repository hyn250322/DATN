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
from calibrate import at_tpr, auroc, ece, fit_temperature, nll, oos_weights, rej_metrics, split_oos, split_val  # noqa: E402
from data_common import KHAC, OOS, load_split_rows, load_val_near_dup  # noqa: E402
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


def ap_quy_tac_khac(s, logits, khac):
    """Phần B2: từ chối nếu lớp 'khac' là top-1 HOẶC điểm dưới ngưỡng -> ảnh có top-1 = khac nhận điểm thấp hơn mọi
    ảnh khác (luôn bị từ chối trước). khac=None: giữ nguyên."""
    if khac is None:
        return s
    out = s.astype(np.float64).copy()
    m = logits.argmax(1) == khac
    out[m] = s.min() - 1.0 - (s.max() - s.min())
    return out


def ba_muc(p_in, y_in, p_out, w_out, khac=None, oos_max_chap_nhan=0.15, oos_max_lot=0.50):
    """Chế độ 3 mức trên msp (softmax(logits/T)): msp >= t_cao -> chấp nhận (hiện top-1); t_thap <= msp < t_cao ->
    "có thể là" (hiện top-3 của 30 lớp); msp < t_thap -> từ chối. Với B2: top-1 = khac -> từ chối.
    Chọn (t_cao, t_thap): ảnh ngoài phạm vi bị chấp nhận thẳng <= 15% và ngoài phạm vi lọt (chấp nhận + có thể là)
    <= 50% (trọng số theo nhóm; ràng buộc 50% do người dùng chọn 2026-12-07); tối đa hóa (a)+(b) của ảnh trong phạm
    vi; bằng nhau thì (a) lớn hơn, rồi ngoài phạm vi lọt ít hơn."""
    K30 = p_in.shape[1] - (1 if khac is not None else 0)

    def parts(p):
        msp = p.max(1)
        kt = (p.argmax(1) == khac) if khac is not None else np.zeros(len(p), bool)
        top3 = np.argsort(-p[:, :K30], 1)[:, :3]
        return msp, kt, top3

    mi, ki, t3 = parts(p_in)
    mo, ko, _ = parts(p_out)
    dung1 = p_in.argmax(1) == y_in
    trong3 = (t3 == y_in[:, None]).any(1)
    wo = w_out / w_out.sum()
    grid = np.unique(np.quantile(np.r_[mi, mo], np.linspace(0, 1, 201)))
    grid = np.r_[0.0, grid, 1.0 + 1e-9]
    best = None
    for tc in grid:
        acc_i, acc_o = (mi >= tc) & ~ki, (mo >= tc) & ~ko
        o_acc = float(wo[acc_o].sum())
        if o_acc > oos_max_chap_nhan:
            continue
        a = float((acc_i & dung1).mean())
        for tt in grid[grid <= tc]:
            may_i, may_o = (mi >= tt) & (mi < tc) & ~ki, (mo >= tt) & (mo < tc) & ~ko
            o_lot = o_acc + float(wo[may_o].sum())
            if o_lot > oos_max_lot:
                continue
            b = float((may_i & trong3).mean())
            key = (round(a + b, 9), round(a, 9), -round(o_lot, 9), tt)
            if best is None or key > best[0]:
                best = (key, tc, tt)
    if best is None:
        return None
    _, tc, tt = best
    acc_i, acc_o = (mi >= tc) & ~ki, (mo >= tc) & ~ko
    may_i, may_o = (mi >= tt) & (mi < tc) & ~ki, (mo >= tt) & (mo < tc) & ~ko
    f = lambda m: float(m.mean())  # noqa: E731
    return {"t_cao": float(tc), "t_thap": float(tt),
            "quy_tac": "OOS chấp nhận thẳng <= 15%, OOS lọt (chấp nhận + có thể là) <= 50% (trọng số nhóm); "
                       "tối đa (a)+(b) trong phạm vi; chọn trên CHÍNH dev_ext",
            "trong_pham_vi": {"n": len(mi), "a_chap_nhan_dung": f(acc_i & dung1), "chap_nhan_sai": f(acc_i & ~dung1),
                              "b_co_the_la_dung_top3": f(may_i & trong3), "co_the_la_khong_co_trong_top3": f(may_i & ~trong3),
                              "c_tu_choi": f(~acc_i & ~may_i), "a_cong_b": f(acc_i & dung1) + f(may_i & trong3)},
            "ngoai_pham_vi": {"n": len(mo), "chap_nhan": float(wo[acc_o].sum()), "co_the_la": float(wo[may_o].sum()),
                              "tu_choi": float(wo[~acc_o & ~may_o].sum()),
                              "khong_trong_so": {"chap_nhan": int(acc_o.sum()), "co_the_la": int(may_o.sum()),
                                                 "tu_choi": int((~acc_o & ~may_o).sum())}}}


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


def tu_choi_val_B(run_dir, va, lv, yv, clean, T, khac):
    """B2: AUROC val_B_sạch vs OOS_B (như compare_eval, trọng số theo tên) có áp quy tắc khac; T = T val_sạch."""
    with OOS.open(encoding="utf-8-sig") as f:
        oos = [r for r in csv.DictReader(f) if r["split_oos"] == "oos_val"]
    z = np.load(run_dir / "cache/oos_val.npz", allow_pickle=False)
    assert (z["ids"] == np.array([r["image_id"] for r in oos])).all(), "đệm oos_val.npz không khớp"
    lo = z["logits"].astype(np.float64)
    vs, os_ = split_val(va, 42), split_oos(oos, 42)
    mB = clean & np.array([vs[r["image_id"]] == "B" for r in va])
    oB = np.array([os_[r["image_id"]] == "B" for r in oos])
    w = oos_weights([r["ten_chuan"] for r, b in zip(oos, oB) if b])
    sv, so = scores(lv, T), scores(lo, T)
    out = {}
    for k in ("msp", "energy", "margin"):
        a = ap_quy_tac_khac(np.r_[sv[k][mB], so[k][oB]], np.r_[lv[mB], lo[oB]], khac)
        out[k] = {"auroc": auroc(a[:mB.sum()], a[mB.sum():], w),
                  "auroc_khong_quy_tac": auroc(sv[k][mB], so[k][oB], w)}
    out["ti_le_top1_khac_oos_B"] = float((w * (lo[oB].argmax(1) == khac)).sum() / w.sum())
    out["ti_le_top1_khac_val_B_sach"] = float((lv[mB].argmax(1) == khac).mean())
    out["ghi_chu"] = "de_danh (train lớp khac) cùng nguồn với oos_val -> số này lạc quan"
    return out


def pick_thresholds(s_in, correct_in, s_out, w_out, san=None):
    """3 quy tắc như thresholds.json, chọn trên chính (s_in, s_out).
    san (B2): ngưỡng nhỏ nhất hợp lệ = điểm nhỏ nhất của ảnh không có top-1 = khac; ngưỡng thấp hơn sẽ chấp nhận cả ảnh
    top-1 = khac, trái quy tắc khac. Nếu TPR 95% không đạt được -> ghi khong_dat và tpr_toi_da."""
    cand = np.unique(np.r_[s_in, s_out])
    if san is not None:
        cand = cand[cand >= san]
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
    out["uu_tien_khong_bo_sot"] = {"cach_chon": "TPR = 95% ảnh trong phạm vi của dev_ext được chấp nhận"}
    if san is not None and t < san:
        t = san
        out["uu_tien_khong_bo_sot"].update({"khong_dat": True, "tpr_toi_da": float((s_in >= san).mean()),
                                            "ghi_chu": "TPR 95% không đạt được vì ảnh top-1 = khac luôn bị từ chối; "
                                                       "số dưới đây tại ngưỡng thấp nhất hợp lệ"})
    out["uu_tien_khong_bo_sot"].update(rej_metrics(s_in, correct_in, s_out, w_out, t))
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
    khac = lab.get(KHAC[0])  # Phần B2: chỉ số lớp 'khac' (None với mô hình 30 lớp)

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
    s_raw = s
    s = {k: ap_quy_tac_khac(v, lo, khac) for k, v in s.items()}
    names = [r["tu_khoa"] for r in rows if r["class_id"] == "oos"]
    gan = np.array([r["muc_gan"] == "gan" for r in rows if r["class_id"] == "oos"])
    w = weights_by(names)
    rej = {}
    khong_khac = lo.argmax(1) != khac if khac is not None else None
    san = {k: (float(s[k][khong_khac].min()) if khac is not None else None) for k in ("msp", "energy", "margin")}
    for k in ("msp", "energy", "margin"):
        si, so = s[k][ins], s[k][~ins]
        t95 = at_tpr(si, 0.95)
        rej[k] = {"auroc": auroc(si, so, w), "fpr_at_tpr95": float((w * (so >= t95)).sum() / w.sum())}
        if san[k] is not None and t95 < san[k]:  # B2: TPR 95% không đạt được khi ảnh top-1 = khac luôn bị từ chối
            rej[k].update({"fpr_at_tpr95": None, "tpr_toi_da": float((si >= san[k]).mean()),
                           "fpr_tai_tpr_toi_da": float((w * (so >= san[k])).sum() / w.sum())})
        for g, m in (("gan", gan), ("xa", ~gan)):
            rej[k][f"auroc_{g}"] = auroc(si, so[m], weights_by([n for n, b in zip(names, m) if b])) if m.any() else None
    res["tu_choi"] = rej
    if khac is not None:
        res["quy_tac_khac"] = "từ chối nếu top-1 = khac HOẶC điểm < ngưỡng (áp cho tu_choi, nguong, ba_muc)"
        res["ti_le_top1_khac"] = {"dev_trong_pham_vi": float((lo[ins].argmax(1) == khac).mean()),
                                  "dev_ngoai_pham_vi_trong_so": float((w * (lo[~ins].argmax(1) == khac)).sum() / w.sum())}
        res["tu_choi_khong_quy_tac_khac"] = {k: {"auroc": auroc(s_raw[k][ins], s_raw[k][~ins], w)}
                                             for k in ("msp", "energy", "margin")}
        res["tu_choi_val_B_quy_tac_khac"] = tu_choi_val_B(run_dir, va, lv, yv, clean, T, khac)
    p_all = softmax(lo / T)
    res["ba_muc"] = ba_muc(p_all[ins], yi, p_all[~ins], w, khac)
    res["diem_tot_nhat"] = max(rej, key=lambda k: rej[k]["auroc"])
    res["nguong"] = {k: pick_thresholds(s[k][ins], correct, s[k][~ins], w, san[k]) for k in ("msp", "energy", "margin")}

    cm = confusion(yi, pred, K)
    res["cap_de_nham"] = confusable_summary(cm, classes)
    nham = [(int(cm[i, j]), classes[i][0], classes[i][1], classes[j][0], classes[j][1])
            for i in range(K) for j in range(K) if i != j and cm[i, j]]
    so = lambda c: int(c) if c.isdigit() else 10 ** 6  # noqa: E731  (lớp "khac" xếp cuối)
    nham.sort(key=lambda t: (-t[0], so(t[1]), so(t[3])))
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
            if cid == KHAC[0]:
                continue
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
