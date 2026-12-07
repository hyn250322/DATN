"""Kiểm tra số liệu dinh dưỡng đã đọc từ data_meta/nutrition_raw/*.txt -> docs/nutrition_check.md (chỉ kiểm, không sửa số).

Đọc bằng chính parse_nutrition_txt.parse (không có bộ đọc thứ hai). Các mục:
  1. Đầu tệp: đủ Tên, Mã số, Năng lượng, Ngày truy cập; tên trên trang so với ten_viet của classes_v3.csv; mã số trùng.
  2. 21 chất: chất nào trống (NULL, app hiện "–") ở lớp nào.
  3. Hợp lý:
     - năng lượng ≈ 4×đạm + 4×bột đường + 9×béo (lệch > 20% -> đánh dấu; thiếu chất béo thì tính với béo = 0 và ghi chú);
     - nước + đạm + béo + bột đường + xơ + tro ≤ ~100 g (tro = dòng "Ash" trên trang, chỉ đọc để kiểm, không lưu). Số đo
       cho thấy "Chất bột đường" của trang đã gồm xơ (tổng không xơ ≈ 100 g ở mọi lớp) -> đánh dấu theo tổng KHÔNG xơ;
     - giá trị > 10 × trung vị của chất đó trên các lớp có số (> 0).
  4. Đối chiếu 10 lớp đợt 1 (data_meta/nutrition_source.csv, 9 chất, chép tay 2026-10-26) với tệp txt mới.
  5. Giá trị đã thay thế (data_meta/nutrition_thay_the.csv, áp vào CSDL bằng src/thay_the_dinh_duong.py): VN 2007 / USDA /
     AFCD. Mục 1–4 vẫn kiểm số Viện trong txt (txt không sửa).
Chạy: python -I src/check_nutrition.py
"""
import argparse
import csv
import statistics
import sys
import unicodedata
from collections import defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from parse_nutrition_txt import CHAT, MA, RAW_DIR, doc_tep, norm, parse, so  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
CLASSES_V3 = ROOT / "data_meta/classes_v3.csv"
BATCH1 = ROOT / "data_meta/nutrition_source.csv"
THAY_THE = ROOT / "data_meta/nutrition_thay_the.csv"
OUT = ROOT / "docs/nutrition_check.md"
TEN_CHAT = {c[0]: c[1] for c in CHAT}
TEN_CU = {"Năng lượng": "nang_luong", "Chất đạm": "chat_dam", "Chất béo": "chat_beo", "Chất bột đường": "chat_bot_duong",
          "Chất xơ": "chat_xo", "Vit C": "vit_c", "Canxi": "canxi", "Sắt": "sat", "Kali": "kali"}
NGUONG_KCAL = 0.20
NGUONG_TONG = 100.5  # 100 g + 0,5 g cho làm tròn từng thành phần
BOI_TRUNG_VI = 10
# Kết luận soát mục 3c (người dùng, nguyên văn ý): không sửa số.
SOAT_3C_NGAY = "2026-12-08"
SOAT_3C_GHI_CHU = [
    "Rau muống (17): folat 194 mcg và vitamin K 482,9 mcg trùng khớp số liệu cải bó xôi (spinach) của USDA, nhiều khả năng "
    "nguồn mượn số liệu; độ lớn hợp lý với rau lá nên giữ nguyên.",
]


def khong_dau(s):
    s = unicodedata.normalize("NFD", norm(s).replace("đ", "d"))
    return "".join(c for c in s if unicodedata.category(c) != "Mn")


def ten_khop(tren_trang, ten_viet):
    """Mọi từ của ten_viet (không dấu) xuất hiện trong tên trên trang -> khớp; ngược lại để người dùng soát."""
    t = khong_dau(tren_trang).replace(",", " ").split()
    return all(w in t for w in khong_dau(ten_viet).split())


def fmt(v):
    if v is None:
        return "–"
    return f"{v:,.1f}".replace(",", " ").replace(".", ",") if abs(v) >= 1000 else f"{v:.2f}".rstrip("0").rstrip(".").replace(".", ",")


def main(argv=None):
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--out", default=str(OUT))
    a = ap.parse_args(argv)
    with CLASSES_V3.open(encoding="utf-8-sig") as f:
        cls = {r["class_id"]: r["ten_viet"] for r in csv.DictReader(f)}
    tep = sorted(p for p in RAW_DIR.glob("*.txt") if p.name.split("_", 1)[0].isdigit())
    V, INFO, LOI, TRO = defaultdict(dict), {}, {}, {}
    for p in tep:
        rows, thieu, loi = parse(p)
        cid = str(int(p.name.split("_", 1)[0]))
        info, raw, _ = doc_tep(p)
        INFO[cid] = (p.name, info)
        LOI[cid] = loi
        for r in rows:
            V[cid][r["chat"]] = r["gia_tri"]
        ash = [val for _, ten, val, _u in raw if norm(ten) == "ash" and val]
        TRO[cid] = so(ash[0].strip()) if ash else None
    ids = sorted(INFO, key=int)
    L = ["# Kiểm tra số liệu dinh dưỡng (30 tệp nutrition_raw)", "",
         "Sinh bởi `src/check_nutrition.py` từ `data_meta/nutrition_raw/*.txt` (đọc bằng `parse_nutrition_txt.py`). "
         "**Chỉ kiểm tra, không sửa số.** Quy tắc đọc: dấu chấm = hàng nghìn (\"6.597\" → 6597), dấu phẩy = thập phân; "
         "trang ghi 0 / 0,0 → lưu 0; trang không có dòng → NULL (app hiện \"–\"). Mục đánh dấu ⚠ là để soát lại với trang "
         "gốc, không có nghĩa là số sai.", ""]

    # 1. Đầu tệp
    L += ["## 1. Đầu tệp, tên, mã số", "", f"Tệp: {len(tep)}; class_id thiếu tệp: "
          + (", ".join(c for c in sorted(cls, key=int) if c not in INFO) or "không có") + ".", "",
          "| class_id | tệp | ten_viet (classes_v3) | Tên trên trang | Mã số | Năng lượng | Ngày truy cập | Kiểm |",
          "|---|---|---|---|---|---|---|---|"]
    ma_lop = defaultdict(list)
    n_canh_bao = 0
    for c in ids:
        name, info = INFO[c]
        thieu = [k for k in ("Tên", "Mã số", "Năng lượng", "Ngày truy cập") if not info.get(k)]
        ghi = []
        if thieu:
            ghi.append("⚠ thiếu " + ", ".join(thieu))
        if c not in cls:
            ghi.append("⚠ class_id không có trong classes_v3")
        elif info.get("Tên") and not ten_khop(info["Tên"], cls[c]):
            ghi.append("⚠ tên không chứa đủ từ của ten_viet, soát lại")
        if LOI[c]:
            ghi.append("⚠ lỗi đọc: " + " | ".join(LOI[c]))
        n_canh_bao += bool(ghi)
        ma_lop[info.get("Mã số", "")].append(c)
        L.append(f"| {c} | {name} | {cls.get(c, '?')} | {info.get('Tên', '')} | {info.get('Mã số', '')} | "
                 f"{info.get('Năng lượng', '')} | {info.get('Ngày truy cập', '')} | {'; '.join(ghi) or 'ok'} |")
    trung = {m: v for m, v in ma_lop.items() if len(v) > 1}
    L += ["", "Mã số trùng giữa hai lớp: " + ("; ".join(f"⚠ {m}: lớp {', '.join(v)}" for m, v in trung.items())
                                                  if trung else "không có.") + "", ""]

    # 2. NULL
    L += ["## 2. Đủ 21 chất / chất trống (NULL)", "",
          "Đã kiểm: không có tên chất nào trong tệp bị bỏ sót do viết khác (các dòng không thuộc 21 chất là axit amin, axit "
          "béo, B1/B2/B3/B5, Folate food, Ash, ...), và mọi tệp được đọc đến khối cuối. Vậy NULL = trang không có dòng đó.", "",
          "| class_id | ten_viet | số chất có | chất NULL |", "|---|---|---|---|"]
    null_by_chat = defaultdict(list)
    for c in ids:
        miss = [m for m in MA if m not in V[c]]
        for m in miss:
            null_by_chat[m].append(c)
        L.append(f"| {c} | {cls.get(c, '?')} | {21 - len(miss)}/21 | {', '.join(TEN_CHAT[m] for m in miss) or '—'} |")
    L += ["", "Theo chất (số lớp NULL / 30: các class_id):", ""]
    L += [f"- {TEN_CHAT[m]}: {len(null_by_chat[m])}/30" + (f": {', '.join(null_by_chat[m])}" if null_by_chat[m] else "")
          for m in MA]
    L.append("")

    # 3. Hợp lý
    L += ["## 3. Kiểm tra hợp lý", "", "### 3a. Năng lượng so với 4×đạm + 4×bột đường + 9×béo", "",
          f"Lệch = (tính − trang) / trang; |lệch| > {NGUONG_KCAL:.0%} → ⚠. Chưa rõ \"Chất bột đường\" trên trang có gồm xơ "
          "hay không, và trang có thể dùng hệ số Atwater riêng cho từng thực phẩm, nên lệch vừa phải là bình thường. "
          "Lớp thiếu chất béo: tính với béo = 0 (ghi chú).", "",
          "| class_id | ten_viet | kcal trang | đạm | béo | bột đường | kcal tính | lệch | |", "|---|---|---|---|---|---|---|---|---|"]
    n_kcal = 0
    for c in ids:
        v = V[c]
        if "nang_luong" not in v:
            L.append(f"| {c} | {cls.get(c)} | – | | | | | | ⚠ thiếu năng lượng |")
            continue
        P, F, C = v.get("chat_dam"), v.get("chat_beo"), v.get("chat_bot_duong")
        if P is None or C is None:
            L.append(f"| {c} | {cls.get(c)} | {fmt(v['nang_luong'])} | {fmt(P)} | {fmt(F)} | {fmt(C)} | – | – | thiếu đạm/bột đường |")
            continue
        k = 4 * P + 4 * C + 9 * (F or 0)
        d = (k - v["nang_luong"]) / v["nang_luong"]
        bad = abs(d) > NGUONG_KCAL
        n_kcal += bad
        L.append(f"| {c} | {cls.get(c)} | {fmt(v['nang_luong'])} | {fmt(P)} | {fmt(F)} | {fmt(C)} | {fmt(k)} | {d:+.0%} | "
                 + ("⚠ " if bad else "") + ("béo NULL → 0" if F is None else "") + " |")
    L += ["", f"### 3b. Nước + đạm + béo + bột đường + xơ + tro (g / 100 g)", "",
          "Thành phần NULL không cộng (ghi ra). **Nhận xét từ số đo:** tổng KHÔNG gồm xơ nằm trong 99,7–100 g ở mọi lớp, "
          "còn tổng có xơ luôn vượt 100 g → \"Chất bột đường\" trên trang nhiều khả năng là glucid tổng tính theo hiệu "
          "(đã gồm xơ); cộng thêm xơ là đếm hai lần. Đây là suy luận từ số, trang không ghi rõ. Vì vậy ⚠ đặt theo "
          f"**tổng không xơ > {NGUONG_TONG:g} g** (0,5 g cho làm tròn).", "",
          "| class_id | ten_viet | nước | đạm | béo | bột đường | xơ | tro | tổng | tổng không xơ | thành phần NULL | |",
          "|---|---|---|---|---|---|---|---|---|---|---|---|"]
    n_tong = 0
    for c in ids:
        v = V[c]
        parts = {"nước": v.get("nuoc"), "đạm": v.get("chat_dam"), "béo": v.get("chat_beo"),
                 "bột đường": v.get("chat_bot_duong"), "xơ": v.get("chat_xo"), "tro": TRO[c]}
        tong = sum(x for x in parts.values() if x is not None)
        ko_xo = tong - (parts["xơ"] or 0)
        bad = ko_xo > NGUONG_TONG
        n_tong += bad
        L.append(f"| {c} | {cls.get(c)} | " + " | ".join(fmt(x) for x in parts.values()) + f" | {fmt(tong)} | {fmt(ko_xo)} | "
                 + (", ".join(k for k, x in parts.items() if x is None) or "—") + f" | {'⚠' if bad else ''} |")
    L += ["", f"### 3c. Giá trị > {BOI_TRUNG_VI} × trung vị của chất đó (các lớp có số > 0)", "",
          "| chất | trung vị (n lớp) | class_id | ten_viet | giá trị | bội số | |", "|---|---|---|---|---|---|---|"]
    with THAY_THE.open(encoding="utf-8-sig") as f:
        thay = list(csv.DictReader(f))
    da_thay = {(r["class_id"], r["chat"]) for r in thay}
    n_le = 0
    for m in MA:
        xs = [V[c][m] for c in ids if V[c].get(m)]
        if len(xs) < 3:
            continue
        med = statistics.median(xs)
        for c in ids:
            x = V[c].get(m)
            if x and med > 0 and x > BOI_TRUNG_VI * med:
                n_le += 1
                L.append(f"| {TEN_CHAT[m]} ({dict((q[0], q[2]) for q in CHAT)[m]}) | {fmt(med)} ({len(xs)}) | {c} | "
                         f"{cls.get(c)} | {fmt(x)} | {x / med:.1f}× | {'đã thay (mục 5)' if (c, m) in da_thay else ''} |")
    if not n_le:
        L.append("| — | | | | | không có | |")
    L += ["", f"Người dùng soát ({SOAT_3C_NGAY}): 2 giá trị đánh dấu \"đã thay\" xem mục 5; các giá trị còn lại giữ nguyên, "
          "hợp lý.", ""] + [f"- {x}" for x in SOAT_3C_GHI_CHU]

    # 4. Đối chiếu đợt 1
    with BATCH1.open(encoding="utf-8-sig") as f:
        old = list(csv.DictReader(f))
    L += ["", "## 4. Đối chiếu 10 lớp đợt 1 (data_meta/nutrition_source.csv, chép tay 2026-10-26) với tệp txt mới", "",
          "So số (bản cũ viết dấu chấm thập phân), mã số, tên trên trang. Ô trống bản cũ = \"không có dòng này trên trang\".", "",
          "| class_id | chất | bản cũ | txt mới | |", "|---|---|---|---|---|"]
    n_lech, meta_lech = 0, []
    for r in sorted(old, key=lambda r: (int(r["class_id"]), r["chat_dinh_duong"])):
        c, m = r["class_id"], TEN_CU[r["chat_dinh_duong"]]
        o = float(r["gia_tri_tren_100g_an_duoc"]) if r["gia_tri_tren_100g_an_duoc"].strip() else None
        n = V[c].get(m)
        if (o is None) != (n is None) or (o is not None and abs(o - n) > 1e-9):
            n_lech += 1
            L.append(f"| {c} {cls.get(c)} | {TEN_CHAT[m]} | {fmt(o)} | {fmt(n)} | ⚠ lệch |")
    for c in sorted({r["class_id"] for r in old}, key=int):
        r0 = next(r for r in old if r["class_id"] == c)
        info = INFO[c][1]
        if r0["ma_so_vdd"] != info.get("Mã số") or norm(r0["ten_tren_trang"]) != norm(info.get("Tên", "")):
            meta_lech.append(f"- ⚠ lớp {c}: bản cũ {r0['ma_so_vdd']} \"{r0['ten_tren_trang']}\" / txt {info.get('Mã số')} "
                             f"\"{info.get('Tên')}\"")
    if not n_lech:
        L.append(f"| — | | | | không lệch ({len(old)} ô so) |")
    L += ["", "Mã số / tên trên trang: " + ("lệch:" if meta_lech else "khớp cả 10 lớp.")] + meta_lech

    # 5. Giá trị đã thay thế
    dv = {q[0]: q[2] for q in CHAT}
    L += ["", "## 5. Giá trị đã thay thế", "",
          "Ô nghi lỗi trong nguồn gốc, người dùng quyết định thay (data_meta/nutrition_thay_the.csv). Tệp txt và "
          "nutrition_raw.csv giữ nguyên số của Viện; chỉ CSDL app (nutrition.sqlite) dùng số mới, cột `nguon` ghi nguồn thay, "
          "cột `gia_tri_goc_vdd` giữ số Viện, cột `ghi_chu` ghi lý do; log: data_meta/nutrition_thay_the_log.csv. "
          "Số USDA và AFCD do người dùng cung cấp. App hiện dấu * ở các ô này.", "",
          "| class_id | loại | chất | VN 2007 (mã số) | USDA | AFCD | app dùng | nguồn thay | ghi chú |",
          "|---|---|---|---|---|---|---|---|---|"]
    for r in thay:
        c, m, u = r["class_id"], r["chat"], dv[r["chat"]]
        vn = V[c].get(m)
        nguyen = lambda x: f"{float(x):g}".replace(".", ",")  # noqa: E731  (không làm tròn: 0,125 giữ 3 chữ số)
        afcd = f"{nguyen(r['gia_tri_afcd'])} {u}" if r.get("gia_tri_afcd", "").strip() else "chưa có"
        L.append(f"| {c} | {cls.get(c)} | {TEN_CHAT[m]} | {fmt(vn)} {u} ({INFO[c][1].get('Mã số')}) | "
                 f"{nguyen(r['gia_tri_moi'])} {u} | {afcd} | USDA | {r['nguon']} | {r['ghi_chu']} |")
        if vn is None or abs(vn - float(r["gia_tri_vdd"])) > 1e-9:
            L.append(f"| ⚠ {c} | | {TEN_CHAT[m]} | txt {fmt(vn)} ≠ gia_tri_vdd {r['gia_tri_vdd']} trong CSV | | | | | |")
    L += ["", "Ghi chú nguồn: mã FDC 168448 (bí đỏ) do người dùng cung cấp. Mã FDC của mục \"Sweet potato, raw, unprepared\" "
          "(SR Legacy) chưa tra được: ngày 2026-12-08 máy không truy cập được fdc.nal.usda.gov / api.nal.usda.gov (lỗi DNS), "
          "nên ghi tên mục thay cho mã."]

    tom = (f"Tóm tắt: {len(ids)} tệp; đầu tệp cảnh báo {n_canh_bao}; mã số trùng {len(trung)}; năng lượng lệch > 20%: "
           f"{n_kcal}; tổng khối lượng (không xơ) > 100,5 g: {n_tong}; giá trị > 10× trung vị: {n_le}; lệch so với đợt 1: {n_lech} ô"
           f"{', ' + str(len(meta_lech)) + ' lớp lệch mã/tên' if meta_lech else ''}.")
    L.insert(4, tom)
    L.insert(5, "")
    Path(a.out).write_text("\n".join(L) + "\n", encoding="utf-8")
    print(tom)
    print("ghi", a.out)


if __name__ == "__main__":
    main()
