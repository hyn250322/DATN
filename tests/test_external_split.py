"""Chia dev_ext/test_ext theo tác giả, phân tầng theo tu_khoa."""
import sys
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))
from external_split import chia  # noqa: E402


def mau():
    rows, k = [], 0
    for lop in range(1, 11):
        for tg in range(12):  # 12 tác giả mỗi lớp, 1-3 ảnh
            for _ in range(1 + (tg % 3)):
                k += 1
                rows.append({"image_id": f"E-{k:04d}", "tu_khoa": str(lop), "nhom": f"wm:t{lop}_{tg}"})
    for j in range(6):  # tác giả có ảnh ở nhiều lớp
        for lop in range(1, 11):
            k += 1
            rows.append({"image_id": f"E-{k:04d}", "tu_khoa": str(lop), "nhom": f"wm:chung{j}"})
    return rows


def test_author_on_one_side_and_ratio():
    rows = mau()
    sp = chia(rows, 0.3, 42)
    phia = defaultdict(set)
    for r in rows:
        phia[r["nhom"]].add(sp[r["image_id"]])
    assert all(len(s) == 1 for s in phia.values())
    tong = Counter(r["tu_khoa"] for r in rows)
    dev = Counter(r["tu_khoa"] for r in rows if sp[r["image_id"]] == "dev_ext")
    for k in tong:
        assert abs(dev[k] / tong[k] - 0.3) < 0.12, (k, dev[k], tong[k])


def test_deterministic_and_seed_matters():
    rows = mau()
    assert chia(rows, 0.3, 42) == chia(list(reversed(rows)), 0.3, 42)
    assert chia(rows, 0.3, 42) != chia(rows, 0.3, 7)
