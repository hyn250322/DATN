import csv
import io
import sys
from collections import defaultdict
from pathlib import Path

import pytest
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))
from dedupe import DSU, FIELDS, META, near_pairs, phash, split_of  # noqa: E402


def _img(seed):
    im = Image.new("RGB", (256, 256), "white")
    d = ImageDraw.Draw(im)
    for k in range(6):
        x, y = (seed * 37 + k * 53) % 200, (seed * 91 + k * 29) % 200
        d.ellipse([x, y, x + 50, y + 40], fill=((seed * 50 + k * 40) % 256, 80, 160))
    return im


def test_phash_stable_under_resize_and_jpeg():
    a = _img(1)
    buf = io.BytesIO()
    a.save(buf, "JPEG", quality=60)
    h = phash(a)
    assert bin(h ^ phash(a.resize((120, 120)))).count("1") <= 6
    assert bin(h ^ phash(Image.open(buf))).count("1") <= 6


def test_phash_differs_for_different_images():
    assert bin(phash(_img(1)) ^ phash(_img(7))).count("1") > 6


def test_near_pairs_threshold():
    hs = [0, 0b111, 0b1111111, (1 << 64) - 1]
    assert near_pairs(hs, 6) == [(0, 1, 3), (1, 2, 4)]


def test_dsu_transitive():
    u = DSU(4)
    u.union(0, 1)
    u.union(1, 2)
    assert u.find(2) == u.find(0) != u.find(3)


def test_split_of():
    assert split_of(("Vegetable Images", "validation")) == "val"
    assert split_of(("dataset", "train")) == "train"
    assert split_of(("Fruits_Vegetables_Dataset(12000)", "Fruits")) == "none"


@pytest.fixture(scope="module")
def meta_rows():
    if not META.exists():
        pytest.skip("chưa chạy dedupe.py")
    with META.open(encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


def test_metadata_columns_and_ids(meta_rows):
    assert list(meta_rows[0].keys()) in (FIELDS, FIELDS + ["split"])  # split thêm bởi split_data.py
    assert len({r["image_id"] for r in meta_rows}) == len(meta_rows)
    assert {r["trang_thai"] for r in meta_rows} <= {"ok", "duplicate_removed", "invalid", "label_conflict"}
    assert {int(r["class_id"]) for r in meta_rows} <= set(range(1, 31))


def test_each_dup_group_keeps_exactly_one(meta_rows):
    g = defaultdict(list)
    for r in meta_rows:
        if r["dup_group"]:
            g[r["dup_group"]].append(r)
    for mem in g.values():
        assert len(mem) >= 2
        n_ok = sum(r["trang_thai"] == "ok" for r in mem)
        # nhóm có ảnh label_conflict có thể mất ảnh đại diện (không chọn lại)
        assert n_ok == 1 or (n_ok == 0 and any(r["trang_thai"] == "label_conflict" for r in mem))
        assert len({r["class_id"] for r in mem}) == 1
    assert all(r["dup_group"] for r in meta_rows if r["trang_thai"] == "duplicate_removed")


def test_no_file_deleted(meta_rows):
    assert all((ROOT / r["duong_dan"]).is_file() for r in meta_rows)
