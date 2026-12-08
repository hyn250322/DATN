"""Phân tích một tập ảnh ngoài (test_ext, hoặc dev_ext để chạy thử) CHỈ từ logits đã lưu — không đọc ảnh.

Dùng bởi src/eval_test.py --tap test_ext (lần chạy cuối, một lần) và để chạy thử cùng mã trên dev_ext trước đó.
Mọi ngưỡng cố định từ data_meta/thresholds.json (T, che_do_3_muc.t_cao / t_thap); không chọn hay chỉnh gì ở đây.
Bootstrap: percentile, 2000 lần lấy lại ảnh có hoàn lại, seed 42 (như eval_dev_ext).
"""
import csv
import json
from pathlib import Path

import numpy as np

from calibrate import auroc, ece, nll
from eval_dev_ext import bootstrap_ci, theo_dang_anh, weights_by
from metrics_common import cls_metrics, confusable_md, confusable_summary, confusion, scores, softmax

N_BOOT, SEED = 2000, 42


def boot_metric(fn, n, n_boot=N_BOOT, seed=SEED):
    """CI 95% percentile bootstrap cho một chỉ số tính trên chỉ số ảnh (lấy lại ảnh có hoàn lại)."""
    rng = np.random.default_rng(seed)
    v = [fn(rng.integers(0, n, n)) for _ in range(n_boot)]
    return [float(np.quantile(v, 0.025)), float(np.quantile(v, 0.975))]


def ba_muc_co_dinh(p_in, y_in, p_out, w_out, t_cao, t_thap):
    """Chế độ 3 mức tại ngưỡng CỐ ĐỊNH (msp = max softmax(logits/T) trên 30 lớp)."""
    mi, mo = p_in.max(1), p_out.max(1)
    dung1 = p_in.argmax(1) == y_in
    trong3 = (np.argsort(-p_in, 1)[:, :3] == y_in[:, None]).any(1)
    acc_i, may_i = mi >= t_cao, (mi >= t_thap) & (mi < t_cao)
    acc_o, may_o = mo >= t_cao, (mo >= t_thap) & (mo < t_cao)
    wo = w_out / w_out.sum()
    f = lambda m: float(m.mean())  # noqa: E731
    return {"t_cao": t_cao, "t_thap": t_thap,
            "trong_pham_vi": {"n": int(len(mi)), "a_nhan_dung": f(acc_i & dung1), "a2_nhan_sai": f(acc_i & ~dung1),
                              "b_co_the_la_dung_trong_top3": f(may_i & trong3),
                              "b2_co_the_la_khong_trong_top3": f(may_i & ~trong3), "c_tu_choi": f(~acc_i & ~may_i),
                              "a_cong_b": f(acc_i & dung1) + f(may_i & trong3),
                              "so_anh": {"a": int((acc_i & dung1).sum()), "a2": int((acc_i & ~dung1).sum()),
                                         "b": int((may_i & trong3).sum()), "b2": int((may_i & ~trong3).sum()),
                                         "c": int((~acc_i & ~may_i).sum())}},
            "ngoai_pham_vi": {"n": int(len(mo)), "nhan_thang": float(wo[acc_o].sum()), "co_the_la": float(wo[may_o].sum()),
                              "tu_choi": float(wo[~acc_o & ~may_o].sum()), "lot_qua": float(wo[acc_o | may_o].sum()),
                              "so_anh_khong_trong_so": {"nhan_thang": int(acc_o.sum()), "co_the_la": int(may_o.sum()),
                                                         "tu_choi": int((~acc_o & ~may_o).sum())}}}


def phan_tich(rows, logits, classes, T, t_cao, t_thap, out_dir, ten_tap):
    """rows: dòng metadata (class_id, tu_khoa, nguon, muc_gan, dang_anh) theo đúng thứ tự logits."""
    from sklearn.metrics import f1_score
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    K = len(classes)
    lab = {c[0]: i for i, c in enumerate(classes)}
    lo = np.asarray(logits, dtype=np.float64)
    ins = np.array([r["class_id"] != "oos" for r in rows])
    y = np.array([lab[r["class_id"]] if r["class_id"] != "oos" else -1 for r in rows])
    li, yi = lo[ins], y[ins]
    rin = [r for r in rows if r["class_id"] != "oos"]
    rout = [r for r in rows if r["class_id"] == "oos"]
    pred = li.argmax(1)
    correct = (pred == yi).astype(float)
    top3 = (np.argsort(-li, 1)[:, :3] == yi[:, None]).any(1).astype(float)
    present = sorted(set(yi.tolist()))
    f1 = lambda idx: f1_score(yi[idx], pred[idx], average="macro", labels=present, zero_division=0)  # noqa: E731

    res = {"tap": ten_tap, "T": T, "t_cao": t_cao, "t_thap": t_thap,
           "n": {"trong_pham_vi": int(ins.sum()), "ngoai_pham_vi": int((~ins).sum()),
                 "nhom_ngoai_pham_vi": len({r["tu_khoa"] for r in rout})},
           "bootstrap": {"n_boot": N_BOOT, "seed": SEED, "kieu": "percentile, lấy lại ảnh có hoàn lại"}}
    pl = cls_metrics(li, yi, K)
    pl["top1_ci95"] = bootstrap_ci(correct)
    pl["top3_ci95"] = bootstrap_ci(top3)
    pl["macro_f1_ci95"] = boot_metric(f1, len(yi))
    res["phan_loai"] = pl
    res["theo_nguon"] = {}
    for s in ("wikimedia", "inaturalist"):
        m = np.array([r["nguon"] == s for r in rin])
        if m.any():
            res["theo_nguon"][s] = {**cls_metrics(li[m], yi[m], K), "top1_ci95": bootstrap_ci(correct[m])}
    res["theo_dang_anh"] = theo_dang_anh(rin, correct)

    cal = {}
    for tag, t in (("truoc", 1.0), ("sau", T)):
        cal[tag] = {"ece": ece(softmax(li / t).max(1), correct)[0], "nll": nll(li, yi, t)}
    res["hieu_chinh"] = cal

    s = scores(lo, T)
    w = weights_by([r["tu_khoa"] for r in rout])
    gan = np.array([r.get("muc_gan") == "gan" for r in rout])
    rej = {}
    for k in ("msp", "energy", "margin"):
        si, so = s[k][ins], s[k][~ins]
        t95 = float(np.quantile(si, 0.05))
        rej[k] = {"auroc": auroc(si, so, w), "fpr_at_tpr95": float((w * (so >= t95)).sum() / w.sum())}
        for g, m in (("gan", gan), ("xa", ~gan)):
            rej[k][f"auroc_{g}"] = auroc(si, so[m], weights_by([r["tu_khoa"] for r, b in zip(rout, m) if b])) if m.any() else None
    res["tu_choi"] = rej
    p = softmax(lo / T)
    res["ba_muc"] = ba_muc_co_dinh(p[ins], yi, p[~ins], w, t_cao, t_thap)

    cm = confusion(yi, pred, K)
    res["cap_de_nham"] = confusable_summary(cm, classes)
    nham = sorted(((int(cm[i, j]), i, j) for i in range(K) for j in range(K) if i != j and cm[i, j]),
                  key=lambda t: (-t[0], t[1], t[2]))
    res["cap_nham_nhieu_nhat"] = [{"so_anh": n, "that": f"{classes[i][0]} {classes[i][1]}",
                                   "du_doan": f"{classes[j][0]} {classes[j][1]}", "n_lop_that": int(cm[i].sum())}
                                  for n, i, j in nham[:10]]
    lop = []
    for i, (cid, nm, _) in enumerate(classes):
        n = int(cm[i].sum())
        ci = bootstrap_ci(correct[yi == i]) if n else None
        lop.append({"class_id": cid, "ten_viet": nm, "n": n, "dung": int(cm[i, i]), "top1": cm[i, i] / n if n else None,
                    "ci95": ci})
    res["theo_lop"] = lop

    (out_dir / "metrics.json").write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    (out_dir / "confusable.md").write_text("\n".join(confusable_md(cm, classes, f"Cặp dễ nhầm — {ten_tap}")) + "\n",
                                           encoding="utf-8")
    with (out_dir / "per_class.csv").open("w", encoding="utf-8-sig", newline="") as f:
        wr = csv.writer(f)
        wr.writerow(["class_id", "ten_viet", "n", "dung", "top1", "ci95_thap", "ci95_cao"])
        for x in lop:
            wr.writerow([x["class_id"], x["ten_viet"], x["n"], x["dung"], f"{x['top1']:.4f}" if x["n"] else "",
                         f"{x['ci95'][0]:.4f}" if x["ci95"] else "", f"{x['ci95'][1]:.4f}" if x["ci95"] else ""])
    with (out_dir / "confusion_matrix.csv").open("w", encoding="utf-8-sig", newline="") as f:
        wr = csv.writer(f)
        wr.writerow(["that \\ du_doan"] + [c[0] for c in classes])
        for i, c in enumerate(classes):
            wr.writerow([c[0]] + cm[i].tolist())
    with (out_dir / "predictions.csv").open("w", encoding="utf-8-sig", newline="") as f:
        wr = csv.writer(f)
        wr.writerow(["image_id", "tu_khoa", "nguon", "class_id", "dang_anh", "du_doan", "top3", "msp", "energy", "margin", "muc"])
        for r, pp, e, mg in zip(rows, p, s["energy"], s["margin"]):
            m = pp.max()
            muc = "nhan" if m >= t_cao else ("co_the_la" if m >= t_thap else "tu_choi")
            wr.writerow([r["image_id"], r["tu_khoa"], r["nguon"], r["class_id"], r.get("dang_anh", ""),
                         classes[int(pp.argmax())][0], " ".join(classes[int(k)][0] for k in np.argsort(-pp)[:3]),
                         f"{m:.6f}", f"{e:.4f}", f"{mg:.6f}", muc])
    return res


def so_sanh_val_sach(run_dir, classes, T, t_cao, t_thap):
    """Các chỉ số cùng định nghĩa trên val_sạch (cùng nguồn train) từ đệm logits của run — không đọc ảnh."""
    from data_common import OOS, load_split_rows, load_val_near_dup
    run_dir = Path(run_dir)
    lab = {c[0]: i for i, c in enumerate(classes)}
    va = load_split_rows()["val"]
    z = np.load(run_dir / "cache/val.npz", allow_pickle=False)
    assert (z["ids"] == np.array([r["image_id"] for r in va])).all()
    near = load_val_near_dup()
    clean = np.array([r["image_id"] not in near for r in va])
    lv = z["logits"].astype(np.float64)[clean]
    yv = np.array([lab[r["class_id"]] for r in va])[clean]
    with OOS.open(encoding="utf-8-sig") as f:
        oos = [r for r in csv.DictReader(f) if r["split_oos"] == "oos_val"]
    zo = np.load(run_dir / "cache/oos_val.npz", allow_pickle=False)
    assert (zo["ids"] == np.array([r["image_id"] for r in oos])).all()
    lo = zo["logits"].astype(np.float64)
    w = weights_by([r["ten_chuan"] for r in oos])
    correct = (lv.argmax(1) == yv).astype(float)
    out = {"n_trong_pham_vi": int(len(yv)), "n_ngoai_pham_vi": int(len(lo)), "phan_loai": cls_metrics(lv, yv, len(classes)),
           "ece_truoc": ece(softmax(lv).max(1), correct)[0], "ece_sau": ece(softmax(lv / T).max(1), correct)[0],
           "ghi_chu": "ngoài phạm vi = toàn bộ oos_val (trọng số mỗi tên = 1); T khớp trên chính val_sạch -> ECE sau lạc quan"}
    si, so = scores(lv, T), scores(lo, T)
    out["auroc"] = {k: auroc(si[k], so[k], w) for k in ("msp", "energy", "margin")}
    out["ba_muc"] = ba_muc_co_dinh(softmax(lv / T), yv, softmax(lo / T), w, t_cao, t_thap)
    return out


def _p(v):
    return "—" if v is None else f"{100 * v:.1f}%"


def _f(v, n=3):
    return "—" if v is None else f"{v:.{n}f}"


def _ci(c):
    return "" if not c else f" [{c[0]:.3f}; {c[1]:.3f}]"


def bao_cao_md(t, d, v, meta, cm_md):
    """t: kết quả tập kiểm thử (test_ext / test_v2), d: dev_ext (cùng mã, cùng ngưỡng), v: val_sạch (so_sanh_val_sach),
    meta: thông tin lần chạy; khóa tùy chọn tap (mặc định test_ext), tep_nguong, freeze, ghi_chu (dòng in đậm đầu báo cáo,
    vd. test_ext đã nhiễm)."""
    bt, bd, bv = t["ba_muc"], d["ba_muc"], v["ba_muc"]
    tap = meta.get("tap", "test_ext")
    L = [f"# Kết quả kiểm thử cuối trên test_ext — {meta['run']}", "",
         f"Chạy **một lần** lúc {meta['thoi_gian']} bằng `src/eval_test.py --tap test_ext --confirm-final` "
         f"(log: data_meta/test_runs.csv). Checkpoint SHA-256 `{meta['sha']}` (như docs/freeze.md). Không chỉnh gì sau lần chạy: "
         f"T = {t['T']}, t_cao = {t['t_cao']}, t_thap = {t['t_thap']} lấy nguyên từ data_meta/thresholds.json. "
         f"Logits lưu tại `runs/{meta['run']}/test_ext/logits.npz` (SHA-256 `{meta['logits_sha'][:16]}…`); mọi số dưới đây "
         "tính lại được từ tệp đó bằng `--tu_logits`, không cần đọc lại ảnh.", "",
         f"test_ext: {t['n']['trong_pham_vi']} ảnh trong phạm vi (30 lớp) + {t['n']['ngoai_pham_vi']} ảnh ngoài phạm vi "
         f"({t['n']['nhom_ngoai_pham_vi']} nhóm), " + (
             "ảnh công khai Wikimedia / iNaturalist chia theo tác giả, không trùng nhóm với dev_ext "
             "(data_meta/external_split.csv, SHA-256 b71cb9d6…)" if tap == "test_ext" else
             "ảnh công khai Open Images V7 + Openverse/Flickr (CC), tác giả không có trong mọi tập khác, lọc trùng "
             "pHash/cosine với mọi tập, duyệt tay; khóa docs/test_v2_lock.md (SHA-256 f3bf724a…)")
         + ". **Không phải ảnh tự chụp** (tập test tự chụp theo quy tắc 4 là phần riêng). Bootstrap: percentile, 2000 lần "
         "lấy lại ảnh, seed 42.", "",
         "## 1. So sánh test_ext / dev_ext / val_sạch", "",
         "dev_ext đã dùng để chọn mô hình, T và ngưỡng → số dev_ext lạc quan; val_sạch cùng nguồn với train và T khớp trên "
         "chính val_sạch → lạc quan hơn nữa. test_ext là con số không thiên lệch duy nhất.", "",
         "| Chỉ số | test_ext | dev_ext | val_sạch |", "|---|---|---|---|",
         f"| n trong / ngoài phạm vi | {t['n']['trong_pham_vi']} / {t['n']['ngoai_pham_vi']} | {d['n']['trong_pham_vi']} / {d['n']['ngoai_pham_vi']} | {v['n_trong_pham_vi']} / {v['n_ngoai_pham_vi']} (oos_val) |",
         f"| top-1 [CI 95%] | **{_f(t['phan_loai']['top1'])}**{_ci(t['phan_loai']['top1_ci95'])} | {_f(d['phan_loai']['top1'])}{_ci(d['phan_loai']['top1_ci95'])} | {_f(v['phan_loai']['top1'])} |",
         f"| top-3 [CI 95%] | **{_f(t['phan_loai']['top3'])}**{_ci(t['phan_loai']['top3_ci95'])} | {_f(d['phan_loai']['top3'])}{_ci(d['phan_loai']['top3_ci95'])} | {_f(v['phan_loai']['top3'])} |",
         f"| macro-F1 [CI 95%] | **{_f(t['phan_loai']['macro_f1'])}**{_ci(t['phan_loai']['macro_f1_ci95'])} | {_f(d['phan_loai']['macro_f1'])}{_ci(d['phan_loai']['macro_f1_ci95'])} | {_f(v['phan_loai']['macro_f1'])} |",
         f"| ECE trước → sau T | {_f(t['hieu_chinh']['truoc']['ece'])} → {_f(t['hieu_chinh']['sau']['ece'])} | {_f(d['hieu_chinh']['truoc']['ece'])} → {_f(d['hieu_chinh']['sau']['ece'])} | {_f(v['ece_truoc'])} → {_f(v['ece_sau'])} |",
         f"| AUROC từ chối msp / energy / margin | {' / '.join(_f(t['tu_choi'][k]['auroc']) for k in ('msp', 'energy', 'margin'))} | {' / '.join(_f(d['tu_choi'][k]['auroc']) for k in ('msp', 'energy', 'margin'))} | {' / '.join(_f(v['auroc'][k]) for k in ('msp', 'energy', 'margin'))} |",
         f"| 3 mức, trong phạm vi: (a) nhận đúng | {_p(bt['trong_pham_vi']['a_nhan_dung'])} | {_p(bd['trong_pham_vi']['a_nhan_dung'])} | {_p(bv['trong_pham_vi']['a_nhan_dung'])} |",
         f"| (a') nhận sai | {_p(bt['trong_pham_vi']['a2_nhan_sai'])} | {_p(bd['trong_pham_vi']['a2_nhan_sai'])} | {_p(bv['trong_pham_vi']['a2_nhan_sai'])} |",
         f"| (b) có thể là, lớp đúng trong top-3 | {_p(bt['trong_pham_vi']['b_co_the_la_dung_trong_top3'])} | {_p(bd['trong_pham_vi']['b_co_the_la_dung_trong_top3'])} | {_p(bv['trong_pham_vi']['b_co_the_la_dung_trong_top3'])} |",
         f"| (b') có thể là, không trong top-3 | {_p(bt['trong_pham_vi']['b2_co_the_la_khong_trong_top3'])} | {_p(bd['trong_pham_vi']['b2_co_the_la_khong_trong_top3'])} | {_p(bv['trong_pham_vi']['b2_co_the_la_khong_trong_top3'])} |",
         f"| (c) từ chối | {_p(bt['trong_pham_vi']['c_tu_choi'])} | {_p(bd['trong_pham_vi']['c_tu_choi'])} | {_p(bv['trong_pham_vi']['c_tu_choi'])} |",
         f"| (a)+(b) | **{_p(bt['trong_pham_vi']['a_cong_b'])}** | {_p(bd['trong_pham_vi']['a_cong_b'])} | {_p(bv['trong_pham_vi']['a_cong_b'])} |",
         f"| 3 mức, ngoài phạm vi (trọng số nhóm): nhận thẳng | **{_p(bt['ngoai_pham_vi']['nhan_thang'])}** | {_p(bd['ngoai_pham_vi']['nhan_thang'])} | {_p(bv['ngoai_pham_vi']['nhan_thang'])} |",
         f"| vào \"có thể là\" | {_p(bt['ngoai_pham_vi']['co_the_la'])} | {_p(bd['ngoai_pham_vi']['co_the_la'])} | {_p(bv['ngoai_pham_vi']['co_the_la'])} |",
         f"| từ chối | {_p(bt['ngoai_pham_vi']['tu_choi'])} | {_p(bd['ngoai_pham_vi']['tu_choi'])} | {_p(bv['ngoai_pham_vi']['tu_choi'])} |",
         "", "val_sạch: ngoài phạm vi = toàn bộ oos_val, trọng số mỗi tên = 1; dev_ext/test_ext: trọng số mỗi nhóm tu_khoa = 1.",
         "", "## 2. Phân loại trên test_ext", "",
         f"- top-1 {_f(t['phan_loai']['top1'], 4)}{_ci(t['phan_loai']['top1_ci95'])}, top-3 {_f(t['phan_loai']['top3'], 4)}"
         f"{_ci(t['phan_loai']['top3_ci95'])}, macro-F1 {_f(t['phan_loai']['macro_f1'], 4)}{_ci(t['phan_loai']['macro_f1_ci95'])}.",
         "- Theo nguồn ảnh: " + "; ".join(f"{k}: n = {x['n']}, top-1 {_f(x['top1'])}{_ci(x['top1_ci95'])}, top-3 {_f(x['top3'])}, "
                                         f"macro-F1 {_f(x['macro_f1'])}" for k, x in t["theo_nguon"].items()) + ".",
         "", "### 2a. Từng lớp (top-1, CI 95% bootstrap trong lớp; ma trận đầy đủ: runs/.../test_ext/confusion_matrix.csv)", "",
         "| class_id | lớp | n | đúng | top-1 [CI 95%] | dev_ext top-1 |", "|---|---|---|---|---|---|"]
    dl = {x["class_id"]: x for x in d["theo_lop"]}
    for x in t["theo_lop"]:
        L.append(f"| {x['class_id']} | {x['ten_viet']} | {x['n']} | {x['dung']} | {_f(x['top1'], 2)}{_ci(x['ci95'])} | "
                 f"{_f(dl[x['class_id']]['top1'], 2)} ({dl[x['class_id']]['n']}) |")
    L += ["", "### 2b. 10 cặp nhầm nhiều nhất (thật → dự đoán: số ảnh / n lớp thật)", ""]
    L += [f"{i}. {x['that']} → {x['du_doan']}: {x['so_anh']}/{x['n_lop_that']}" for i, x in enumerate(t["cap_nham_nhieu_nhat"], 1)]
    L += ["", "### 2c. 5 nhóm dễ nhầm (quy tắc 11, chỉ số đo được)", "",
          "Tỉ lệ nhầm trong nhóm = ảnh của nhóm bị đoán sang lớp khác TRONG nhóm / tổng ảnh nhóm.", "",
          "| Nhóm | test_ext | dev_ext |", "|---|---|---|"]
    for g, x in t["cap_de_nham"].items():
        y = d["cap_de_nham"][g]
        L.append(f"| {g} | {x['nham_trong_nhom']}/{x['n']} = {_p(x['ti_le'])} | {y['nham_trong_nhom']}/{y['n']} = {_p(y['ti_le'])} |")
    L += [""] + [l.replace("## ", "#### ", 1) if l.startswith("## ") else l for l in cm_md]
    L += ["", "### 2d. Mít / sầu riêng theo dạng ảnh (dang_anh)", "", "| | test_ext | dev_ext |", "|---|---|---|"]
    for k, ten in (("27_nguyen_qua", "Mít nguyên quả"), ("27_mui", "Mít múi"), ("28_nguyen_qua", "Sầu riêng nguyên quả"),
                   ("28_mui", "Sầu riêng múi")):
        x, y = t["theo_dang_anh"][k], d["theo_dang_anh"][k]
        L.append(f"| {ten} | {x['dung']}/{x['n']}{_ci(x['ci95_bootstrap'])} | {y['dung']}/{y['n']} |")
    L += ["", "## 3. Hiệu chỉnh và từ chối trên test_ext", "",
          f"- ECE (15 bin) trước / sau T: {_f(t['hieu_chinh']['truoc']['ece'], 4)} / {_f(t['hieu_chinh']['sau']['ece'], 4)}; "
          f"NLL {_f(t['hieu_chinh']['truoc']['nll'], 4)} / {_f(t['hieu_chinh']['sau']['nll'], 4)}.", "",
          "| Điểm | AUROC | AUROC nhóm gần / xa | FPR@TPR95 |", "|---|---|---|---|"]
    for k in ("msp", "energy", "margin"):
        x = t["tu_choi"][k]
        L.append(f"| {k} | {_f(x['auroc'], 4)} | {_f(x['auroc_gan'], 4)} / {_f(x['auroc_xa'], 4)} | {_p(x['fpr_at_tpr95'])} |")
    a, o = bt["trong_pham_vi"], bt["ngoai_pham_vi"]
    L += ["", f"## 4. Chế độ 3 mức trên test_ext (ngưỡng cố định từ {Path(meta.get('tep_nguong', 'thresholds.json')).name})", "",
          f"Trong phạm vi ({a['n']} ảnh): (a) nhận đúng {_p(a['a_nhan_dung'])} ({a['so_anh']['a']}), (a') nhận sai "
          f"{_p(a['a2_nhan_sai'])} ({a['so_anh']['a2']}), (b) có thể là + đúng trong top-3 {_p(a['b_co_the_la_dung_trong_top3'])} "
          f"({a['so_anh']['b']}), (b') có thể là + không trong top-3 {_p(a['b2_co_the_la_khong_trong_top3'])} ({a['so_anh']['b2']}), "
          f"(c) từ chối {_p(a['c_tu_choi'])} ({a['so_anh']['c']}).", "",
          f"Ngoài phạm vi ({o['n']} ảnh, {t['n']['nhom_ngoai_pham_vi']} nhóm, mỗi nhóm trọng số 1): nhận thẳng {_p(o['nhan_thang'])}, "
          f"\"có thể là\" {_p(o['co_the_la'])}, từ chối {_p(o['tu_choi'])} (theo số ảnh: {o['so_anh_khong_trong_so']['nhan_thang']} / "
          f"{o['so_anh_khong_trong_so']['co_the_la']} / {o['so_anh_khong_trong_so']['tu_choi']}). Ràng buộc khi chọn ngưỡng trên "
          "dev_ext là nhận thẳng ≤ 15%, lọt (nhận + có thể là) ≤ 50%; trên test_ext đây là số đo, không được chỉnh lại.", "",
          "## 5. Tệp", "", f"runs/{meta['run']}/test_ext/: logits.npz, rows.csv, metrics.json, per_class.csv, confusion_matrix.csv, "
          "confusable.md, predictions.csv, so_sanh.json."]
    if meta.get("tep_nguong"):
        L = [l.replace("data_meta/thresholds.json", meta["tep_nguong"]) for l in L]
    if meta.get("freeze"):
        L = [l.replace("(như docs/freeze.md)", f"(như {meta['freeze']})") for l in L]
    if meta.get("ghi_chu"):
        L = [l.replace("test_ext là con số không thiên lệch duy nhất.", meta["ghi_chu"]) for l in L]
        L[1:1] = ["", f"**{meta['ghi_chu']}**"]
    if tap != "test_ext":
        L = [l.replace("test_ext", tap) for l in L]
    return L
