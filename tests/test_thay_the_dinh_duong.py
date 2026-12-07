"""Thay ô dinh dưỡng nghi lỗi nguồn (src/thay_the_dinh_duong.py): số Viện không mất, có log, chạy lại an toàn."""
import csv
import sqlite3
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))
from thay_the_dinh_duong import LOG_FIELDS, ap_dung, so_hien_thi  # noqa: E402

CU = """CREATE TABLE chat_dinh_duong (class_id TEXT NOT NULL, chat TEXT NOT NULL, don_vi TEXT NOT NULL, gia_tri REAL NOT NULL,
gia_tri_goc TEXT NOT NULL, ma_so_vdd TEXT NOT NULL, nguon_url TEXT NOT NULL, ngay_truy_cap TEXT NOT NULL, ghi_chu TEXT,
PRIMARY KEY (class_id, chat));
CREATE TABLE thong_tin (khoa TEXT PRIMARY KEY, gia_tri TEXT);"""
URL = "https://viendinhduong.vn/vi/cong-cu-va-tien-ich/gia-tri-dinh-duong-thuc-pham"


def _db(tmp_path, mangan=16.0):
    db = tmp_path / "n.sqlite"
    c = sqlite3.connect(db)
    c.executescript(CU)
    c.executemany("INSERT INTO chat_dinh_duong VALUES (?, ?, ?, ?, ?, ?, ?, ?, NULL)", [
        ("7", "mangan", "mg", mangan, so_hien_thi(mangan), "4003", URL, "2026-11-12"),
        ("7", "sat", "mg", 0.5, "0,5", "4003", URL, "2026-11-12"),
    ])
    c.commit()
    c.close()
    return db


def _csv(tmp_path, **kw):
    r = {"class_id": "7", "chat": "mangan", "don_vi": "mg", "gia_tri_vdd": "16", "gia_tri_moi": "0.125",
         "nguon": "USDA FoodData Central, FDC 168448 (Pumpkin, raw)", "ghi_chu": "nghi lỗi nhập liệu",
         "gia_tri_afcd": "0.06", "quyet_dinh": "test"}
    r.update(kw)
    p = tmp_path / "thay.csv"
    with p.open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(r))
        w.writeheader()
        w.writerow(r)
    return p


def test_thay_giu_so_goc_va_ghi_log(tmp_path):
    db, log = _db(tmp_path), tmp_path / "log.csv"
    assert ap_dung(db, _csv(tmp_path), log, now="T1") == [("7", "mangan", "ap_dung")]
    c = sqlite3.connect(db)
    row = c.execute("SELECT gia_tri, gia_tri_goc, gia_tri_goc_vdd, nguon, ghi_chu FROM chat_dinh_duong "
                    "WHERE chat = 'mangan'").fetchone()
    assert row == (0.125, "0,125", 16.0, "USDA FoodData Central, FDC 168448 (Pumpkin, raw)", "nghi lỗi nhập liệu")
    # ô khác không đổi, nguon NULL = Viện Dinh dưỡng
    assert c.execute("SELECT gia_tri, nguon, gia_tri_goc_vdd FROM chat_dinh_duong WHERE chat = 'sat'").fetchone() == \
        (0.5, None, None)
    assert c.execute("SELECT gia_tri FROM thong_tin WHERE khoa = 'so_gia_tri_thay_the'").fetchone() == ("1",)
    with log.open(encoding="utf-8-sig") as f:
        lg = list(csv.DictReader(f))
    assert list(lg[0]) == LOG_FIELDS
    assert [(r["class_id"], r["chat"], float(r["gia_tri_truoc"]), float(r["gia_tri_sau"]), r["hanh_dong"]) for r in lg] == \
        [("7", "mangan", 16.0, 0.125, "ap_dung")]


def test_chay_lai_khong_doi_va_khong_ghi_log(tmp_path):
    db, log, p = _db(tmp_path), tmp_path / "log.csv", _csv(tmp_path)
    ap_dung(db, p, log)
    truoc = log.read_bytes()
    assert ap_dung(db, p, log) == [("7", "mangan", "da_co")]
    assert log.read_bytes() == truoc
    assert sqlite3.connect(db).execute("SELECT gia_tri, gia_tri_goc_vdd FROM chat_dinh_duong WHERE chat = 'mangan'"
                                       ).fetchone() == (0.125, 16.0)


def test_so_vien_khong_khop_thi_dung(tmp_path):
    db = _db(tmp_path, mangan=0.2)
    with pytest.raises(SystemExit, match="không thay"):
        ap_dung(db, _csv(tmp_path), None)
    assert sqlite3.connect(db).execute("SELECT gia_tri, nguon FROM chat_dinh_duong WHERE chat = 'mangan'").fetchone() == \
        (0.2, None)


@pytest.mark.parametrize("kw, msg", [({"don_vi": "mcg"}, "đơn vị"), ({"chat": "kali"}, "không có ô"),
                                     ({"ghi_chu": " "}, "thiếu nguon")])
def test_csv_sai_thi_dung(tmp_path, kw, msg):
    db = _db(tmp_path)
    with pytest.raises(SystemExit, match=msg):
        ap_dung(db, _csv(tmp_path, **kw), None)
    assert sqlite3.connect(db).execute("SELECT COUNT(*) FROM chat_dinh_duong WHERE gia_tri = 16").fetchone() == (1,)


def test_nguon_khac_da_thay_thi_dung(tmp_path):
    db = _db(tmp_path)
    ap_dung(db, _csv(tmp_path), None)
    with pytest.raises(SystemExit, match="nguồn khác"):
        ap_dung(db, _csv(tmp_path, nguon="AFCD"), None)


def test_so_hien_thi():
    assert so_hien_thi(0.125) == "0,125" and so_hien_thi(25.0) == "25" and so_hien_thi(16) == "16"


def _real(db):
    return {(a, b): (v, g, vdd, n) for a, b, v, g, vdd, n in sqlite3.connect(db).execute(
        "SELECT class_id, chat, gia_tri, gia_tri_goc, gia_tri_goc_vdd, nguon FROM chat_dinh_duong WHERE nguon IS NOT NULL")}


@pytest.mark.parametrize("db", ["data_meta/nutrition.sqlite", "app/assets/db/nutrition.sqlite"])
def test_csdl_that_dung_2_o_thay(db):
    got = _real(ROOT / db)
    assert got == {
        ("7", "mangan"): (0.125, "0,125", 16.0, "USDA FoodData Central, FDC 168448 (Pumpkin, raw)"),
        ("16", "magie"): (25.0, "25", 201.0, "USDA FoodData Central, SR Legacy (Sweet potato, raw, unprepared)"),
    }


def test_txt_va_raw_giu_nguyen_so_vien():
    with (ROOT / "data_meta/nutrition_raw.csv").open(encoding="utf-8-sig") as f:
        raw = {(r["class_id"], r["chat"]): r["gia_tri_goc"] for r in csv.DictReader(f)}
    assert raw[("7", "mangan")] == "16" and raw[("16", "magie")] == "201"
