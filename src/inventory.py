"""Kiểm kê lớp ảnh của các bộ Kaggle đã tải về máy -> docs/class_inventory.md.

Đếm file ảnh thật trên đĩa theo thư mục lá (tên lớp gốc), cộng gộp các tập con
(train/test/val...) và ghi rõ phân bố theo thư mục cha để thấy bản sao trùng.
Nhãn lấy từ data_meta/kaggle_class_map.csv (sinh bởi src/build_class_map.py).
In ra bảng class_id × bộ, đánh dấu lớp < 500 ảnh.

Chạy: python -I src/inventory.py
"""
import argparse
import csv
import re
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
KAGGLE = ROOT / "data/raw/kaggle"
IMG_EXT = {".jpg", ".jpeg", ".png", ".bmp", ".webp", ".gif", ".tif", ".tiff", ".jfif"}
UNLABELED = "(thư mục tên số, không nhãn)"
# mã bộ dùng trong chat / sources (giữ nguyên số thứ tự khảo sát)
BO = {
    "misrakahmed/vegetable-image-dataset": "S4",
    "abhisheksubhashswami/fruits-and-vegetables": "S6",
    "jingyazhang97/native-southeast-asian-produce-22-classes-v2": "S7",
    "marquis03/fruits-100": "S9",
    "muhriddinmuxiddinov/fruits-and-vegetables-dataset": "S12",
}
WEAK = 500


def norm_name(name):
    s = re.sub(r"[^a-z]", "", name.lower())
    if s.startswith("fresh") and len(s) > 5:
        s = s[5:]
    for suf in ("es", "s"):
        if s.endswith(suf) and len(s) > len(suf) + 3:
            return s[: -len(suf)]
    return s


def done_datasets():
    return sorted(d for d in KAGGLE.iterdir() if d.is_dir() and (d / ".done").exists())


def ref_of(d):
    return d.name.replace("__", "/", 1)


def iter_images(dataset_dir):
    """-> (path, tên lớp, thư mục cha tương đối) cho mọi file ảnh; trả thêm số file khác qua list."""
    for p in sorted(dataset_dir.rglob("*")):
        if not p.is_file() or p.suffix.lower() not in IMG_EXT:
            continue
        rel = p.parent.relative_to(dataset_dir)
        cls = rel.name or "(gốc)"
        parent = rel.parent.as_posix()
        if cls.isdigit():  # ví dụ marquis03/fruits-100/test/<số>: test.csv ghi category=-1 (không nhãn)
            cls, parent = UNLABELED, f"{parent}/<số>"
        yield p, cls, parent


def scan(dataset_dir):
    """-> {tên lớp: {thư mục cha tương đối: số ảnh}}, số file không phải ảnh."""
    per = defaultdict(lambda: defaultdict(int))
    for _, cls, parent in iter_images(dataset_dir):
        per[cls][parent] += 1
    n_files = sum(1 for p in dataset_dir.rglob("*") if p.is_file() and p.name != ".done")
    return per, n_files - sum(sum(v.values()) for v in per.values())


def load_class_map():
    with (ROOT / "data_meta/kaggle_class_map.csv").open(encoding="utf-8-sig") as f:
        return {(r["ref"], r["folder"]): r for r in csv.DictReader(f)}


def load_classes():
    with (ROOT / "data_meta/classes.csv").open(encoding="utf-8-sig") as f:
        return {r["class_id"]: r["ten_viet"] for r in csv.DictReader(f)}


def load_sources():
    with (ROOT / "data_meta/sources.csv").open(encoding="utf-8-sig") as f:
        return {r["ref"]: r for r in csv.DictReader(f)}


def describe(m, classes):
    if m is None:
        return "CHƯA CÓ TRONG MAP"
    note = f" ({m['ghi_chu']})" if m["ghi_chu"] else ""
    if m["class_id"]:
        return f"{m['class_id']}: {classes[m['class_id']]} [{m['trang_thai']}]{note}"
    return f"[{m['trang_thai']}]{note}"


def main():
    sys.stdout.reconfigure(encoding="utf-8")  # python -I bỏ qua PYTHONIOENCODING
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=str(ROOT / "docs/class_inventory.md"))
    ap.add_argument("--list-all", default="jingyazhang97/native-southeast-asian-produce-22-classes-v2",
                    help="bộ cần liệt kê riêng toàn bộ tên lớp")
    args = ap.parse_args()

    classes, cmap, sources = load_classes(), load_class_map(), load_sources()
    done = done_datasets()
    bos = [BO.get(ref_of(d), ref_of(d)) for d in done]
    lines = ["# Kiểm kê lớp ảnh các bộ Kaggle đã tải", "",
             "Sinh bởi `python -I src/inventory.py`. Số ảnh = số file ảnh đếm trên máy (theo đuôi file),",
             "cộng mọi thư mục cha (train/test/val...); cột phân bố cho thấy bản sao trùng nếu có.",
             "Nhãn theo data_meta/kaggle_class_map.csv (trang_thai: chac_chan | can_xac_nhan | out_of_scope).",
             "Chưa loại ảnh trùng/hỏng (xem docs/dedupe_report.md).", ""]
    totals = defaultdict(lambda: defaultdict(int))  # class_id -> bo -> n (chỉ chac_chan)
    listed, summary, sections = {}, [], []
    for d in done:
        ref = ref_of(d)
        bo = BO.get(ref, ref)
        lic = sources.get(ref, {}).get("giay_phep", "không rõ")
        per, other = scan(d)
        n_img = sum(sum(v.values()) for v in per.values())
        summary.append(f"| {bo} | {ref} | {lic} | {sources.get(ref, {}).get('size', '')} | {len(per)} | {n_img} | {other} |")
        rows = []
        for cls in sorted(per, key=str.lower):
            n = sum(per[cls].values())
            dist = "; ".join(f"{k or '.'}: {v}" for k, v in sorted(per[cls].items()))
            m = cmap.get((ref, cls))
            if m and m["class_id"] and m["trang_thai"] == "chac_chan":
                totals[m["class_id"]][bo] += n
            rows.append(f"| {cls} | {n} | {dist} | {bo} | {lic} | {describe(m, classes)} |")
        sections += [f"## {bo} {ref}", "", f"Giấy phép: {lic}. Số lớp: {len(per)}. Ảnh: {n_img}. File khác: {other}.", "",
                     "| Tên lớp gốc | Số ảnh | Phân bố theo thư mục cha | Bộ | Giấy phép | Nhãn |",
                     "|---|---|---|---|---|---|", *rows, ""]
        if ref == args.list_all:
            listed = per

    table = ["| class_id | Tên | " + " | ".join(bos) + " | Tổng | < 500 |",
             "|---|---|" + "---|" * (len(bos) + 2)]
    for cid in sorted(classes, key=int):
        by = totals.get(cid, {})
        tot = sum(by.values())
        table.append(f"| {cid} | {classes[cid]} | " + " | ".join(str(by.get(b, 0)) for b in bos)
                     + f" | {tot} | {'**YẾU**' if tot < WEAK else ''} |")
    lines += ["## Tóm tắt các bộ", "",
              "| Mã | Bộ | Giấy phép | Size (byte, search.json) | Số lớp | Ảnh | File khác |",
              "|---|---|---|---|---|---|---|", *summary, "",
              f"## Số ảnh theo class_id × bộ (chỉ trang_thai = chac_chan, trước dedupe; YẾU = < {WEAK})", "",
              *table, "", *sections,
              f"## Toàn bộ tên lớp của {args.list_all} ({len(listed)} lớp)", ""]
    lines += [f"{i}. {c} — {sum(listed[c].values())} ảnh" for i, c in enumerate(sorted(listed, key=str.lower), 1)] \
        or ["(chưa tải)"]
    Path(args.out).write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(table))
    print(f"wrote {args.out}: {len(done)} datasets")


if __name__ == "__main__":
    main()
