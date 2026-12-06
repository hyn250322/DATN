"""Kiểm tra ánh xạ đường dẫn: đếm ảnh tồn tại / thiếu theo bộ nguồn (train + val, và oos_val nếu có).

Với bộ thiếu ảnh, tìm trong --search_root (mặc định /kaggle/input nếu có) các thư mục D sao cho D/<phần sau prefix>
tồn tại với vài ảnh mẫu, rồi in gợi ý "root" để sửa file data_roots*.json.

Chạy: python -I src/check_paths.py --roots data_meta/data_roots.json
      python src/check_paths.py --roots data_meta/data_roots_kaggle.json        (trên Kaggle)
"""
import argparse
import csv
import json
import os
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))  # chạy được với python -I
from data_common import OOS, ROOT, load_roots, load_split_rows, resolve_path


def print_tree(base, max_depth=5, max_children=6, max_lines=120):
    """In cây thư mục (chỉ thư mục, kèm số thư mục con / số file) để thấy cấu trúc thật của /kaggle/input.
    Mỗi thư mục chỉ đi vào tối đa max_children thư mục con."""
    base = Path(base)
    n = 0
    for d, dirs, files in os.walk(base):
        depth = len(Path(d).relative_to(base).parts)
        dirs.sort()
        print(f"{'  ' * depth}{Path(d).name or d}/  ({len(dirs)} thư mục, {len(files)} file)")
        dirs[:] = [] if depth >= max_depth - 1 else dirs[:max_children]
        n += 1
        if n >= max_lines:
            print("  ... (cắt bớt)")
            return


def find_roots(search_root, rels, max_depth=7):
    """Thư mục D dưới search_root (sâu tối đa max_depth) chứa D/rel cho mọi rel mẫu."""
    found = []
    base = Path(search_root)
    for d, dirs, _ in os.walk(base):
        depth = len(Path(d).relative_to(base).parts)
        if depth >= max_depth:
            dirs[:] = []
        if all((Path(d) / r).is_file() for r in rels):
            found.append(d)
    return found


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser()
    ap.add_argument("--roots", default=str(ROOT / "data_meta/data_roots.json"))
    ap.add_argument("--search_root", default="/kaggle/input" if Path("/kaggle/input").exists() else None)
    ap.add_argument("--no_oos", action="store_true")
    ap.add_argument("--write_suggested", help="ghi file roots mới khi mỗi bộ thiếu có đúng 1 gợi ý root")
    args = ap.parse_args()

    roots = load_roots(args.roots)
    sp = load_split_rows()
    rows = sp["train"] + sp["val"]
    if not args.no_oos and OOS.exists():
        with OOS.open(encoding="utf-8-sig") as f:
            rows += [r for r in csv.DictReader(f) if r["split_oos"] == "oos_val"]
    have, miss, sample_miss = Counter(), Counter(), {}
    for r in rows:
        p = resolve_path(r, roots)
        if p.is_file():
            have[r["bo_nguon"]] += 1
        else:
            miss[r["bo_nguon"]] += 1
            sample_miss.setdefault(r["bo_nguon"], []).append(r)
    print(f"roots: {args.roots}")
    print(f"{'bộ':<5} {'tồn tại':>8} {'thiếu':>8}  root")
    for bo in sorted(set(have) | set(miss), key=lambda b: int(b[1:])):
        print(f"{bo:<5} {have[bo]:>8} {miss[bo]:>8}  {roots[bo]['root']}")
    print(f"TỔNG  {sum(have.values()):>8} {sum(miss.values()):>8}")
    if miss and args.search_root:
        print(f"\nCây thư mục {args.search_root} (để đối chiếu cấu trúc thật):")
        print_tree(args.search_root)
    suggested = {}
    for bo, rs in sample_miss.items():
        pre = roots[bo]["prefix"]
        rels = [r["duong_dan"][len(pre):].lstrip("/") for r in rs[:3]]
        print(f"\n[{bo}] ví dụ thiếu: {resolve_path(rs[0], roots)}")
        if args.search_root:
            cand = find_roots(args.search_root, rels)
            print(f"[{bo}] gợi ý root: {cand if cand else 'không tìm thấy dưới ' + args.search_root}")
            if len(cand) == 1:
                suggested[bo] = cand[0]
    if args.write_suggested and sample_miss:
        if set(suggested) == set(sample_miss):
            cfg = json.loads(Path(args.roots).read_text(encoding="utf-8"))
            for bo, root in suggested.items():
                cfg[bo]["root"] = Path(root).as_posix()
            cfg["_mo_ta"] = f"Sinh tự động bởi check_paths.py từ {args.roots} (root theo gợi ý). Kiểm tra lại bằng check_paths."
            Path(args.write_suggested).write_text(json.dumps(cfg, ensure_ascii=False, indent=1), encoding="utf-8")
            print(f"\nđã ghi roots gợi ý: {args.write_suggested} ({', '.join(sorted(suggested))})")
        else:
            print(f"\nkhông ghi roots gợi ý: bộ thiếu không có đúng 1 gợi ý: "
                  f"{sorted(set(sample_miss) - set(suggested))}")
    sys.exit(1 if miss else 0)


if __name__ == "__main__":
    main()
