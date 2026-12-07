"""CSDL dinh dưỡng 21 chất -> data_meta/nutrition.csv + data_meta/nutrition.sqlite + docs/nutrition_report.md.

Nguồn số liệu (quy tắc 1, chỉ từ người dùng cung cấp, không bịa, không cào):
  1. data_meta/nutrition_raw.csv (src/parse_nutrition_txt.py đọc các tệp người dùng dán từ trang Viện Dinh dưỡng). Lớp
     nào có tệp này thì DÙNG RIÊNG nguồn này cho lớp đó.
  2. data_meta/nutrition_source.csv (bản cũ, 9 chất, người dùng sao chép tay): chỉ dùng cho lớp CHƯA có tệp ở (1).
- Giữ gia_tri_goc nguyên văn kiểu trang (dấu phẩy thập phân, dấu chấm hàng nghìn); số cũ ở (2) viết dấu chấm thập phân
  được đổi sang dấu phẩy để hiển thị cùng kiểu. gia_tri là số thực để sắp xếp/so sánh.
- Trang ghi 0 / 0,0 -> có dòng, gia_tri 0, app hiện nguyên văn "0,0". Trang không có chất -> KHÔNG có dòng, app hiện "–".
- Ô nghi lỗi nguồn (data_meta/nutrition_thay_the.csv, người dùng quyết định) được thay sau khi dựng: cột nguon khác NULL,
  số Viện giữ ở gia_tri_goc_vdd (src/thay_the_dinh_duong.py). Tệp txt và nutrition.csv giữ nguyên số Viện.
- Bảng `chat` (ma, ten_hien_thi, don_vi, nhom, thu_tu, ghi_chu) là danh sách chất duy nhất app dùng (không viết cứng Dart).
- Bảng `khuyen_nghi_loai_tru`: loại không cộng vào mốc khuyến nghị (khoai tây 3, khoai lang 16: WHO không tính củ giàu tinh
  bột vào 400 g rau và trái cây; quyết định người dùng 2026-12). Vẫn hiện dinh dưỡng bình thường.
- Bảng `lop` đủ mọi lớp trong classes.csv; ten_goi_khac lấy từ "tên gọi khác: a, b" trong ghi_chu của classes.csv.

Chạy: python -I src/parse_nutrition_txt.py && python -I src/build_nutrition_db.py
"""
import argparse
import csv
import hashlib
import os
import re
import sqlite3
import sys
from collections import defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from parse_nutrition_txt import CHAT, DON_VI as DON_VI_CHAT, MA  # noqa: E402
from thay_the_dinh_duong import LOG as LOG_THAY_THE, THAY_THE, ap_dung as ap_dung_thay_the  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
SOURCE = ROOT / "data_meta/nutrition_source.csv"
RAW = ROOT / "data_meta/nutrition_raw.csv"
CLASSES = ROOT / "data_meta/classes.csv"
OUT_CSV = ROOT / "data_meta/nutrition.csv"
OUT_DB = ROOT / "data_meta/nutrition.sqlite"
REPORT = ROOT / "docs/nutrition_report.md"
COLUMNS = ["class_id", "ma_so_vdd", "ten_tren_trang", "chat_dinh_duong", "don_vi", "gia_tri_tren_100g_an_duoc",
           "nguon_url", "ngay_truy_cap", "ghi_chu"]
# Tên chất trong nutrition_source.csv cũ -> mã.
TEN_CU = {"Năng lượng": "nang_luong", "Chất đạm": "chat_dam", "Chất béo": "chat_beo", "Chất bột đường": "chat_bot_duong",
          "Chất xơ": "chat_xo", "Vit C": "vit_c", "Canxi": "canxi", "Sắt": "sat", "Kali": "kali"}
TEN_NGHI_NGO = ("trò chuyện", "bạn dán")  # chữ không phải tên thực phẩm trên trang của Viện
NGAY = re.compile(r"^\d{4}-\d{2}-\d{2}$")
SO_CU = re.compile(r"^\d+([.,]\d+)?$")
SO_TRANG = re.compile(r"^\d{1,3}(\.\d{3})*(,\d+)?$|^\d+(,\d+)?$")
TEN_GOI_KHAC = re.compile(r"tên gọi khác:\s*([^;]*)")
SCHEMA = """
CREATE TABLE lop (class_id TEXT PRIMARY KEY, ten_viet TEXT NOT NULL, nhom TEXT, ma_so_vdd TEXT, ten_tren_trang TEXT,
                  co_du_lieu INTEGER NOT NULL, ten_goi_khac TEXT);
CREATE TABLE chat (ma TEXT PRIMARY KEY, ten_hien_thi TEXT NOT NULL, don_vi TEXT NOT NULL, nhom TEXT NOT NULL,
                  thu_tu INTEGER NOT NULL, ghi_chu TEXT);
CREATE TABLE chat_dinh_duong (class_id TEXT NOT NULL REFERENCES lop(class_id), chat TEXT NOT NULL REFERENCES chat(ma),
                  don_vi TEXT NOT NULL, gia_tri REAL NOT NULL, gia_tri_goc TEXT NOT NULL, ma_so_vdd TEXT NOT NULL,
                  nguon_url TEXT NOT NULL, ngay_truy_cap TEXT NOT NULL, ghi_chu TEXT, nguon TEXT, gia_tri_goc_vdd REAL,
                  PRIMARY KEY (class_id, chat));
CREATE INDEX idx_chat ON chat_dinh_duong(chat, gia_tri);
CREATE TABLE khuyen_nghi_tham_chieu (ma TEXT PRIMARY KEY, mo_ta TEXT NOT NULL, gia_tri REAL NOT NULL, don_vi TEXT NOT NULL,
                  doi_tuong TEXT NOT NULL, to_chuc TEXT NOT NULL, nguon_url TEXT);
CREATE TABLE khuyen_nghi_loai_tru (ma TEXT NOT NULL REFERENCES khuyen_nghi_tham_chieu(ma), class_id TEXT NOT NULL,
                  ly_do TEXT NOT NULL, PRIMARY KEY (ma, class_id));
CREATE TABLE thong_tin (khoa TEXT PRIMARY KEY, gia_tri TEXT);
CREATE TABLE chat_thong_tin (ma TEXT PRIMARY KEY REFERENCES chat(ma), vai_tro TEXT NOT NULL, bieu_hien_thieu TEXT NOT NULL,
                  nguon_url TEXT NOT NULL, ngay_truy_cap TEXT NOT NULL, hien_thieu INTEGER NOT NULL DEFAULT 1,
                  lien_ket_thieu TEXT REFERENCES chat(ma));
"""
# Số và tổ chức theo CLAUDE.md / yêu cầu người dùng; URL do người dùng dán từ tài liệu [1] của đề cương; chưa có -> để trống.
# Nguồn mốc 400 g (người dùng cung cấp 06/12/2026): WHO, Carbohydrate intake for adults and children: WHO guideline, 2023.
# Nguồn phụ: https://www.who.int/news-room/fact-sheets/detail/healthy-diet
KHUYEN_NGHI = [("rau_trai_cay_ngay", "Ít nhất 400 g rau và trái cây mỗi ngày", 400.0, "g", "người trưởng thành", "WHO",
                "https://www.who.int/publications/i/item/9789240073593")]
LOAI_TRU = [
    ("rau_trai_cay_ngay", "3", "Khoai tây là củ giàu tinh bột, không tính vào mức 400 g rau và trái cây của WHO."),
    ("rau_trai_cay_ngay", "16", "Khoai lang là củ giàu tinh bột, không tính vào mức 400 g rau và trái cây của WHO."),
]


def read_rows(path):
    if not Path(path).exists():
        return [], []
    with Path(path).open(encoding="utf-8-sig", newline="") as f:
        rd = csv.DictReader(f)
        return list(rd.fieldnames or []), list(rd)


def parse_value(s):
    """Số kiểu cũ (dấu chấm hoặc phẩy thập phân) -> (số hoặc None, lỗi hoặc None). Ô trống là None, không lỗi."""
    s = (s or "").strip()
    if not s:
        return None, None
    if not SO_CU.match(s):
        return None, f"giá trị không phải số không âm: {s!r}"
    return float(s.replace(",", ".")), None


def ten_goi_khac(ghi_chu):
    """'tên gọi khác: a, b; gốc: ...' -> 'a, b'; không có -> None."""
    m = TEN_GOI_KHAC.search(ghi_chu or "")
    names = [x.strip() for x in m.group(1).split(",")] if m else []
    return ", ".join(x for x in names if x) or None


def check_old(rows, class_ids):
    """nutrition_source.csv cũ -> (dòng hợp lệ dạng chung, lỗi). Ô trống: không có dòng (như trang không có chất)."""
    ok, bad, seen = [], [], defaultdict(list)
    for n, r in enumerate(rows, 2):
        r = {k: (v or "").strip() for k, v in r.items() if k}
        seen[(r.get("class_id", ""), r.get("chat_dinh_duong", ""))].append(n)
        errs = []
        if r.get("class_id") not in class_ids:
            errs.append(f"class_id {r.get('class_id')!r} không có trong classes.csv")
        for k in ("ma_so_vdd", "ten_tren_trang", "chat_dinh_duong", "nguon_url"):
            if not r.get(k):
                errs.append(f"thiếu {k}")
        ma = TEN_CU.get(r.get("chat_dinh_duong", ""))
        if ma is None:
            errs.append(f"chất lạ: {r.get('chat_dinh_duong')!r}")
        elif r.get("don_vi") != DON_VI_CHAT[ma]:
            errs.append(f"đơn vị {r.get('don_vi')!r}, cần {DON_VI_CHAT[ma]!r}")
        if not NGAY.match(r.get("ngay_truy_cap", "")):
            errs.append(f"ngày truy cập không đúng YYYY-MM-DD: {r.get('ngay_truy_cap')!r}")
        v, e = parse_value(r.get("gia_tri_tren_100g_an_duoc"))
        if e:
            errs.append(e)
        if errs:
            bad.append((f"nutrition_source.csv dòng {n}", r.get("class_id", ""), "; ".join(errs)))
        elif v is not None:
            ok.append({"class_id": r["class_id"], "ma_so_vdd": r["ma_so_vdd"], "ten_tren_trang": r["ten_tren_trang"],
                       "chat": ma, "don_vi": r["don_vi"], "gia_tri": v,
                       "gia_tri_goc": r["gia_tri_tren_100g_an_duoc"].replace(".", ","), "nguon_url": r["nguon_url"],
                       "ngay_truy_cap": r["ngay_truy_cap"], "ghi_chu": r.get("ghi_chu", ""), "nguon": "nutrition_source.csv"})
    dup = {k for k, v in seen.items() if len(v) > 1}
    for cid, chat in dup:
        bad.append(("nutrition_source.csv", cid, f"chất '{chat}' lặp: không dùng dòng nào"))
    return [r for r in ok if (r["class_id"], next(k for k, m in TEN_CU.items() if m == r["chat"])) not in dup], bad


def check_raw(rows, class_ids):
    ok, bad, seen = [], [], set()
    for n, r in enumerate(rows, 2):
        errs = []
        if r.get("class_id") not in class_ids:
            errs.append(f"class_id {r.get('class_id')!r} không có trong classes.csv")
        if r.get("chat") not in DON_VI_CHAT:
            errs.append(f"chất lạ {r.get('chat')!r}")
        elif r.get("don_vi") != DON_VI_CHAT[r["chat"]]:
            errs.append(f"đơn vị {r.get('don_vi')!r}")
        if not SO_TRANG.match(r.get("gia_tri_goc", "")):
            errs.append(f"giá trị không phải số {r.get('gia_tri_goc')!r}")
        if not NGAY.match(r.get("ngay_truy_cap", "")) or not r.get("ma_so_vdd"):
            errs.append("thiếu mã số hoặc ngày truy cập")
        if (r.get("class_id"), r.get("chat")) in seen:
            errs.append("chất lặp")
        seen.add((r.get("class_id"), r.get("chat")))
        if errs:
            bad.append((f"nutrition_raw.csv dòng {n} ({r.get('tep', '')})", r.get("class_id", ""), "; ".join(errs)))
        else:
            ok.append({**r, "gia_tri": float(r["gia_tri_goc"].replace(".", "").replace(",", ".")),
                       "nguon": r.get("tep") or "nutrition_raw.csv"})
    return ok, bad


def kiem_thong_tin(tt):
    """nutrient_info.csv: hien_thieu 0/1; hien_thieu = 1 thì có bieu_hien_thieu; lien_ket_thieu (nếu có) là mã chất khác;
    không câu "Nguồn không nêu…" nào được hiện (người dùng duyệt 2026-12-08)."""
    loi = []
    for r in tt:
        h = (r.get("hien_thieu") or "1").strip()
        if h not in ("0", "1"):
            loi.append(f"{r['ma']}: hien_thieu {h!r} không phải 0/1")
        elif h == "1" and not r["bieu_hien_thieu"].strip():
            loi.append(f"{r['ma']}: hien_thieu = 1 nhưng bieu_hien_thieu trống")
        lk = (r.get("lien_ket_thieu") or "").strip()
        if lk and (lk not in MA or lk == r["ma"]):
            loi.append(f"{r['ma']}: lien_ket_thieu {lk!r} không phải mã chất khác")
        if h == "1" and any(x in r["bieu_hien_thieu"] for x in ("Nguồn không nêu", "Nguồn đã dùng không")):
            loi.append(f"{r['ma']}: còn câu 'Nguồn không nêu…' trong phần hiện")
    return loi


def the_dinh_duong(conn, class_id):
    """Dữ liệu thẻ dinh dưỡng của một lớp theo thứ tự bảng `chat`. Lớp chưa có số liệu -> co_du_lieu False, chat []."""
    row = conn.execute("SELECT ten_viet, ma_so_vdd, co_du_lieu FROM lop WHERE class_id = ?", (class_id,)).fetchone()
    if row is None:
        raise KeyError(class_id)
    chat = conn.execute("SELECT d.chat, d.gia_tri, d.gia_tri_goc, d.don_vi, d.ma_so_vdd, d.nguon_url, d.ngay_truy_cap, "
                        "d.ghi_chu FROM chat_dinh_duong d JOIN chat c ON c.ma = d.chat WHERE d.class_id = ? "
                        "ORDER BY c.thu_tu", (class_id,)).fetchall()
    return {"ten_viet": row[0], "ma_so_vdd": row[1], "co_du_lieu": bool(row[2]), "chat": chat}


def main(argv=None):
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser()
    ap.add_argument("--source", default=str(SOURCE))
    ap.add_argument("--raw", default=str(RAW))
    ap.add_argument("--classes", default=str(CLASSES))
    ap.add_argument("--out_csv", default=str(OUT_CSV))
    ap.add_argument("--out_db", default=str(OUT_DB))
    ap.add_argument("--report", default=str(REPORT))
    ap.add_argument("--thay_the", default=str(THAY_THE), help="'' = không áp dụng data_meta/nutrition_thay_the.csv")
    ap.add_argument("--thay_the_log", default=str(LOG_THAY_THE), help="'' = không ghi log thay thế")
    ap.add_argument("--thong_tin", default=str(ROOT / "data_meta/nutrient_info.csv"),
                    help="nutrient_info.csv (người dùng duyệt 2026-12-08); '' = để trống bảng chat_thong_tin")
    args = ap.parse_args(argv)
    fields, old_rows = read_rows(args.source)
    missing_cols = [c for c in COLUMNS if c not in fields]
    if old_rows and missing_cols:
        raise SystemExit(f"{args.source} thiếu cột: {missing_cols}")
    _, raw_rows = read_rows(args.raw)
    _, cls = read_rows(args.classes)
    cls = sorted(cls, key=lambda r: int(r["class_id"]))
    ids = {r["class_id"] for r in cls}
    old_ok, bad = check_old(old_rows, ids)
    raw_ok, bad_raw = check_raw(raw_rows, ids)
    bad += bad_raw
    raw_classes = {r["class_id"] for r in raw_ok} | {r.get("class_id") for r in raw_rows}
    by = defaultdict(list)
    for r in raw_ok:
        by[r["class_id"]].append(r)
    for r in old_ok:
        if r["class_id"] not in raw_classes:
            by[r["class_id"]].append(r)
    # đối chiếu: lớp có cả bản cũ và bản dán từ trang
    lech = []
    for r in old_ok:
        if r["class_id"] in raw_classes:
            moi = next((x for x in raw_ok if x["class_id"] == r["class_id"] and x["chat"] == r["chat"]), None)
            if moi is None:
                lech.append((r["class_id"], r["chat"], r["gia_tri_goc"], "không có trên trang"))
            elif abs(moi["gia_tri"] - r["gia_tri"]) > 1e-9:
                lech.append((r["class_id"], r["chat"], r["gia_tri_goc"], moi["gia_tri_goc"]))
    names = {r["class_id"]: r["ten_viet"] for r in cls}
    ten_chat = {c[0]: c[1] for c in CHAT}
    thu_tu = {c[0]: i for i, c in enumerate(CHAT)}
    all_ok = sorted((r for rr in by.values() for r in rr), key=lambda r: (int(r["class_id"]), thu_tu[r["chat"]]))

    with Path(args.out_csv).open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(["class_id", "ten_viet", "ma_so_vdd", "ten_tren_trang", "chat", "ten_chat", "don_vi", "gia_tri",
                    "gia_tri_goc", "nguon_url", "ngay_truy_cap", "nguon", "ghi_chu"])
        for r in all_ok:
            w.writerow([r["class_id"], names[r["class_id"]], r["ma_so_vdd"], r["ten_tren_trang"], r["chat"],
                        ten_chat[r["chat"]], r["don_vi"], r["gia_tri"], r["gia_tri_goc"], r["nguon_url"],
                        r["ngay_truy_cap"], r["nguon"], r.get("ghi_chu", "")])

    tmp = Path(str(args.out_db) + ".tmp")
    tmp.unlink(missing_ok=True)
    conn = sqlite3.connect(tmp)
    conn.executescript(SCHEMA)
    conn.executemany("INSERT INTO chat VALUES (?, ?, ?, ?, ?, ?)",
                     [(ma, ten, dv, nhom, i, gc or None) for i, (ma, ten, dv, nhom, gc) in enumerate(CHAT)])
    for c in cls:
        rr = by.get(c["class_id"], [])
        conn.execute("INSERT INTO lop VALUES (?, ?, ?, ?, ?, ?, ?)",
                     (c["class_id"], c["ten_viet"], c["nhom"], rr[0]["ma_so_vdd"] if rr else None,
                      rr[0]["ten_tren_trang"] if rr else None, int(bool(rr)), ten_goi_khac(c.get("ghi_chu"))))
    conn.executemany("INSERT INTO chat_dinh_duong VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, NULL, NULL)",
                     [(r["class_id"], r["chat"], r["don_vi"], r["gia_tri"], r["gia_tri_goc"], r["ma_so_vdd"],
                       r["nguon_url"], r["ngay_truy_cap"], r.get("ghi_chu") or None) for r in all_ok])
    conn.executemany("INSERT INTO khuyen_nghi_tham_chieu VALUES (?, ?, ?, ?, ?, ?, ?)", KHUYEN_NGHI)
    conn.executemany("INSERT INTO khuyen_nghi_loai_tru VALUES (?, ?, ?)", LOAI_TRU)
    if args.thong_tin:  # vai trò / biểu hiện thiếu: chỉ đưa vào app sau khi người dùng duyệt
        with open(args.thong_tin, encoding="utf-8-sig", newline="") as f:
            tt = list(csv.DictReader(f))
        lech = {r["ma"] for r in tt} ^ set(MA)
        if lech:
            raise SystemExit(f"{args.thong_tin}: mã chất không khớp bảng chat: {sorted(lech)}")
        loi = kiem_thong_tin(tt)
        if loi:
            raise SystemExit(f"{args.thong_tin}: " + "; ".join(loi))
        conn.executemany("INSERT INTO chat_thong_tin VALUES (?, ?, ?, ?, ?, ?, ?)",
                         [(r["ma"], r["vai_tro"], r["bieu_hien_thieu"], r["nguon_url"], r["ngay_truy_cap"],
                           int(r.get("hien_thieu") or 1), r.get("lien_ket_thieu") or None) for r in tt])
    sha = {p: hashlib.sha256(Path(p).read_bytes()).hexdigest() if Path(p).exists() else "" for p in (args.source, args.raw)}
    conn.executemany("INSERT INTO thong_tin VALUES (?, ?)",
                     [("nguon_csv_sha256", sha[args.source]), ("nguon_raw_sha256", sha[args.raw]),
                      ("don_vi_so_lieu", "mỗi 100 g ăn được"), ("luu_y", "Chỉ mang tính tham khảo, không phải tư vấn y khoa.")])
    conn.commit()
    conn.close()
    if args.thay_the:  # ô nghi lỗi nguồn: thay số, giữ số Viện ở gia_tri_goc_vdd (src/thay_the_dinh_duong.py)
        thay = ap_dung_thay_the(tmp, args.thay_the, args.thay_the_log or None)
        print("thay thế:", thay)
    os.replace(tmp, args.out_db)

    co = [c for c in cls if by.get(c["class_id"])]
    chua = [c for c in cls if c not in co]
    L = ["# Báo cáo CSDL dinh dưỡng (21 chất)", "",
         "Sinh bởi `src/build_nutrition_db.py`. Nguồn: `data_meta/nutrition_raw.csv` (dán từ trang Viện Dinh dưỡng, đọc bằng "
         "`src/parse_nutrition_txt.py`) cho lớp có tệp; `data_meta/nutrition_source.csv` (bản cũ, 9 chất) cho lớp chưa có tệp. "
         "Không có số nào ngoài hai tệp này.", "",
         f"- Lớp có số liệu: **{len(co)}/{len(cls)}** ({sum(1 for c in co if c['class_id'] in raw_classes)} từ tệp dán, "
         f"{sum(1 for c in co if c['class_id'] not in raw_classes)} từ bản cũ). Chưa có ({len(chua)}): app hiện \"chưa có dữ liệu\".",
         f"- Dòng sai (không vào CSDL): {len(bad)}.", "", "## Theo lớp", "",
         "| class_id | loại | nguồn | mã số | số chất | thiếu (app hiện \"–\") |", "|---|---|---|---|---|---|"]
    for c in co:
        rr = by[c["class_id"]]
        have = {x["chat"] for x in rr}
        src = "tệp dán" if c["class_id"] in raw_classes else "bản cũ (9 chất)"
        L.append(f"| {c['class_id']} | {c['ten_viet']} | {src} | {rr[0]['ma_so_vdd']} | {len(have)}/21 | "
                 f"{', '.join(ma for ma in MA if ma not in have) or '—'} |")
    L += ["", "## Lớp chưa có số liệu", "", ", ".join(f"{c['class_id']} {c['ten_viet']}" for c in chua) or "(không)"]
    L += ["", "## Đối chiếu bản cũ với tệp dán (lớp có cả hai)", ""]
    L += [f"- {cid} {names[cid]}: {ma} bản cũ {a!r}, trang {b!r}" for cid, ma, a, b in lech] or ["(không lệch)"]
    L += ["", "## Dòng sai", ""] + ([f"- {w}, class_id {cid}: {m}" for w, cid, m in bad] or ["(không)"])
    L += ["", "## Cần người dùng xem", ""]
    nghi = sorted({(r["class_id"], r["ten_tren_trang"]) for r in all_ok if any(s in r["ten_tren_trang"] for s in TEN_NGHI_NGO)})
    L += [f"- {cid} {names[cid]}: `ten_tren_trang` = \"{t}\" không phải tên thực phẩm trên trang (chờ PDF gốc); app không hiển thị."
          for cid, t in nghi]
    nghin = [(r["class_id"], r["chat"], r["gia_tri_goc"]) for r in all_ok if "." in r["gia_tri_goc"]]
    L += [f"- {cid} {names[cid]}: {ma} = \"{g}\" được hiểu là {g.replace('.', '')} (dấu chấm = hàng nghìn); kiểm lại trên trang."
          for cid, ma, g in nghin]
    L += [f"- Khuyến nghị WHO ≥ 400 g: nguồn {KHUYEN_NGHI[0][6]} (WHO guideline 2023); nguồn phụ "
          "https://www.who.int/news-room/fact-sheets/detail/healthy-diet.",
          "- Không cộng vào mốc 400 g: 3 khoai tây, 16 khoai lang (củ giàu tinh bột, theo quyết định người dùng)."]
    Path(args.report).parent.mkdir(parents=True, exist_ok=True)
    Path(args.report).write_text("\n".join(L) + "\n", encoding="utf-8")
    print("\n".join(L))
    print(f"ghi {args.out_csv}, {args.out_db}, {args.report}")
    return {"co": [c["class_id"] for c in co], "chua": [c["class_id"] for c in chua], "bad": bad, "ok": len(all_ok),
            "lech": lech}


if __name__ == "__main__":
    main()
