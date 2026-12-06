import sys
from collections import Counter
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))
from calibrate import at_tpr, auroc, ece, fit_temperature, nll, oos_weights, split_oos, split_val  # noqa: E402
from data_common import load_split_rows  # noqa: E402
from val_leak_audit import l2n, nn_same_other  # noqa: E402


def test_ece_perfect_and_off():
    conf = np.array([0.9] * 10)
    assert ece(conf, np.array([1.0] * 9 + [0.0]))[0] < 1e-9
    assert abs(ece(conf, np.zeros(10))[0] - 0.9) < 1e-9


def test_temperature_recovers_overconfidence():
    rng = np.random.default_rng(0)
    true_logits = rng.normal(0, 2, (4000, 5))
    p = np.exp(true_logits) / np.exp(true_logits).sum(1, keepdims=True)
    y = np.array([rng.choice(5, p=pi) for pi in p])  # nhãn lấy đúng theo softmax(true_logits) -> đã hiệu chỉnh
    over = true_logits * 3.0  # mô hình quá tự tin gấp 3
    T = fit_temperature(over, y)
    assert 2.5 < T < 3.5
    assert nll(over, y, T) < nll(over, y, 1.0)


def test_split_val_groups_and_balance():
    rows = load_split_rows()["val"]
    sp = split_val(rows, 42)
    assert set(sp) == {r["image_id"] for r in rows}
    g = {}
    for r in rows:
        if r["dup_group"]:
            assert g.setdefault(r["dup_group"], sp[r["image_id"]]) == sp[r["image_id"]]
    per = Counter((r["class_id"], sp[r["image_id"]]) for r in rows)
    for cid in {r["class_id"] for r in rows}:
        assert abs(per[(cid, "A")] - per[(cid, "B")]) <= 2
    assert sp == split_val(rows, 42)


def test_split_oos_per_name():
    rows = [{"image_id": f"x{i}", "ten_chuan": "a" if i < 10 else "b"} for i in range(13)]
    sp = split_oos(rows, 42)
    assert Counter(sp[f"x{i}"] for i in range(10)) == Counter({"A": 5, "B": 5})


def test_oos_weights_equal_per_name():
    w = oos_weights(["a", "a", "a", "b"])
    assert np.allclose(w, [1 / 3, 1 / 3, 1 / 3, 1.0])


def test_auroc_weighted_by_name():
    s_in = np.array([0.9, 0.8])
    # tên 'a' có 3 ảnh điểm cao, tên 'b' 1 ảnh điểm thấp -> mỗi tên nặng ngang nhau
    s_out = np.array([0.95, 0.95, 0.95, 0.1])
    w = oos_weights(["a", "a", "a", "b"])
    assert abs(auroc(s_in, s_out, w) - 0.5) < 1e-9


def test_at_tpr():
    s = np.linspace(0, 1, 101)
    assert abs((s >= at_tpr(s, 0.9)).mean() - 0.9) < 0.02


def test_nn_same_other():
    ft = l2n(np.array([[1, 0], [0, 1], [1, 1]], dtype=np.float32))
    yt = np.array([0, 1, 0])
    fv = l2n(np.array([[1, 0.1]], dtype=np.float32))
    same, arg, other = nn_same_other(fv, np.array([0]), ft, yt)
    assert arg[0] == 0 and same[0] > other[0]
