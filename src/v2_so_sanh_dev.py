"""So sánh hai model theo cặp (mặc định v1 b1-aug-manh và v2 v2-aug-manh-bo-sung; v3: --cu v2 --moi v3) (cùng ảnh), CHỈ từ logits đã lưu (không đọc ảnh).

--tap dev_ext (bước 4–5): T, t_cao/t_thap của mỗi model lấy từ runs/<run>/dev_ext/summary.json; logits
  runs/<run>/cache/dev_ext.npz.
--tap test_v2 (bước 7, sau lần chạy duy nhất của eval_test.py): T, t_cao/t_thap từ data_meta/thresholds.json (v1) và
  data_meta/thresholds_v2.json (v2); logits runs/<run>/test_v2/logits.npz. KHÔNG dùng để chọn model.
Tính lại và assert khớp số đã báo (summary.json / test_v2/metrics.json), rồi bootstrap theo cặp 2000 lần
(numpy default_rng(42)):
  - trong phạm vi (lấy lại ảnh): top-1 đúng; (a)+(b) = chấp nhận đúng (msp >= t_cao và top-1 đúng) hoặc "có thể là"
    (t_thap <= msp < t_cao) có nhãn đúng trong top-3;
  - ngoài phạm vi (lấy lại NHÓM tu_khoa, mỗi nhóm trọng số 1): tỉ lệ lọt (chấp nhận + có thể là), chấp nhận thẳng.

Chạy: python -I src/v2_so_sanh_dev.py [--tap dev_ext|test_v2] [--cu v1|v2] [--moi v2|v3]
Đầu ra: runs/<run của --moi>/<tap>/so_cap_<--cu>.json (mặc định runs/v2-aug-manh-bo-sung/<tap>/so_cap_v1.json)
"""
import argparse
import csv
import json
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
V1, V2, V3 = "b1-aug-manh", "v2-aug-manh-bo-sung", "v3-aug-manh-bo-sung"
TH = {V1: "thresholds.json", V2: "thresholds_v2.json", V3: "thresholds_v3.json"}
TEN = {"v1": V1, "v2": V2, "v3": V3}
CU, MOI = "v1", "v2"  # nhãn khóa trong json, đặt lại ở main()
N_BOOT, SEED = 2000, 42


def softmax(x):
    x = x - x.max(1, keepdims=True)
    e = np.exp(x)
    return e / e.sum(1, keepdims=True)


def doc(run, tap):
    d = ROOT / "runs" / run
    if tap == "dev_ext":
        s = json.loads((d / "dev_ext/summary.json").read_text(encoding="utf-8"))
        z = np.load(d / "cache/dev_ext.npz", allow_pickle=False)
        rows = {r["image_id"]: r for r in csv.DictReader((d / "dev_ext/predictions.csv").open(encoding="utf-8-sig"))}
        T, b = s["T_val_sach"], s["ba_muc"]
        kiem = {"top1": s["phan_loai"]["top1"], "a_cong_b": b["trong_pham_vi"]["a_cong_b"],
                "lot": b["ngoai_pham_vi"]["chap_nhan"] + b["ngoai_pham_vi"]["co_the_la"]}
    else:
        th = json.loads((ROOT / "data_meta" / TH[run]).read_text(encoding="utf-8"))
        m = json.loads((d / "test_v2/metrics.json").read_text(encoding="utf-8"))
        z = np.load(d / "test_v2/logits.npz", allow_pickle=False)
        rows = {r["image_id"]: r for r in csv.DictReader((d / "test_v2/rows.csv").open(encoding="utf-8-sig"))}
        T, b = th["temperature"], th["che_do_3_muc"]
        kiem = {"top1": m["phan_loai"]["top1"], "a_cong_b": m["ba_muc"]["trong_pham_vi"]["a_cong_b"],
                "lot": m["ba_muc"]["ngoai_pham_vi"]["lot_qua"]}
    return z, rows, T, b["t_cao"], b["t_thap"], kiem


def chi_tiet(run, tap):
    z, rows, T, t_cao, t_thap, kiem = doc(run, tap)
    ids = [str(i) for i in z["ids"]]
    ins = np.array([rows[i]["class_id"] != "oos" for i in ids])
    y = np.array([int(rows[i]["class_id"]) - 1 if ins[k] else -1 for k, i in enumerate(ids)])
    p = softmax(z["logits"].astype(np.float64) / T)
    msp, top1 = p.max(1), p.argmax(1)
    top3 = np.argsort(-p, 1)[:, :3]
    cao, thap = msp >= t_cao, (msp >= t_thap) & (msp < t_cao)
    dung = top1 == y
    ab = (cao & dung) | (thap & (top3 == y[:, None]).any(1))
    nhom = [rows[i]["tu_khoa"] for i in ids]
    # kiểm tra khớp số đã báo (ngoài phạm vi: trọng số mỗi nhóm tu_khoa = 1)
    lot = (cao | thap)[~ins]
    g = np.array(nhom)[~ins]
    lot_w = np.mean([lot[g == k].mean() for k in sorted(set(g))])
    assert abs(dung[ins].mean() - kiem["top1"]) < 1e-9, (run, dung[ins].mean(), kiem["top1"])
    assert abs(ab[ins].mean() - kiem["a_cong_b"]) < 1e-9, (run, ab[ins].mean(), kiem["a_cong_b"])
    assert abs(lot_w - kiem["lot"]) < 1e-9, (run, lot_w, kiem["lot"])
    trong = {i: (bool(dung[k]), bool(ab[k])) for k, i in enumerate(ids) if ins[k]}
    ngoai = {i: (nhom[k], bool(cao[k] | thap[k]), bool(cao[k])) for k, i in enumerate(ids) if not ins[k]}
    return trong, ngoai, {"T": T, "t_cao": t_cao, "t_thap": t_thap}


def cap_nhom(g, a, b):
    """Ngoài phạm vi: tỉ lệ có trọng số nhóm (mỗi nhóm = 1), bootstrap lấy lại nhóm."""
    g, a, b = np.asarray(g), np.asarray(a, float), np.asarray(b, float)
    ks = sorted(set(g))
    ma = np.array([a[g == k].mean() for k in ks])
    mb = np.array([b[g == k].mean() for k in ks])
    rng = np.random.default_rng(SEED)
    idx = rng.integers(0, len(ks), size=(N_BOOT, len(ks)))
    h = (mb[idx] - ma[idx]).mean(1)
    return {"n_anh": len(a), "n_nhom": len(ks), CU: ma.mean(), MOI: mb.mean(), f"hieu_{MOI}_tru_{CU}": mb.mean() - ma.mean(),
            "ci95": [float(np.percentile(h, 2.5)), float(np.percentile(h, 97.5))]}


def cap(a, b):
    a, b = np.asarray(a, float), np.asarray(b, float)
    rng = np.random.default_rng(SEED)
    idx = rng.integers(0, len(a), size=(N_BOOT, len(a)))
    h = (b[idx] - a[idx]).mean(1)
    return {"n": len(a), CU: a.mean(), MOI: b.mean(), f"hieu_{MOI}_tru_{CU}": b.mean() - a.mean(),
            "ci95": [float(np.percentile(h, 2.5)), float(np.percentile(h, 97.5))],
            f"chi_{CU}_dung": int(((a == 1) & (b == 0)).sum()), f"chi_{MOI}_dung": int(((a == 0) & (b == 1)).sum())}


def main(argv=None):
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser()
    ap.add_argument("--tap", default="dev_ext", choices=["dev_ext", "test_v2"])
    ap.add_argument("--cu", default="v1", choices=sorted(TEN))
    ap.add_argument("--moi", default="v2", choices=sorted(TEN))
    a = ap.parse_args(argv)
    global CU, MOI
    tap, CU, MOI = a.tap, a.cu, a.moi
    assert CU != MOI
    r1, o1, n1 = chi_tiet(TEN[CU], tap)
    r2, o2, n2 = chi_tiet(TEN[MOI], tap)
    assert set(r1) == set(r2) and set(o1) == set(o2), "hai run khác tập ảnh"
    ids, oid = sorted(r1), sorted(o1)
    g = [o1[i][0] for i in oid]
    out = {"tap": tap,
           "cach_tinh": f"bootstrap theo cặp {N_BOOT} lần, numpy default_rng({SEED}); trong phạm vi lấy lại ảnh, ngoài phạm "
                        "vi lấy lại nhóm tu_khoa (mỗi nhóm trọng số 1); mỗi model dùng T, t_cao, t_thap của chính nó",
           CU: TEN[CU], MOI: TEN[MOI],
           "top1": cap([r1[i][0] for i in ids], [r2[i][0] for i in ids]),
           "a_cong_b": cap([r1[i][1] for i in ids], [r2[i][1] for i in ids]),
           "oos_lot": cap_nhom(g, [o1[i][1] for i in oid], [o2[i][1] for i in oid]),
           "oos_chap_nhan_thang": cap_nhom(g, [o1[i][2] for i in oid], [o2[i][2] for i in oid]),
           f"nguong_{CU}": n1, f"nguong_{MOI}": n2}
    p = ROOT / "runs" / TEN[MOI] / tap / f"so_cap_{CU}.json"
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps(out, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
