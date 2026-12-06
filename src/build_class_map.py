"""Sinh lại data_meta/kaggle_class_map.csv theo classes.csv hiện tại (bản v3).

- 5 bộ đã tải (data/raw/kaggle/*/.done): liệt kê MỌI thư mục lớp trên đĩa, gán
  class_id theo bảng tên NEW_MAP (khớp chính xác tên đã chuẩn hóa); còn lại out_of_scope.
- Các bộ chưa tải (dòng cũ trong map): đổi class_id cũ -> mới qua ten_viet
  (classes_old.csv -> classes.csv); loại đã bỏ -> out_of_scope.
trang_thai: chac_chan | can_xac_nhan | out_of_scope.

Chạy: python -I src/build_class_map.py
"""
import csv
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))  # chạy được với python -I
from inventory import ROOT, UNLABELED, norm_name, scan

MAP = ROOT / "data_meta/kaggle_class_map.csv"
FIELDS = ["ref", "folder", "class_id", "dang_anh", "trang_thai", "ghi_chu"]

# tên đã chuẩn hóa (chữ thường, bỏ ký tự không phải a-z, bỏ tiền tố fresh) -> class_id v3
NEW_MAP = {
    "tomato": 1, "carrot": 2, "potato": 3, "onion": 4, "garlic": 5, "cucumber": 6,
    "pumpkin": 7, "cabbage": 8, "broccoli": 9, "cauliflower": 10,
    "eggplant": 11, "brinjal": 11, "aubergine": 11,
    "chili": 12, "chilli": 12, "chillipepper": 12, "chilipepper": 12, "redchilipepper": 12,
    "jalapeno": 12, "jalepeno": 12,
    "bittergourd": 13, "bottlegourd": 14, "radish": 15, "sweetpotato": 16, "waterspinach": 17,
    "banana": 18, "cavendishbanana": 18, "ladyfingerbanana": 18, "pisangtanduk": 18,
    "orange": 19, "mango": 20, "goldenmango": 20, "greenmango": 20, "watermelon": 21,
    "dragonfruit": 22, "pineapple": 23, "papaya": 24, "guava": 25, "rambutan": 26,
    "jackfruit": 27, "durian": 28, "longan": 29, "litchi": 30, "lychee": 30,
}
# Người dùng chốt: không thuộc 30 lớp (ghi chú riêng để dễ tra)
OUT_NOTES = {
    "mangosteen": "măng cụt - không phải xoài",
    "peaeggplant": "cà pháo/cà dại - không thuộc cà tím", "thaieggplant": "cà tím Thái - không thuộc cà tím",
    "strawberryguava": "ổi dâu - không thuộc ổi", "cornkernel": "hạt ngô",
    "bellpepper": "ớt chuông", "capsicum": "ớt chuông", "paprika": "ớt chuông",
    "corn": "bắp ngô - đã bỏ khỏi 30 lớp", "sweetcorn": "bắp ngô - đã bỏ khỏi 30 lớp",
    "ginger": "gừng - đã bỏ khỏi 30 lớp", "lettuce": "xà lách - đã bỏ khỏi 30 lớp",
    "spinach": "rau bina", "grapefruit": "bưởi chùm", "redgrapefruit": "bưởi chùm",
}


def classify(folder):
    """-> (class_id, trang_thai, ghi_chu) cho một thư mục lớp của bộ đã tải."""
    if folder == UNLABELED:
        return "", "out_of_scope", "không có nhãn (test.csv category=-1)"
    rotten = folder.lower().startswith("rotten")
    n = norm_name(folder)
    if rotten:
        n = norm_name(folder[len("rotten"):])
        return "", "out_of_scope", "ảnh thối - loại" + (f" (gốc lớp {NEW_MAP[n]})" if n in NEW_MAP else "")
    if n in OUT_NOTES:
        return "", "out_of_scope", OUT_NOTES[n]
    if n in NEW_MAP:
        return str(NEW_MAP[n]), "chac_chan", ""
    return "", "out_of_scope", "không thuộc 30 lớp"


def main():
    sys.stdout.reconfigure(encoding="utf-8")  # python -I bỏ qua PYTHONIOENCODING
    with (ROOT / "data_meta/classes_old.csv").open(encoding="utf-8-sig") as f:
        old_name = {r["class_id"]: r["ten_viet"] for r in csv.DictReader(f)}
    with (ROOT / "data_meta/classes.csv").open(encoding="utf-8-sig") as f:
        new_id = {r["ten_viet"]: r["class_id"] for r in csv.DictReader(f)}
    with MAP.open(encoding="utf-8-sig") as f:
        old_rows = list(csv.DictReader(f))

    root = ROOT / "data/raw/kaggle"
    done = sorted(d for d in root.iterdir() if d.is_dir() and (d / ".done").exists())
    done_refs = {d.name.replace("__", "/", 1) for d in done}

    rows = []
    for d in done:
        ref = d.name.replace("__", "/", 1)
        per, _ = scan(d)
        for folder in sorted(per, key=str.lower):
            cid, st, note = classify(folder)
            rows.append({"ref": ref, "folder": folder, "class_id": cid, "dang_anh": "",
                         "trang_thai": st, "ghi_chu": note})
    for r in old_rows:  # bộ chưa tải: giữ dòng, đổi sang class_id mới
        if r["ref"] in done_refs:
            continue
        if r.get("trang_thai"):  # đã là map v3 (có trang_thai) -> giữ nguyên, không đổi id lần nữa
            rows.append({k: r[k] for k in FIELDS})
            continue
        name = old_name.get(r["class_id"], "")
        if name and name in new_id:
            cid, st = new_id[name], "can_xac_nhan" if "cần xác nhận" in r["ghi_chu"] else "chac_chan"
        else:
            cid, st = "", "out_of_scope"
            if name:
                r["ghi_chu"] = f"{name} - đã bỏ khỏi 30 lớp" + (f"; {r['ghi_chu']}" if r["ghi_chu"] else "")
        rows.append({"ref": r["ref"], "folder": r["folder"], "class_id": cid,
                     "dang_anh": r["dang_anh"], "trang_thai": st, "ghi_chu": r["ghi_chu"]})

    with MAP.open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=FIELDS)
        w.writeheader()
        w.writerows(rows)
    print(f"{MAP.name}: {len(old_rows)} -> {len(rows)} dòng")


if __name__ == "__main__":
    main()
