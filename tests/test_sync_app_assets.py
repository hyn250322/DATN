"""Chép assets cho app: model phải đúng sha256 trong config, sai thì không chép gì."""
import json
import shutil
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))
from sync_app_assets import APP_MODEL_DIR, APP_THRESHOLDS, sha256, sync  # noqa: E402

M = APP_MODEL_DIR


def make(tmp_path, tep="m.tflite", sha=None):
    (tmp_path / M).mkdir()
    (tmp_path / "data_meta").mkdir()
    (tmp_path / M / "labels.csv").write_text("class_id,ten_viet\n", encoding="utf-8")
    (tmp_path / "data_meta/nutrition.sqlite").write_bytes(b"db")
    cfg = {}
    if tep:
        (tmp_path / M / tep).write_bytes(b"model")
        cfg = {"tep_mo_hinh": tep, "tep_sha256": sha or sha256(tmp_path / M / tep)}
    (tmp_path / M / "model_config.json").write_text(json.dumps(cfg), encoding="utf-8")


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
    shutil.move(tmp_path / M / "m.tflite", tmp_path / "x")
    with pytest.raises(SystemExit, match="thiếu"):
        sync(tmp_path)


def _them_nguong(tmp_path, cfg_extra, th):
    p = tmp_path / M / "model_config.json"
    cfg = json.loads(p.read_text(encoding="utf-8"))
    p.write_text(json.dumps({**cfg, **cfg_extra}), encoding="utf-8")
    (tmp_path / APP_THRESHOLDS).write_text(json.dumps(th), encoding="utf-8")


TH = {"temperature": 0.5753902475650094, "che_do_3_muc": {"t_cao": 0.9909754256877116, "t_thap": 0.7278133294702177}}


def test_nguong_khop_thresholds_thi_chep(tmp_path):
    make(tmp_path)
    _them_nguong(tmp_path, {"nhiet_do_T": TH["temperature"], "che_do_3_muc": dict(TH["che_do_3_muc"])}, TH)
    assert "app/assets/model/model_config.json" in sync(tmp_path)


@pytest.mark.parametrize("cfg_extra, msg", [
    ({"nhiet_do_T": 0.58, "che_do_3_muc": TH["che_do_3_muc"]}, "nhiet_do_T"),
    ({"nhiet_do_T": TH["temperature"], "che_do_3_muc": {"t_cao": 0.99, "t_thap": TH["che_do_3_muc"]["t_thap"]}}, "t_cao"),
    ({"nhiet_do_T": TH["temperature"]}, "t_thap"),
])
def test_nguong_lech_thresholds_thi_tu_choi(tmp_path, cfg_extra, msg):
    make(tmp_path)
    _them_nguong(tmp_path, cfg_extra, TH)
    with pytest.raises(SystemExit, match=msg):
        sync(tmp_path)
    assert not (tmp_path / "app").exists()


def test_config_that_khop_thresholds_that():
    from sync_app_assets import kiem_nguong
    # v1 (docs/freeze.md) và model đang dùng trong app (APP_MODEL_DIR / APP_THRESHOLDS)
    kiem_nguong(json.loads((ROOT / "model/model_config.json").read_text(encoding="utf-8")), ROOT / "data_meta/thresholds.json")
    kiem_nguong(json.loads((ROOT / M / "model_config.json").read_text(encoding="utf-8")), ROOT / APP_THRESHOLDS)


def test_assets_app_dung_model_chon():
    """app/assets/model phải đúng bản trong APP_MODEL_DIR (config, nhãn, .tflite cùng sha256)."""
    cfg = json.loads((ROOT / M / "model_config.json").read_text(encoding="utf-8"))
    a = ROOT / "app/assets/model"
    assert sha256(a / "model_config.json") == sha256(ROOT / M / "model_config.json")
    assert sha256(a / "labels.csv") == sha256(ROOT / M / "labels.csv")
    assert sha256(a / cfg["tep_mo_hinh"]) == cfg["tep_sha256"]
    assert [p.name for p in a.glob("*.tflite")] == [cfg["tep_mo_hinh"]]
