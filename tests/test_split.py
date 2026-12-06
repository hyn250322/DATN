import csv
import json
import sys
from collections import Counter, defaultdict
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))
from dedupe import META  # noqa: E402
from split_data import CONFIG, OOS, WEIGHTS  # noqa: E402


def _read(p):
    if not p.exists():
        pytest.skip(f"chưa có {p.name}")
    with p.open(encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


@pytest.fixture(scope="module")
def meta_rows():
    rows = _read(META)
    if "split" not in rows[0]:
        pytest.skip("chưa chạy split_data.py")
    return rows


def test_split_only_ok_and_no_test(meta_rows):
    assert {r["split"] for r in meta_rows} <= {"train", "val", ""}
    assert all((r["split"] != "") == (r["trang_thai"] == "ok") for r in meta_rows)


def test_no_dup_group_in_both(meta_rows):
    s = defaultdict(set)
    for r in meta_rows:
        if r["split"] and r["dup_group"]:
            s[r["dup_group"]].add(r["split"])
    assert all(len(v) == 1 for v in s.values())


def test_min_val_per_class(meta_rows):
    cfg = json.loads(CONFIG.read_text(encoding="utf-8"))
    val = Counter(r["class_id"] for r in meta_rows if r["split"] == "val")
    assert len(val) == 30
    assert min(val.values()) >= cfg["min_val_per_class"]


def test_class_weights(meta_rows):
    w = _read(WEIGHTS)
    train = Counter(r["class_id"] for r in meta_rows if r["split"] == "train")
    assert {r["class_id"] for r in w} == set(train)
    assert all(int(r["n_train"]) == train[r["class_id"]] for r in w)
    n = sum(train.values())
    assert abs(sum(int(r["n_train"]) * float(r["class_weight"]) for r in w) - n) / n < 1e-3


def test_oos_disjoint_from_inscope(meta_rows):
    oos = _read(OOS)
    in_sha = {r["sha256"] for r in meta_rows}
    used = [r for r in oos if r["split_oos"]]
    assert all(r["trang_thai"] == "ok" for r in used)
    assert not any(r["sha256"] in in_sha for r in used)
    per = Counter(r["ten_chuan"] for r in used if r["split_oos"] == "oos_val")
    assert max(per.values()) <= 100
