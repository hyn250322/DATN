import csv
import json
import sys
from collections import Counter
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))
from data_common import epoch_indices, load_roots, load_split_rows, resolve_path  # noqa: E402

CAP = 800


@pytest.fixture(scope="module")
def train_labels():
    rows = load_split_rows()["train"]
    if not rows:
        pytest.skip("chưa có split")
    return [r["class_id"] for r in rows]


def test_cap_per_class_and_full_small_classes(train_labels):
    n = Counter(train_labels)
    got = Counter(train_labels[i] for i in epoch_indices(train_labels, CAP, 42, 0))
    for c, k in n.items():
        assert got[c] == min(k, CAP)


def test_cap_resampled_each_epoch_and_deterministic(train_labels):
    e0 = epoch_indices(train_labels, CAP, 42, 0)
    e1 = epoch_indices(train_labels, CAP, 42, 1)
    assert e0 == epoch_indices(train_labels, CAP, 42, 0)
    big = {c for c, k in Counter(train_labels).items() if k > CAP}
    assert big, "cần ít nhất một lớp > cap"
    for c in big:
        s0 = {i for i in e0 if train_labels[i] == c}
        s1 = {i for i in e1 if train_labels[i] == c}
        assert s0 != s1


def test_cap_none_keeps_all():
    labels = [0, 0, 1, 2, 2, 2]
    assert sorted(epoch_indices(labels, None, 0, 0)) == list(range(6))


def test_local_paths_exist():
    roots = load_roots(ROOT / "data_meta/data_roots.json")
    sp = load_split_rows()
    rows = sp["train"][::500] + sp["val"][::200]
    assert rows and all(resolve_path(r, roots).is_file() for r in rows)


def test_kaggle_mapping_rewrites_prefix():
    roots = load_roots(ROOT / "data_meta/data_roots_kaggle.json")
    r = {"image_id": "x", "bo_nguon": "S9", "duong_dan": "data/raw/kaggle/marquis03__fruits-100/train/banana/0.jpg"}
    assert resolve_path(r, roots).as_posix().endswith("/kaggle/input/datasets/marquis03/fruits-100/train/banana/0.jpg")
    with pytest.raises(ValueError):
        resolve_path({**r, "duong_dan": "khac/train/banana/0.jpg"}, roots)


def test_roots_cover_all_sources():
    bos = {r["bo_nguon"] for s in load_split_rows().values() for r in s}
    for name in ("data_roots.json", "data_roots_kaggle.json"):
        assert bos <= set(load_roots(ROOT / "data_meta" / name))


def test_train_one_step(tmp_path):
    import train
    run_dir = train.main(["--run_name", "pytest", "--runs_dir", str(tmp_path), "--no_pretrained",
                          "--max_samples", "8", "--batch_size", "4", "--img_size", "64", "--epochs", "1",
                          "--num_workers", "0", "--device", "cpu"])
    with (run_dir / "metrics.csv").open(encoding="utf-8-sig") as f:
        rows = list(csv.DictReader(f))
    assert len(rows) == 1 and int(rows[0]["n_train"]) == 8
    for name in ("best.pt", "last.pt", "config.json", "env.json", "log.txt"):
        assert (run_dir / name).exists()
    assert json.loads((run_dir / "config.json").read_text(encoding="utf-8"))["use_class_weight"] is False
