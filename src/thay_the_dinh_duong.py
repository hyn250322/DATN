"""Thay một số ô dinh dưỡng nghi lỗi nguồn bằng số liệu khác, KHÔNG xóa số gốc của Viện Dinh dưỡng.

Danh sách thay thế: data_meta/nutrition_thay_the.csv (người dùng quyết định từng dòng; số mới do người dùng cung cấp).
Tệp nutrition_raw/*.txt và nutrition_raw.csv giữ nguyên số trang nguồn; chỉ CSDL sqlite bị sửa.

Trên bảng chat_dinh_duong (thêm cột nếu CSDL cũ chưa có):
  - nguon TEXT: NULL = Viện Dinh dưỡng; khác NULL = nguồn thay thế.
  - gia_tri_goc_vdd REAL: số gốc của Viện trước khi thay. Cột gia_tri_goc (TEXT) đã có sẵn và là chuỗi app hiển thị
    nguyên văn theo nguồn, nên số gốc của Viện nằm ở cột riêng này.
  - ghi_chu TEXT (đã có sẵn): lý do thay.
  - gia_tri, gia_tri_goc: số mới (gia_tri_goc viết dấu phẩy thập phân như các ô khác).
Mỗi lần áp dụng ghi một dòng vào data_meta/nutrition_thay_the_log.csv.
Chạy lại an toàn: ô đã thay đúng nguồn thì bỏ qua; số hiện tại khác gia_tri_vdd trong CSV thì dừng, không sửa gì.

build_nutrition_db.py gọi ap_dung() sau khi dựng CSDL, nên dựng lại vẫn giữ các thay thế.
Chạy riêng: python -I src/thay_the_dinh_duong.py [--db data_meta/nutrition.sqlite]
"""
import argparse
import csv
import datetime as dt
import sqlite3
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
THAY_THE = ROOT / "data_meta/nutrition_thay_the.csv"
LOG = ROOT / "data_meta/nutrition_thay_the_log.csv"
DB = ROOT / "data_meta/nutrition.sqlite"
COT_MOI = (("nguon", "TEXT"), ("gia_tri_goc_vdd", "REAL"), ("ghi_chu", "TEXT"))
LOG_FIELDS = ["thoi_gian", "db", "class_id", "chat", "don_vi", "gia_tri_truoc", "gia_tri_sau", "nguon", "hanh_dong"]


def doc_thay_the(path=THAY_THE):
    with Path(path).open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def so_hien_thi(v):
    """0.125 -> '0,125'; 25.0 -> '25' (cùng kiểu dấu phẩy thập phân với gia_tri_goc của Viện)."""
    return f"{v:g}".replace(".", ",")


def ap_dung(db=DB, thay_the=THAY_THE, log=LOG, now=None):
    """Áp các dòng thay thế vào db. Trả về danh sách (class_id, chat, hanh_dong). Lỗi thì rollback và SystemExit."""
    rows = doc_thay_the(thay_the)
    now = now or dt.datetime.now().isoformat(timespec="seconds")
    conn = sqlite3.connect(db)
    out, log_rows = [], []
    try:
        cols = {r[1] for r in conn.execute("PRAGMA table_info(chat_dinh_duong)")}
        for c, t in COT_MOI:
            if c not in cols:
                conn.execute(f"ALTER TABLE chat_dinh_duong ADD COLUMN {c} {t}")
        for r in rows:
            moi, vdd = float(r["gia_tri_moi"]), float(r["gia_tri_vdd"])
            if not r["nguon"].strip() or not r["ghi_chu"].strip():
                raise SystemExit(f"{thay_the}: {r['class_id']}/{r['chat']} thiếu nguon hoặc ghi_chu")
            cur = conn.execute("SELECT gia_tri, don_vi, nguon, gia_tri_goc_vdd FROM chat_dinh_duong "
                               "WHERE class_id = ? AND chat = ?", (r["class_id"], r["chat"])).fetchone()
            if cur is None:
                raise SystemExit(f"không có ô {r['class_id']}/{r['chat']} trong {db}")
            gia_tri, don_vi, nguon, goc = cur
            if don_vi != r["don_vi"]:
                raise SystemExit(f"{r['class_id']}/{r['chat']}: đơn vị CSDL {don_vi!r}, CSV {r['don_vi']!r}")
            if nguon is not None:
                if nguon == r["nguon"] and abs(gia_tri - moi) < 1e-12 and goc is not None and abs(goc - vdd) < 1e-12:
                    out.append((r["class_id"], r["chat"], "da_co"))
                    continue
                raise SystemExit(f"{r['class_id']}/{r['chat']} đã bị thay bởi nguồn khác: {nguon!r} = {gia_tri}")
            if abs(gia_tri - vdd) > 1e-9:
                raise SystemExit(f"{r['class_id']}/{r['chat']}: số của Viện trong CSDL là {gia_tri}, CSV ghi {vdd}; "
                                 "không thay")
            conn.execute("UPDATE chat_dinh_duong SET gia_tri = ?, gia_tri_goc = ?, gia_tri_goc_vdd = ?, nguon = ?, "
                         "ghi_chu = ? WHERE class_id = ? AND chat = ?",
                         (moi, so_hien_thi(moi), gia_tri, r["nguon"], r["ghi_chu"], r["class_id"], r["chat"]))
            out.append((r["class_id"], r["chat"], "ap_dung"))
            log_rows.append({"thoi_gian": now, "db": Path(db).name.removesuffix(".tmp"), "class_id": r["class_id"], "chat": r["chat"],
                             "don_vi": don_vi, "gia_tri_truoc": gia_tri, "gia_tri_sau": moi, "nguon": r["nguon"],
                             "hanh_dong": "ap_dung"})
        n = conn.execute("SELECT COUNT(*) FROM chat_dinh_duong WHERE nguon IS NOT NULL").fetchone()[0]
        if conn.execute("SELECT 1 FROM sqlite_master WHERE name = 'thong_tin'").fetchone():
            conn.execute("INSERT OR REPLACE INTO thong_tin VALUES ('so_gia_tri_thay_the', ?)", (str(n),))
        conn.commit()
    except BaseException:
        conn.rollback()
        raise
    finally:
        conn.close()
    if log_rows and log:
        moi_tep = not Path(log).exists()
        with Path(log).open("a", encoding="utf-8-sig" if moi_tep else "utf-8", newline="") as f:
            w = csv.DictWriter(f, fieldnames=LOG_FIELDS)
            if moi_tep:
                w.writeheader()
            w.writerows(log_rows)
    return out


def main(argv=None):
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--db", default=str(DB))
    ap.add_argument("--thay_the", default=str(THAY_THE))
    ap.add_argument("--log", default=str(LOG))
    a = ap.parse_args(argv)
    for cid, chat, h in ap_dung(a.db, a.thay_the, a.log):
        print(cid, chat, h)


if __name__ == "__main__":
    main()
