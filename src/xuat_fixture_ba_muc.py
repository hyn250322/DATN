"""Xuất app/test/fixtures/ba_muc_dev_ext.json: logits dev_ext của model chốt (cache, không chạy lại model) + mức 3 mức,
top-3 và MSP do Python tính, để test Dart (decide) so khớp từng ảnh. Chỉ dev_ext (không dùng test_ext), không có ảnh.

T, t_cao, t_thap đọc từ tệp ngưỡng của model dùng trong app (sync_app_assets.APP_THRESHOLDS); run từ
APP_MODEL_DIR/model_config.json (nguon_run).
Chạy: python -I src/xuat_fixture_ba_muc.py
"""
import json
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))
from sync_app_assets import APP_MODEL_DIR, APP_THRESHOLDS  # noqa: E402
OUT = ROOT / "app/test/fixtures/ba_muc_dev_ext.json"


def muc_python(logits, T, t_cao, t_thap):
    z = np.asarray(logits, np.float64) / T
    e = np.exp(z - z.max(1, keepdims=True))
    p = e / e.sum(1, keepdims=True)
    msp = p.max(1)
    muc = np.where(msp >= t_cao, "nhan", np.where(msp >= t_thap, "coTheLa", "tuChoi"))
    top3 = np.argsort(-p, 1, kind="stable")[:, :3]
    return msp, muc, top3


def main(argv=None):
    sys.stdout.reconfigure(encoding="utf-8")
    cfg = json.loads((ROOT / APP_MODEL_DIR / "model_config.json").read_text(encoding="utf-8"))
    th = json.loads((ROOT / APP_THRESHOLDS).read_text(encoding="utf-8"))
    T, t_cao, t_thap = th["temperature"], th["che_do_3_muc"]["t_cao"], th["che_do_3_muc"]["t_thap"]
    z = np.load(ROOT / "runs" / cfg["nguon_run"] / "cache/dev_ext.npz")
    ids, logits = [str(x) for x in z["ids"]], z["logits"].astype(np.float32)
    assert all(i.startswith("EXT-") for i in ids) and len(ids) == 233
    msp, muc, top3 = muc_python(logits, T, t_cao, t_thap)
    order = cfg["thu_tu_lop"]
    out = {"nguon": f"runs/{cfg['nguon_run']}/cache/dev_ext.npz (dev_ext, không phải test_ext)",
           "T": T, "t_cao": t_cao, "t_thap": t_thap,
           "anh": [{"id": i, "logits": [float(v) for v in lg], "muc": str(m), "msp": float(s),
                    "top3": [order[k] for k in t3]} for i, lg, m, s, t3 in zip(ids, logits, muc, msp, top3)]}
    OUT.write_text(json.dumps(out, ensure_ascii=False) + "\n", encoding="utf-8")
    dem = {m: int((muc == m).sum()) for m in ("nhan", "coTheLa", "tuChoi")}
    gan = float(np.min(np.minimum(np.abs(msp - t_cao), np.abs(msp - t_thap))))
    print(f"{len(ids)} ảnh -> {OUT.relative_to(ROOT)}; {dem}; MSP gần ngưỡng nhất cách {gan:.3e}")


if __name__ == "__main__":
    main()
