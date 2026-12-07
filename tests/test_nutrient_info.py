"""Vai trò / biểu hiện thiếu (data_meta/nutrient_info.csv, người dùng duyệt 2026-12-08) và bảng chat_thong_tin."""
import csv
import sqlite3
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))
from build_nutrition_db import kiem_thong_tin, main  # noqa: E402
from parse_nutrition_txt import MA  # noqa: E402


def _csv():
    with (ROOT / "data_meta/nutrient_info.csv").open(encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


def test_csv_that_hop_le_va_dung_cac_diem_duyet():
    tt = {r["ma"]: r for r in _csv()}
    assert sorted(tt) == sorted(MA) and not kiem_thong_tin(list(tt.values()))
    assert {m for m, r in tt.items() if r["hien_thieu"] == "0"} == {"chat_bot_duong", "chat_xo"}
    assert (tt["beta_caroten"]["bieu_hien_thieu"], tt["beta_caroten"]["lien_ket_thieu"]) == ("Xem mục Vitamin A", "vit_a_rae")
    assert "chưa được xác định rõ ở người" in tt["mangan"]["bieu_hien_thieu"]
    assert "co giật" in tt["magie"]["bieu_hien_thieu"] and "hypomagnesemia" in tt["magie"]["nguon_url"]
    assert "hypokalemia" in tt["kali"]["nguon_url"]
    for m in ("nang_luong", "chat_dam"):
        assert tt[m]["bieu_hien_thieu"].endswith("Khi kéo dài và nặng có thể ảnh hưởng tim, gan, thận.")
        assert "Khi nặng:" not in tt[m]["bieu_hien_thieu"]
    assert not any("Nguồn không nêu" in r["bieu_hien_thieu"] for r in tt.values())


@pytest.mark.parametrize("sua, msg", [
    ({"hien_thieu": "2"}, "0/1"),
    ({"hien_thieu": "1", "bieu_hien_thieu": " "}, "trống"),
    ({"lien_ket_thieu": "xyz"}, "mã chất khác"),
    ({"lien_ket_thieu": "kali"}, "mã chất khác"),
    ({"bieu_hien_thieu": "Nguồn không nêu biểu hiện."}, "Nguồn không nêu"),
])
def test_kiem_thong_tin_bat_loi(sua, msg):
    r = {"ma": "kali", "vai_tro": "x", "hien_thieu": "1", "bieu_hien_thieu": "y", "lien_ket_thieu": "", **sua}
    assert any(msg in e for e in kiem_thong_tin([r]))


def test_nap_vao_csdl(tmp_path):
    main(["--out_csv", str(tmp_path / "n.csv"), "--out_db", str(tmp_path / "n.sqlite"), "--report", str(tmp_path / "r.md"),
          "--thay_the_log", ""])
    c = sqlite3.connect(tmp_path / "n.sqlite")
    rows = {r[0]: r[1:] for r in c.execute("SELECT ma, hien_thieu, lien_ket_thieu, bieu_hien_thieu FROM chat_thong_tin")}
    assert len(rows) == 21
    assert rows["chat_xo"][0] == 0 and rows["beta_caroten"][1] == "vit_a_rae" and rows["vit_c"][:2] == (1, None)


@pytest.mark.parametrize("db", ["data_meta/nutrition.sqlite", "app/assets/db/nutrition.sqlite"])
def test_csdl_that_co_thong_tin(db):
    c = sqlite3.connect(ROOT / db)
    assert c.execute("SELECT COUNT(*), SUM(hien_thieu) FROM chat_thong_tin").fetchone() == (21, 19)
