"""eval_dev_ext: chỉ dev_ext, và 3 quy tắc chọn ngưỡng."""
import csv
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))
from eval_dev_ext import bootstrap_ci, dev_rows, pick_thresholds, weights_by  # noqa: E402


def test_dev_rows_never_include_test_ext():
    rows = dev_rows()
    with (ROOT / "data_meta/external_split.csv").open(encoding="utf-8-sig") as f:
        sp = {r["image_id"]: r["split_ext"] for r in csv.DictReader(f)}
    assert rows and all(sp[r["image_id"]] == "dev_ext" for r in rows)
    assert len(rows) == sum(v == "dev_ext" for v in sp.values())


def test_weights_sum_one_per_group():
    w = weights_by(["a", "a", "b", "c", "c", "c"])
    assert np.isclose(w[:2].sum(), 1) and np.isclose(w[2], 1) and np.isclose(w[3:].sum(), 1)


def test_pick_thresholds_rules():
    s_in = np.linspace(0.5, 1.0, 100)
    correct = np.ones(100)
    s_out = np.linspace(0.0, 0.7, 50)
    w = np.ones(50)
    t = pick_thresholds(s_in, correct, s_out, w)
    assert t["uu_tien_khong_nhan_nham"]["fpr_oos"] <= 0.01
    assert abs(t["uu_tien_khong_bo_sot"]["tpr"] - 0.95) <= 0.02
    cb = t["can_bang"]
    assert cb["tpr"] - cb["fpr_oos"] >= t["uu_tien_khong_bo_sot"]["tpr"] - t["uu_tien_khong_bo_sot"]["fpr_oos"] - 1e-9
    # Thứ tự ba ngưỡng không được bảo đảm (Youden J có thể ở TPR > 95%) -> không kiểm ở đây, báo cáo ghi thứ tự thực tế.


def test_bootstrap_ci():
    lo, hi = bootstrap_ci([1] * 7 + [0] * 3)
    assert 0.3 <= lo < 0.7 < hi <= 1.0
    assert bootstrap_ci([1, 1, 1]) == [1.0, 1.0] and bootstrap_ci([]) is None
    assert bootstrap_ci([1, 0] * 10) == bootstrap_ci([1, 0] * 10)  # seed cố định


def test_dang_anh_27_28_complete():
    from eval_dev_ext import theo_dang_anh
    rows = [r for r in dev_rows() if r["class_id"] != "oos"]
    out = theo_dang_anh(rows, [1.0] * len(rows))  # assert bên trong: mọi ảnh 27/28 có dang_anh
    assert sum(v["n"] for v in out.values()) == sum(r["class_id"] in ("27", "28") for r in rows)
