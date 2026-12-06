"""Việc 1: khảo sát bộ dữ liệu ảnh rau củ quả trên Kaggle (CHỈ liệt kê, KHÔNG tải ảnh).

Gọi lệnh `kaggle` (CLI 2.2.4, đã kiểm tra `-h`) qua subprocess:
  search   : `kaggle datasets list -s <từ khóa> --format json` -> data/raw/kaggle_survey/search.json
  inspect  : với từng ref trong data_meta/kaggle_candidates.txt:
             `kaggle datasets metadata -p <dir> <ref>` (giấy phép, mô tả)
             `kaggle datasets files <ref> --page-size 200 --format json` (phân trang bằng --page-token)
             -> data/raw/kaggle_survey/<owner>__<slug>/{dataset-metadata.json, files.json}
  report   : đếm ảnh theo thư mục lớp, ánh xạ qua data_meta/kaggle_class_map.csv,
             ghi data_meta/sources.csv và docs/kaggle_survey.md
"""
import argparse
import csv
import json
import re
import subprocess
import sys
import time
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SURVEY_DIR = ROOT / "data" / "raw" / "kaggle_survey"
CANDIDATES = ROOT / "data_meta" / "kaggle_candidates.txt"
CLASS_MAP = ROOT / "data_meta" / "kaggle_class_map.csv"
CLASSES = ROOT / "data_meta" / "classes.csv"
SOURCES = ROOT / "data_meta" / "sources.csv"
REPORT = ROOT / "docs" / "kaggle_survey.md"

IMAGE_EXT = {".jpg", ".jpeg", ".png", ".bmp", ".webp", ".gif", ".tif", ".tiff"}
SHORTAGE = 150
REQUEST_DELAY = 1.0  # giây giữa hai lần gọi API để tránh 429

SEARCH_TERMS = [
    "fruit vegetable image classification", "fruits and vegetables image", "vegetable images",
    "fruit images", "fruits 360", "vietnamese fruits", "vietnamese vegetables", "tropical fruits",
    "asian fruits", "durian", "jackfruit", "rambutan", "dragon fruit", "pomelo", "guava",
    "papaya", "pineapple", "watermelon", "mango", "banana", "orange fruit", "water spinach",
    "morning glory vegetable", "bitter gourd", "bitter melon", "mustard greens", "lettuce",
    "sweet potato", "pumpkin", "broccoli", "cabbage", "eggplant", "chili pepper", "corn cob",
    "ginger", "garlic", "onion", "cucumber", "carrot", "potato", "tomato",
]


def run_kaggle(args, retries=6):
    """Gọi CLI; gặp 429 (Too Many Requests) thì chờ 30s, 60s, ... (tối đa 300s) rồi thử lại."""
    for attempt in range(retries + 1):
        res = subprocess.run(["kaggle", *args], capture_output=True, text=True, encoding="utf-8")
        if res.returncode == 0:
            time.sleep(REQUEST_DELAY)
            return res.stdout
        err = res.stderr.strip() or res.stdout.strip()
        if "429" not in err or attempt == retries:
            raise RuntimeError(f"kaggle {' '.join(args[:3])} lỗi: {err[-300:]}")
        wait = min(30 * 2 ** attempt, 300)
        print(f"  429, chờ {wait}s", flush=True)
        time.sleep(wait)


def parse_json_output(out):
    """CLI in dòng 'Next Page Token = ...' trước JSON khi còn trang sau."""
    token = None
    m = re.search(r"Next Page Token = (\S+)", out)
    if m:
        token = m.group(1)
    start = out.find("[")
    data = json.loads(out[start:]) if start >= 0 else []
    return data, token


def cmd_search(_):
    SURVEY_DIR.mkdir(parents=True, exist_ok=True)
    found = {}
    for term in SEARCH_TERMS:
        data, _ = parse_json_output(run_kaggle(["datasets", "list", "-s", term, "--format", "json"]))
        for d in data:
            entry = found.setdefault(d["ref"], {**d, "terms": []})
            entry["terms"].append(term)
        print(f"{term!r}: {len(data)} kết quả")
    out = SURVEY_DIR / "search.json"
    out.write_text(json.dumps(list(found.values()), ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"Tổng {len(found)} bộ khác nhau -> {out}")


def safe_name(ref):
    return ref.replace("/", "__")


def read_candidates():
    refs = []
    for line in CANDIDATES.read_text(encoding="utf-8").splitlines():
        line = line.split("#", 1)[0].strip()
        if line:
            refs.append(line)
    return refs


def cmd_inspect(args):
    for ref in args.refs or read_candidates():
        d = SURVEY_DIR / safe_name(ref)
        d.mkdir(parents=True, exist_ok=True)
        files_path = d / "files.json"
        partial_path = d / "files.partial.json"
        if files_path.exists() and not args.refresh:
            if json.loads(files_path.read_text(encoding="utf-8"))["complete"] or not args.resume_incomplete:
                print(f"{ref}: đã có, bỏ qua")
                continue
        if not (d / "dataset-metadata.json").exists() or args.refresh:
            run_kaggle(["datasets", "metadata", "-p", str(d), ref])
        files, token, pages = [], None, 0
        if partial_path.exists() and not args.refresh:  # tiếp tục từ lần chạy bị ngắt
            st = json.loads(partial_path.read_text(encoding="utf-8"))
            files, token, pages = st["files"], st["token"], st["pages"]
            print(f"{ref}: tiếp tục từ trang {pages + 1}", flush=True)
        while True:
            cli = ["datasets", "files", ref, "--page-size", "200", "--format", "json"]
            if token:
                cli += ["--page-token", token]
            data, token = parse_json_output(run_kaggle(cli))
            files += data
            pages += 1
            partial_path.write_text(json.dumps({"files": files, "token": token, "pages": pages}, ensure_ascii=False),
                                    encoding="utf-8")
            if pages % 50 == 0:
                print(f"  {ref}: {pages} trang, {len(files)} file", flush=True)
            if not token or (args.max_pages and pages >= args.max_pages):
                break
        complete = token is None
        files_path.write_text(json.dumps({"complete": complete, "files": files}, ensure_ascii=False),
                              encoding="utf-8")
        if complete:
            partial_path.unlink()
        print(f"{ref}: {len(files)} file, {pages} trang, đủ={complete}", flush=True)


def load_class_map():
    """kaggle_class_map.csv: ref,folder,class_id,dang_anh,ghi_chu (folder = tên thư mục lớp, so khớp không phân biệt hoa thường)."""
    m = defaultdict(dict)
    with CLASS_MAP.open(encoding="utf-8-sig") as f:
        for r in csv.DictReader(f):
            m[r["ref"]][r["folder"].strip().lower()] = r
    return m


def load_inspected(ref):
    d = SURVEY_DIR / safe_name(ref)
    files = json.loads((d / "files.json").read_text(encoding="utf-8"))
    meta = json.loads((d / "dataset-metadata.json").read_text(encoding="utf-8"))["info"]
    return meta, files


def count_by_folder(files):
    """Đếm ảnh theo tên thư mục cha trực tiếp (gộp các tập train/val/test)."""
    counts = defaultdict(int)
    for f in files:
        p = f["name"]
        if Path(p).suffix.lower() not in IMAGE_EXT:
            continue
        parts = p.split("/")
        counts[parts[-2].strip().lower() if len(parts) >= 2 else "(gốc)"] += 1
    return counts


def cmd_folders(_):
    out = SURVEY_DIR / "folders.csv"
    with out.open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(["ref", "folder", "n_images", "listing_complete"])
        for ref in read_candidates():
            _, files = load_inspected(ref)
            counts = count_by_folder(files["files"])
            for folder, n in sorted(counts.items()):
                w.writerow([ref, folder, n, files["complete"]])
            print(f"{ref}: {len(counts)} thư mục, {sum(counts.values())} ảnh, đủ={files['complete']}")
    print(f"-> {out}")


def license_of(meta):
    names = [l.get("name", "") for l in meta.get("licenses") or [] if l.get("name")]
    return "; ".join(names) if names else "không rõ"


def cmd_report(_):
    classes = {}
    with CLASSES.open(encoding="utf-8-sig") as f:
        for r in csv.DictReader(f):
            classes[r["class_id"]] = r["ten_viet"]
    cmap = load_class_map()
    notes = {}
    if SOURCES.exists():  # giữ cột cach_chup / ghi_chu / chot người dùng hoặc lần trước đã điền
        with SOURCES.open(encoding="utf-8-sig") as f:
            notes = {r["ref"]: r for r in csv.DictReader(f)}

    # bảng[(class_id, dang_anh)][ref] = số ảnh
    table = defaultdict(lambda: defaultdict(int))
    src_rows = []
    for ref in read_candidates():
        meta, files = load_inspected(ref)
        counts = count_by_folder(files["files"])
        covered = set()
        for folder, n in counts.items():
            m = cmap.get(ref, {}).get(folder)
            if not m or not m["class_id"]:
                continue
            key = (m["class_id"], m["dang_anh"] or "")
            table[key][ref] += n
            covered.add(m["class_id"])
        old = notes.get(ref, {})
        src_rows.append({
            "ref": ref,
            "ten": meta.get("title", ""),
            "duong_dan": f"https://www.kaggle.com/datasets/{ref}",
            "giay_phep": license_of(meta),
            "size": old.get("size", ""),  # byte, lấy từ search.json (không gọi API)
            "so_anh": sum(counts.values()),
            "so_lop": len(counts),
            "dem_du": "co" if files["complete"] else "khong (gioi han trang)",
            "cach_chup": old.get("cach_chup", "chưa xác định (cần xem ảnh mẫu)"),
            "loai_co_san": ";".join(f"{c}:{classes[c]}" for c in sorted(covered, key=int)),
            "ghi_chu": old.get("ghi_chu", ""),
            "chot": old.get("chot", ""),
        })

    with SOURCES.open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(src_rows[0].keys()))
        w.writeheader()
        w.writerows(src_rows)

    refs = [r["ref"] for r in src_rows]
    short = {r: f"S{i + 1}" for i, r in enumerate(refs)}
    lines = ["# Khảo sát dữ liệu Kaggle (Việc 1)", "",
             "Sinh tự động bởi `python src/survey_kaggle.py report`. Số ảnh = số file ảnh trong danh sách file của Kaggle "
             "(`kaggle datasets files`), gộp train/val/test, CHƯA lọc trùng và CHƯA xem nội dung ảnh.", "",
             "## Nguồn", "", "| Mã | ref | Giấy phép | Số ảnh | Số lớp | Đếm đủ |", "|---|---|---|---|---|---|"]
    for r in src_rows:
        lines.append(f"| {short[r['ref']]} | {r['ref']} | {r['giay_phep']} | {r['so_anh']} | {r['so_lop']} | {r['dem_du']} |")
    lines += ["", "## Số ảnh mỗi loại theo nguồn", "",
              f"Chỉ tính nguồn có giấy phép rõ ràng ở cột 'Tổng (giấy phép rõ)'; ngưỡng thiếu: < {SHORTAGE} ảnh.", "",
              "| class_id | Loại | Dạng | Tổng | Tổng (giấy phép rõ) | Theo nguồn | Thiếu? |", "|---|---|---|---|---|---|---|"]
    lic_known = {r["ref"] for r in src_rows if r["giay_phep"] not in ("không rõ", "unknown", "other")}
    shortages = []
    for cid in sorted(classes, key=int):
        dangs = sorted({d for (c, d) in table if c == cid}) or [""]
        if cid in ("29", "30"):
            dangs = sorted(set(dangs) | {"nguyen_qua", "mui"})
        for dang in dangs:
            per = table.get((cid, dang), {})
            total = sum(per.values())
            total_ok = sum(n for r, n in per.items() if r in lic_known)
            by = ", ".join(f"{short[r]}={n}" for r, n in sorted(per.items(), key=lambda x: -x[1])) or "—"
            flag = "THIẾU" if total_ok < SHORTAGE else ""
            if flag:
                shortages.append(f"{classes[cid]}{' (' + dang + ')' if dang else ''}: {total_ok}")
            lines.append(f"| {cid} | {classes[cid]} | {dang or '-'} | {total} | {total_ok} | {by} | {flag} |")
    lines += ["", "## Loại/dạng thiếu (< 150 ảnh từ nguồn có giấy phép rõ)", ""]
    lines += [f"- {s}" for s in shortages] or ["- (không có)"]
    REPORT.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))


def main():
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("search")
    p = sub.add_parser("inspect")
    p.add_argument("--refresh", action="store_true")
    p.add_argument("--max-pages", type=int, default=0, help="0 = không giới hạn")
    p.add_argument("--resume-incomplete", action="store_true",
                   help="liệt kê tiếp các bộ có files.json chưa đủ")
    p.add_argument("--refs", nargs="*", help="chỉ xử lý các ref này (mặc định: kaggle_candidates.txt)")
    sub.add_parser("folders")
    sub.add_parser("report")
    args = ap.parse_args()
    sys.stdout.reconfigure(encoding="utf-8")
    {"search": cmd_search, "inspect": cmd_inspect, "folders": cmd_folders, "report": cmd_report}[args.cmd](args)


if __name__ == "__main__":
    main()
