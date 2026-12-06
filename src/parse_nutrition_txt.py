"""Đọc bảng dinh dưỡng dán từ trang "Giá trị dinh dưỡng thực phẩm" của Viện Dinh dưỡng -> data_meta/nutrition_raw.csv.

Đầu vào: data_meta/nutrition_raw/<class_id>_<ten>.txt (người dùng dán từ trang, không cào):
  Tên: <tên trên trang>
  Mã số: <mã>            (chấp nhận "Mã số: Mã số: 4005")
  Năng lượng: <số> Kcal
  Ngày truy cập: YYYY-MM-DD
  [STT  Thành phần ...]  (dòng tiêu đề có thể có hoặc không)
  rồi các khối: <STT> / <tên chất> / <giá trị> / <đơn vị>   (dòng giá trị có thể vắng nếu trang để trống)

Quy tắc số (quy tắc 1, không bịa): giữ nguyên văn như trên trang (gia_tri_goc), dấu phẩy là thập phân, dấu chấm là phân
cách hàng nghìn ("2.750" = 2750). Trang ghi 0 hoặc 0,0 -> có số 0. Trang KHÔNG có chất đó (hoặc để trống ô) -> không có
dòng (trống, app hiện "–"). Chỉ lấy 21 chất trong CHAT (đã chốt với người dùng); tên khớp theo bảng đối chiếu TEN, đơn vị
phải đúng đơn vị đã chốt, sai thì báo lỗi, không tự đổi.

Chạy: python -I src/parse_nutrition_txt.py   -> in báo cáo tệp nào thiếu chất nào, ghi data_meta/nutrition_raw.csv
"""
import argparse
import csv
import re
import sys
import unicodedata
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RAW_DIR = ROOT / "data_meta/nutrition_raw"
OUT = ROOT / "data_meta/nutrition_raw.csv"
URL = "https://viendinhduong.vn/vi/cong-cu-va-tien-ich/gia-tri-dinh-duong-thuc-pham"

# 21 chất (người dùng chốt): mã, tên hiển thị, đơn vị, nhóm, ghi chú. Thứ tự = thứ tự hiển thị.
CHAT = [
    ("nang_luong", "Năng lượng", "kcal", "chinh", ""),
    ("chat_dam", "Chất đạm", "g", "chinh", ""),
    ("chat_beo", "Chất béo", "g", "chinh", ""),
    ("chat_bot_duong", "Chất bột đường", "g", "chinh", ""),
    ("chat_xo", "Chất xơ", "g", "chinh", ""),
    ("vit_a_rae", "Vitamin A (RAE)", "mcg", "vitamin", ""),
    ("beta_caroten", "Beta-caroten", "mcg", "vitamin", "tiền chất vitamin A"),
    ("vit_b6", "Vitamin B6", "mg", "vitamin", ""),
    ("folat", "Folat", "mcg", "vitamin", ""),
    ("vit_c", "Vitamin C", "mg", "vitamin", ""),
    ("vit_e", "Vitamin E", "mg", "vitamin", ""),
    ("vit_k", "Vitamin K", "mcg", "vitamin", ""),
    ("kali", "Kali", "mg", "khoang", ""),
    ("magie", "Magie", "mg", "khoang", ""),
    ("sat", "Sắt", "mg", "khoang", ""),
    ("canxi", "Canxi", "mg", "khoang", ""),
    ("kem", "Kẽm", "mg", "khoang", ""),
    ("mangan", "Mangan", "mg", "khoang", ""),
    ("dong", "Đồng", "mg", "khoang", ""),
    ("natri", "Natri", "mg", "khac", ""),
    ("nuoc", "Nước", "g", "khac", ""),
]
MA = [c[0] for c in CHAT]
DON_VI = {c[0]: c[2] for c in CHAT}

# Tên trên trang -> mã. Lập từ danh sách tên thực tế trong các tệp đã có (xem docs/nutrition_report.md). "Folate, food"
# KHÔNG dùng (người dùng chọn "Folate tổng số").
TEN = {
    "chất đạm": "chat_dam", "chất đạm (protein)": "chat_dam",
    "chất béo": "chat_beo", "chất béo (fat)": "chat_beo",
    "chất bột đường": "chat_bot_duong",
    "chất xơ": "chat_xo",
    "vit a-rae": "vit_a_rae",
    "ß-carotene": "beta_caroten", "β-carotene": "beta_caroten",
    "vit b6": "vit_b6", "vitamin b6": "vit_b6",
    "folate tổng số": "folat",
    "vit c": "vit_c",
    "vit e": "vit_e",
    "vit k (phylloquinone)": "vit_k",
    "kali": "kali", "magie": "magie", "sắt": "sat", "canxi": "canxi", "kẽm": "kem", "mangan": "mangan",
    "đồng": "dong", "natri": "natri", "nước": "nuoc",
}
DON_VI_HOP_LE = {"g", "mg", "mcg", "µg", "kcal", "kj"}
SO = re.compile(r"^\d{1,3}(\.\d{3})*(,\d+)?$|^\d+(,\d+)?$")
COLS = ["class_id", "ma_so_vdd", "ten_tren_trang", "chat", "don_vi", "gia_tri_goc", "gia_tri", "nguon_url",
        "ngay_truy_cap", "tep", "ghi_chu"]


def norm(s):
    return unicodedata.normalize("NFC", s).strip().lower()


def so(goc):
    """'2.750' -> 2750.0; '0,0' -> 0.0; '88,1' -> 88.1."""
    return float(goc.replace(".", "").replace(",", "."))


def doc_tep(path):
    """-> (thông tin đầu tệp, danh sách (stt, tên, giá trị|None, đơn vị), lỗi)."""
    L = [unicodedata.normalize("NFC", l.rstrip("\r\n")) for l in path.read_text(encoding="utf-8-sig").splitlines()]
    info, loi = {}, []
    for l in L[:8]:
        m = re.match(r"^\s*(Tên|Mã số|Năng lượng|Ngày truy cập)\s*:\s*(.*)$", l)
        if m:
            info[m[1]] = m[2].strip()
    if "Mã số" in info:
        info["Mã số"] = re.sub(r"^(Mã số\s*:\s*)+", "", info["Mã số"]).strip()
    rows, i, stt = [], 0, 1
    while i < len(L):
        if L[i].strip() == str(stt) and i + 1 < len(L):
            ten = L[i + 1].strip()
            nxt = L[i + 2].strip() if i + 2 < len(L) else ""
            if nxt.lower() in DON_VI_HOP_LE:  # ô giá trị để trống: không có dòng giá trị
                rows.append((stt, ten, None, nxt))
                i += 3
            else:
                unit = L[i + 3].strip() if i + 3 < len(L) else ""
                rows.append((stt, ten, nxt, unit))
                i += 4
            stt += 1
        else:
            i += 1
    if not rows:
        loi.append("không đọc được bảng nào (chưa dán bảng?)")
    return info, rows, loi


def parse(path):
    """-> (dòng CSV, danh sách mã thiếu, lỗi)."""
    cid = str(int(path.name.split("_", 1)[0]))
    info, rows, loi = doc_tep(path)
    for k in ("Tên", "Mã số", "Năng lượng", "Ngày truy cập"):
        if not info.get(k):
            loi.append(f"thiếu dòng '{k}:'")
    if info.get("Ngày truy cập") and not re.fullmatch(r"\d{4}-\d{2}-\d{2}", info["Ngày truy cập"]):
        loi.append(f"ngày truy cập không đúng YYYY-MM-DD: {info['Ngày truy cập']!r}")
    out, seen = [], {}

    def them(ma, goc, unit, ghi_chu=""):
        if ma in seen:
            loi.append(f"{ma} lặp (dòng STT {seen[ma]} và tiếp)")
            return
        if unit.lower() != DON_VI[ma].lower():
            loi.append(f"{ma}: đơn vị trên trang '{unit}', cần '{DON_VI[ma]}' -> bỏ, không tự đổi")
            return
        if not SO.match(goc):
            loi.append(f"{ma}: giá trị không phải số {goc!r}")
            return
        seen[ma] = goc
        out.append({"class_id": cid, "ma_so_vdd": info.get("Mã số", ""), "ten_tren_trang": info.get("Tên", ""),
                    "chat": ma, "don_vi": DON_VI[ma], "gia_tri_goc": goc, "gia_tri": so(goc), "nguon_url": URL,
                    "ngay_truy_cap": info.get("Ngày truy cập", ""), "tep": path.name, "ghi_chu": ghi_chu})

    m = re.match(r"^([\d.,]+)\s*kcal$", info.get("Năng lượng", ""), re.I)
    if m:
        them("nang_luong", m[1], "kcal")
    elif info.get("Năng lượng"):
        loi.append(f"năng lượng không đọc được: {info['Năng lượng']!r}")
    for _, ten, val, unit in rows:
        ma = TEN.get(norm(ten))
        if ma is None:
            continue
        if val is None:  # trang có dòng nhưng ô trống -> coi như không có số
            continue
        them(ma, val.replace("\t", "").strip(), unit)
    thieu = [c for c in MA if c not in seen]
    return out, thieu, loi


def main(argv=None):
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--raw_dir", default=str(RAW_DIR))
    ap.add_argument("--out", default=str(OUT))
    a = ap.parse_args(argv)
    all_rows, bao_cao = [], []
    for p in sorted(Path(a.raw_dir).glob("*.txt")):
        if not re.match(r"^\d+_", p.name):
            continue
        rows, thieu, loi = parse(p)
        all_rows += rows
        nghin = [f"{r['chat']}={r['gia_tri_goc']}" for r in rows if "." in r["gia_tri_goc"]]
        bao_cao.append((p.name, len(rows), thieu, loi, nghin))
    with Path(a.out).open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=COLS)
        w.writeheader()
        w.writerows(all_rows)
    for name, n, thieu, loi, nghin in bao_cao:
        print(f"{name}: {n}/21 chất" + (f"; THIẾU: {', '.join(thieu)}" if thieu else "")
              + (f"; LỖI: {' | '.join(loi)}" if loi else "")
              + (f"; số có dấu chấm (hiểu là hàng nghìn): {', '.join(nghin)}" if nghin else ""))
    print(f"ghi {a.out}: {len(all_rows)} dòng từ {len(bao_cao)} tệp")
    return bao_cao


if __name__ == "__main__":
    main()
