"""CSDL dinh dưỡng 21 chất: đọc tệp dán từ trang Viện Dinh dưỡng + bản cũ; kiểm tra không thêm/bớt số."""
import csv
import sqlite3
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))
from build_nutrition_db import COLUMNS, main, parse_value, ten_goi_khac, the_dinh_duong  # noqa: E402
from parse_nutrition_txt import CHAT, MA, parse, so  # noqa: E402

U = "https://example.invalid/nguon"


def row(cid, chat, val, ma="5048", ten="Sầu riêng", dv="g", url=U, ngay="2026-10-26", note=""):
    return dict(zip(COLUMNS, [cid, ma, ten, chat, dv, val, url, ngay, note]))


def run(tmp_path, rows, raw_txt=None):
    src = tmp_path / "s.csv"
    with src.open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=COLUMNS)
        w.writeheader()
        w.writerows(rows)
    raw = tmp_path / "raw.csv"
    if raw_txt:
        from parse_nutrition_txt import main as parse_main
        d = tmp_path / "raw_txt"
        d.mkdir()
        for name, txt in raw_txt.items():
            (d / name).write_text(txt, encoding="utf-8")
        parse_main(["--raw_dir", str(d), "--out", str(raw)])
    db = tmp_path / "n.sqlite"
    res = main(["--source", str(src), "--raw", str(raw), "--out_csv", str(tmp_path / "n.csv"), "--out_db", str(db),
                "--report", str(tmp_path / "r.md"), "--thay_the", "", "--thong_tin", ""])
    return res, sqlite3.connect(db), (tmp_path / "r.md").read_text(encoding="utf-8")


TXT = """Tên: Súp lơ xanh, tươi
Mã số: Mã số: 4100
Năng lượng: 39 Kcal
Ngày truy cập: 2026-11-12

STT\tThành phần dinh dưỡng (Nutrients)\tHàm lượng (Value)\tĐơn vị (Unit)
1
Chất đạm
2,9\t
g
2
Chất béo (Fat)
0,0\t
g
3
ß-carotene
1.512\t
mcg
4
Vit C
mg
5
Tryptophan
39\t
mg
6
Kali
300\t
mg
"""


def test_parse_zero_missing_thousands_and_blank(tmp_path):
    p = tmp_path / "09_sup_lo_xanh.txt"
    p.write_text(TXT, encoding="utf-8")
    rows, thieu, loi = parse(p)
    v = {r["chat"]: (r["gia_tri_goc"], r["gia_tri"]) for r in rows}
    assert not loi
    assert rows[0]["ma_so_vdd"] == "4100" and rows[0]["ngay_truy_cap"] == "2026-11-12"
    assert v["nang_luong"] == ("39", 39.0)
    assert v["chat_beo"] == ("0,0", 0.0)          # trang ghi 0,0 -> có số 0, giữ nguyên văn
    assert v["beta_caroten"] == ("1.512", 1512.0)  # dấu chấm = hàng nghìn
    assert "vit_c" not in v and "vit_c" in thieu   # ô trống trên trang -> không có dòng
    assert "chat_xo" not in v and "chat_xo" in thieu  # không có trên trang -> không có dòng
    assert set(v) == {"nang_luong", "chat_dam", "chat_beo", "beta_caroten", "kali"}  # Tryptophan không lấy


def test_parse_no_header_line_and_wrong_unit(tmp_path):
    p = tmp_path / "12_ot.txt"
    p.write_text("Tên: Ớt tươi\nMã số: 13039\nNăng lượng: 18 Kcal\nNgày truy cập: 2026-11-14\n\n"
                 "1\nChất đạm\n1,4\t\ng\n2\nVit C\n250\t\ng\n", encoding="utf-8")
    rows, thieu, loi = parse(p)
    assert [r["chat"] for r in rows] == ["nang_luong", "chat_dam"]
    assert any("vit_c" in x and "đơn vị" in x for x in loi)  # sai đơn vị -> báo, không tự đổi


def test_parse_empty_table_reported(tmp_path):
    p = tmp_path / "20_xoai.txt"
    p.write_text("Tên: Xoài chín, tươi\nMã số: 5055\nNăng lượng: 69 Kcal\nNgày truy cập: 2026-11-14\n\n", encoding="utf-8")
    rows, thieu, loi = parse(p)
    assert [r["chat"] for r in rows] == ["nang_luong"] and len(thieu) == 20 and loi


def test_db_zero_vs_missing_and_chat_table(tmp_path):
    res, c, rep = run(tmp_path, [], raw_txt={"09_sup_lo_xanh.txt": TXT})
    t = the_dinh_duong(c, "9")
    v = {x[0]: (x[1], x[2]) for x in t["chat"]}
    assert v["chat_beo"] == (0.0, "0,0")
    assert "vit_c" not in v and "chat_xo" not in v
    assert [r[0] for r in c.execute("SELECT ma FROM chat ORDER BY thu_tu")] == MA and len(MA) == 21
    assert c.execute("SELECT ghi_chu FROM chat WHERE ma='beta_caroten'").fetchone()[0] == "tiền chất vitamin A"
    assert {r[0] for r in c.execute("SELECT DISTINCT nhom FROM chat")} == {"chinh", "vitamin", "khoang", "khac"}
    assert "1512" in rep  # báo số có dấu chấm để người dùng kiểm


def test_raw_overrides_old_and_old_used_otherwise(tmp_path):
    res, c, rep = run(tmp_path, [row("9", "Chất đạm", "2.9", ma="4100", ten="Súp lơ xanh, tươi"),
                                 row("28", "Sắt", "0.9", dv="mg"), row("28", "Chất béo", "")],
                      raw_txt={"09_sup_lo_xanh.txt": TXT})
    assert c.execute("SELECT gia_tri_goc FROM chat_dinh_duong WHERE class_id='28' AND chat='sat'").fetchone()[0] == "0,9"
    assert c.execute("SELECT count(*) FROM chat_dinh_duong WHERE class_id='28' AND chat='chat_beo'").fetchone()[0] == 0
    assert res["lech"] == []  # 2.9 cũ khớp 2,9 trên trang
    res2, _, rep2 = run(tmp_path / "x", [row("9", "Chất đạm", "3.0", ma="4100")], raw_txt={"09_sup_lo_xanh.txt": TXT}) \
        if (tmp_path / "x").mkdir() is None else (None, None, None)
    assert res2["lech"] == [("9", "chat_dam", "3,0", "2,9")]


def test_so_dot_is_thousands_comma_is_decimal():
    """Số trên trang Viện Dinh dưỡng: dấu chấm phân cách hàng nghìn, dấu phẩy thập phân (người dùng xác nhận 06/12/2026)."""
    assert so("6.597") == 6597
    assert so("2,5") == 2.5
    assert so("1.512,5") == 1512.5 and so("0,0") == 0 and so("88,1") == 88.1


def test_parse_value():
    assert parse_value("1,5") == (1.5, None) and parse_value("0") == (0.0, None) and parse_value("") == (None, None)
    assert parse_value("abc")[1] and parse_value("-1")[1]


def test_ten_goi_khac():
    assert ten_goi_khac("tên gọi khác: bông cải xanh, broccoli; gốc: Broccoli (S4 S6)") == "bông cải xanh, broccoli"
    assert ten_goi_khac("gốc: Tomato (S4)") is None and ten_goi_khac(None) is None and ten_goi_khac("tên gọi khác: ;") is None


def test_alias_and_exclusions_from_real_classes(tmp_path):
    _, c, _ = run(tmp_path, [row("28", "Sắt", "1", dv="mg")])
    got = dict(c.execute("SELECT class_id, ten_viet || ' | ' || coalesce(ten_goi_khac, '') FROM lop WHERE class_id IN ('9', '10')"))
    assert got == {"9": "súp lơ xanh | bông cải xanh, broccoli", "10": "súp lơ trắng | bông cải trắng, cauliflower"}
    assert sorted(r[0] for r in c.execute("SELECT class_id FROM khuyen_nghi_loai_tru")) == ["16", "3"]
    assert c.execute("SELECT count(*) FROM lop").fetchone()[0] == 30


@pytest.mark.parametrize("bad", [row("28", "Sắt", "nhiều", dv="mg"), row("99", "Sắt", "1", dv="mg"),
                                 row("28", "Sắt", "1", dv="lít"), row("28", "Sắt", "1", dv="mg", url=""),
                                 row("28", "Sắt", "1", dv="mg", ngay="26/10/2026"), row("28", "Sắt", "1", dv="mg", ma="")])
def test_bad_rows_listed_not_filled(tmp_path, bad):
    res, c, rep = run(tmp_path, [bad])
    assert len(res["bad"]) == 1 and res["ok"] == 0
    assert c.execute("SELECT count(*) FROM chat_dinh_duong").fetchone()[0] == 0 and "Dòng sai" in rep


def test_real_files_values_only_from_sources(tmp_path):
    """CSDL thật: mọi số đến từ nutrition_raw.csv hoặc nutrition_source.csv, không thêm số nào."""
    res = main(["--out_csv", str(tmp_path / "n.csv"), "--out_db", str(tmp_path / "n.sqlite"), "--report", str(tmp_path / "r.md"),
                "--thay_the_log", ""])
    c = sqlite3.connect(tmp_path / "n.sqlite")
    with (ROOT / "data_meta/nutrition_raw.csv").open(encoding="utf-8-sig") as f:
        raw = {(r["class_id"], r["chat"]): r["gia_tri_goc"] for r in csv.DictReader(f)}
    with (ROOT / "data_meta/nutrition_source.csv").open(encoding="utf-8-sig") as f:
        from build_nutrition_db import TEN_CU
        old = {(r["class_id"], TEN_CU[r["chat_dinh_duong"]]): r["gia_tri_tren_100g_an_duoc"].replace(".", ",")
               for r in csv.DictReader(f) if r["gia_tri_tren_100g_an_duoc"]}
    raw_cls = {k[0] for k in raw}
    # Ô đã thay (nguon khác NULL): so số Viện giữ ở gia_tri_goc_vdd; danh sách ô thay đúng bằng nutrition_thay_the.csv.
    db, thay = {}, set()
    for a, b, v, nguon, vdd in c.execute("SELECT class_id, chat, gia_tri_goc, nguon, gia_tri_goc_vdd FROM chat_dinh_duong"):
        if nguon is not None:
            thay.add((a, b))
            v = f"{vdd:g}".replace(".", ",")
        db[(a, b)] = v
    with (ROOT / "data_meta/nutrition_thay_the.csv").open(encoding="utf-8-sig") as f:
        assert thay == {(r["class_id"], r["chat"]) for r in csv.DictReader(f)}
    expect = {**{k: v for k, v in old.items() if k[0] not in raw_cls}, **raw}
    assert db == expect and not res["bad"]
    assert [x[0] for x in CHAT] == MA
