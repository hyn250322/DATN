"""Hợp đồng model (model_config.json, labels.csv) và logic so sánh của verify_export."""
import copy
import json
import sys
from pathlib import Path

import numpy as np
import pytest
import torch
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))
from data_common import build_transforms, load_classes, load_split_rows, load_val_near_dup  # noqa: E402
from make_model_config import file_sha256  # noqa: E402
from model_contract import CLASSES, CONFIG, LABELS, build_preprocess, load_config, read_csv, validate  # noqa: E402
from verify_export import ACCEPT_TOP1, compare, pick_rows, to_layout  # noqa: E402

BEST = ROOT / "runs/b1-aug-manh/best.pt"  # model chốt 2026-12-07


@pytest.fixture
def cfg():
    return load_config()


def errs(c):
    return validate(c, read_csv(CLASSES), read_csv(LABELS))


def test_contract_valid(cfg):
    assert errs(cfg) == []
    assert cfg["so_lop"] == 30 and "CHỐT" in cfg["trang_thai"] and cfg["diem_tu_choi"] == "msp"
    assert cfg["nguon_run"] == "b1-aug-manh"


def test_thirty_classes_match_files(cfg):
    classes, labels = read_csv(CLASSES), read_csv(LABELS)
    assert len(classes) == len(labels) == 30
    assert {r["class_id"]: r["ten_viet"] for r in classes} == {r["class_id"]: r["ten_viet"] for r in labels}
    assert list(labels[0]) == ["class_id", "ten_viet"]
    assert LABELS.read_bytes().startswith(b"\xef\xbb\xbf")  # utf-8-sig
    # thứ tự đầu ra trùng cách train gán nhãn (vị trí trong load_classes)
    assert cfg["thu_tu_lop"] == [c[0] for c in load_classes()]


def test_threshold_and_T_from_thresholds_json(cfg):
    th = json.loads((ROOT / "data_meta/thresholds.json").read_text(encoding="utf-8"))
    tam = cfg["nguong_lam_viec_tam"]
    assert cfg["nhiet_do_T"] == th["temperature"] and round(cfg["nhiet_do_T"], 4) == 0.5754
    m3 = cfg["che_do_3_muc"]
    assert m3["t_cao"] == th["che_do_3_muc"]["t_cao"] and m3["t_thap"] == th["che_do_3_muc"]["t_thap"]
    assert 0 < m3["t_thap"] < m3["t_cao"] < 1
    assert tam["ten"] == th["_mac_dinh_tam_thoi"] == "can_bang"
    assert tam["gia_tri"] == th["nguong"]["can_bang"]["gia_tri"]


@pytest.mark.parametrize("key, bad", [("thu_tu_lop", None), ("mean", [0.5, 0.5]), ("nhiet_do_T", -1.0), ("dau_ra", "probs"),
                                      ("layout_dau_vao", "CHW"), ("resize_canh_ngan", 100)])
def test_contract_rejects_bad(cfg, key, bad):
    c = copy.deepcopy(cfg)
    if bad is None:
        c[key] = c[key][:-1]
    else:
        c[key] = bad
    assert errs(c)


def test_contract_rejects_missing_key_and_wrong_labels(cfg):
    c = copy.deepcopy(cfg)
    del c["img_size"]
    assert errs(c)
    labels = read_csv(LABELS)
    labels[0] = {**labels[0], "ten_viet": "sai tên"}
    assert validate(cfg, read_csv(CLASSES), labels)


def test_preprocess_same_as_training(cfg):
    rng = np.random.default_rng(0)
    im = Image.fromarray(rng.integers(0, 255, (300, 500, 3), dtype=np.uint8))
    a = build_preprocess(cfg)(im)
    b = build_transforms(cfg["img_size"], cfg["mean"], cfg["std"], train=False)(im)
    assert torch.equal(a, b) and a.shape == (3, cfg["img_size"], cfg["img_size"])


@pytest.mark.skipif(not BEST.exists(), reason="không có best.pt (runs/ không commit)")
def test_config_matches_checkpoint(cfg):
    ck = torch.load(BEST, map_location="cpu", weights_only=False)
    dc = ck["config"]["data_config"]
    assert file_sha256(BEST) == cfg["checkpoint_sha256"]
    assert [c[0] for c in ck["classes"]] == cfg["thu_tu_lop"] and ck["config"]["model"] == cfg["kien_truc"]
    assert dc["mean"] == cfg["mean"] and dc["std"] == cfg["std"] and ck["config"]["img_size"] == cfg["img_size"]
    assert dc["interpolation"] == cfg["noi_suy"]


def test_compare_identical_and_shifted():
    rng = np.random.default_rng(0)
    a = rng.normal(0, 3, (1000, 30)).astype(np.float32)
    y = a.argmax(1)
    m = compare(a, a.copy(), y, 1.3, 0.9)
    assert m["trung_top1"] == 1.0 and m["lech_logit_max"] == 0 and m["trung_quyet_dinh_nguong"] == 1.0
    assert m["trung_top1"] >= ACCEPT_TOP1
    # sai thứ tự lớp (đảo 2 cột) phải bị phát hiện: lỗi nguy hiểm nhất khi xuất/ghép nhãn
    b = a.copy()
    b[:, [0, 1]] = b[:, [1, 0]]
    assert compare(a, b, y, 1.3, 0.9)["trung_top1"] < ACCEPT_TOP1
    # lệch 6 ảnh / 1000 = 99.4% -> không đạt
    b = a.copy()
    for i in range(6):
        b[i, (a[i].argmax() + 1) % 30] = a[i].max() + 1
    m = compare(a, b, y, 1.3, 0.9)
    assert m["so_anh_lech_top1"] == 6 and m["trung_top1"] < ACCEPT_TOP1


def test_to_layout():
    x = np.zeros((1, 3, 224, 224))
    assert to_layout(x, (1, 3, 224, 224)).shape == (1, 3, 224, 224)
    assert to_layout(x, (1, 224, 224, 3)).shape == (1, 224, 224, 3)
    with pytest.raises(ValueError):
        to_layout(x, (1, 224, 4, 224))


def test_verify_sample_is_val_clean_and_fixed():
    rows, n = pick_rows(1000, 42)
    near = load_val_near_dup()
    val = {r["image_id"] for r in load_split_rows()["val"]}
    assert len(rows) == 1000 and n == 5007
    assert all(r["image_id"] in val and r["image_id"] not in near for r in rows)
    assert [r["image_id"] for r in rows] == [r["image_id"] for r in pick_rows(1000, 42)[0]]
