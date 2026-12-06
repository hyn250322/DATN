"""Chép assets cho app: model phải đúng sha256 trong config, sai thì không chép gì."""
import json
import shutil
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))
from sync_app_assets import sha256, sync  # noqa: E402


def make(tmp_path, tep="m.tflite", sha=None):
    (tmp_path / "model").mkdir()
    (tmp_path / "data_meta").mkdir()
    (tmp_path / "model/labels.csv").write_text("class_id,ten_viet\n", encoding="utf-8")
    (tmp_path / "data_meta/nutrition.sqlite").write_bytes(b"db")
    cfg = {}
    if tep:
        (tmp_path / "model" / tep).write_bytes(b"model")
        cfg = {"tep_mo_hinh": tep, "tep_sha256": sha or sha256(tmp_path / "model" / tep)}
    (tmp_path / "model/model_config.json").write_text(json.dumps(cfg), encoding="utf-8")


def test_copies_model_and_removes_old_one(tmp_path):
    make(tmp_path)
    (tmp_path / "app/assets/model").mkdir(parents=True)
    (tmp_path / "app/assets/model/cu.tflite").write_bytes(b"cu")
    done = sync(tmp_path)
    assert "app/assets/model/m.tflite" in done and "app/assets/db/nutrition.sqlite" in done
    assert not (tmp_path / "app/assets/model/cu.tflite").exists()


def test_wrong_sha_refused_nothing_copied(tmp_path):
    make(tmp_path, sha="0" * 64)
    with pytest.raises(SystemExit, match="sha256"):
        sync(tmp_path)
    assert not (tmp_path / "app").exists()


def test_missing_model_needs_flag(tmp_path):
    make(tmp_path, tep=None)
    with pytest.raises(SystemExit, match="tep_mo_hinh"):
        sync(tmp_path)
    assert "app/assets/model/model_config.json" in sync(tmp_path, allow_missing_model=True)


def test_config_names_missing_file(tmp_path):
    make(tmp_path)
    shutil.move(tmp_path / "model/m.tflite", tmp_path / "x")
    with pytest.raises(SystemExit, match="thiếu"):
        sync(tmp_path)
