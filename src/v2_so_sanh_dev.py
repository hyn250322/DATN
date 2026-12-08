"""v2 bước 4–5: so sánh v1 (b1-aug-manh) và v2 (v2-aug-manh-bo-sung) trên dev_ext, theo cặp (cùng ảnh).

Mỗi model dùng T và t_cao/t_thap của CHÍNH nó (runs/<run>/dev_ext/summary.json, do src/eval_dev_ext.py chọn
theo đúng quy tắc ba_muc). Tính lại từ đệm logits runs/<run>/cache/dev_ext.npz để kiểm tra khớp summary, rồi
bootstrap theo cặp 2000 lần (numpy default_rng(42)) trên 182 ảnh trong phạm vi cho:
  - top-1 đúng;
  - (a)+(b): chấp nhận đúng (msp >= t_cao và top-1 đúng) hoặc "có thể là" có nhãn đúng trong top-3.
Không đọc test_ext / test_v2.

Chạy: python -I src/v2_so_sanh_dev.py
Đầu ra: runs/v2-aug-manh-bo-sung/dev_ext/so_cap_v1.json
"""
import csv
import json
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
V1, V2 = "b1-aug-manh", "v2-aug-manh-bo-sung"
N_BOOT, SEED = 2000, 42


def softmax(x):
    x = x - x.max(1, keepdims=True)
    e = np.exp(x)
    return e / e.sum(1, keepdims=True)


def chi_tiet(run):
    d = ROOT / "runs" / run
    s = json.loads((d / "dev_ext/summary.json").read_text(encoding="utf-8"))
    z = np.load(d / "cache/dev_ext.npz", allow_pickle=False)
    pred = {r["image_id"]: r for r in csv.DictReader((d / "dev_ext/predictions.csv").open(encoding="utf-8-sig"))}
    ids = [str(i) for i in z["ids"]]
    ins = np.array([pred[i]["class_id"] != "oos" for i in ids])
    y = np.array([int(pred[i]["class_id"]) - 1 if pred[i]["class_id"] != "oos" else -1 for i in ids])
    p = softmax(z["logits"].astype(np.float64) / s["T_val_sach"])
    msp, top1 = p.max(1), p.argmax(1)
    top3 = np.argsort(-p, 1)[:, :3]
    b = s["ba_muc"]
    cao, thap = msp >= b["t_cao"], (msp >= b["t_thap"]) & (msp < b["t_cao"])
    dung = top1 == y
    trong3 = (top3 == y[:, None]).any(1)
    ab = (cao & dung) | (thap & trong3)
    # kiểm tra khớp summary.json
    assert abs(dung[ins].mean() - s["phan_loai"]["top1"]) < 1e-9, (run, dung[ins].mean(), s["phan_loai"]["top1"])
    assert abs(ab[ins].mean() - b["trong_pham_vi"]["a_cong_b"]) < 1e-9, (run, ab[ins].mean())
    return {i: (bool(dung[k]), bool(ab[k])) for k, i in enumerate(ids) if ins[k]}, s


def cap(a, b):
    a, b = np.asarray(a, float), np.asarray(b, float)
    rng = np.random.default_rng(SEED)
    idx = rng.integers(0, len(a), size=(N_BOOT, len(a)))
    h = (b[idx] - a[idx]).mean(1)
    return {"n": len(a), "v1": a.mean(), "v2": b.mean(), "hieu_v2_tru_v1": b.mean() - a.mean(),
            "ci95": [float(np.percentile(h, 2.5)), float(np.percentile(h, 97.5))],
            "chi_v1_dung": int(((a == 1) & (b == 0)).sum()), "chi_v2_dung": int(((a == 0) & (b == 1)).sum())}


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    r1, s1 = chi_tiet(V1)
    r2, s2 = chi_tiet(V2)
    assert set(r1) == set(r2), "hai run khác tập ảnh dev_ext"
    ids = sorted(r1)
    out = {"cach_tinh": f"bootstrap theo cặp {N_BOOT} lần trên ảnh trong phạm vi dev_ext, numpy default_rng({SEED}); "
                        "mỗi model dùng T, t_cao, t_thap của chính nó",
           "v1": V1, "v2": V2,
           "top1": cap([r1[i][0] for i in ids], [r2[i][0] for i in ids]),
           "a_cong_b": cap([r1[i][1] for i in ids], [r2[i][1] for i in ids])}
    for k, s in (("nguong_v1", s1), ("nguong_v2", s2)):
        out[k] = {"T": s["T_val_sach"], "t_cao": s["ba_muc"]["t_cao"], "t_thap": s["ba_muc"]["t_thap"]}
    p = ROOT / "runs" / V2 / "dev_ext/so_cap_v1.json"
    p.write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps(out, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
