"""Ghép ảnh mẫu (contact sheet 5x4) cho từng cặp lớp–bộ -> docs/samples/<class_id>_<bo>.jpg.

Lấy ngẫu nhiên 20 ảnh (seed cố định) trong các thư mục có trang_thai = chac_chan,
gộp mọi tập con gốc. Mỗi ô ~200 px, góc trên trái ghi số thứ tự ô (1..20) để
tham chiếu trong docs/sample_review.md. Danh sách ảnh được chọn ghi kèm .txt.

Chạy: python -I src/contact_sheet.py --classes 27 28 29 30 10 14 15 17 26 13
"""
import argparse
import random
import sys
from collections import defaultdict
from pathlib import Path

from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).resolve().parent))  # chạy được với python -I
from inventory import BO, ROOT, done_datasets, iter_images, load_class_map, ref_of

CELL, COLS, ROWS = 200, 5, 4


def make_sheet(paths, out):
    sheet = Image.new("RGB", (CELL * COLS, CELL * ROWS), "white")
    draw = ImageDraw.Draw(sheet)
    for i, p in enumerate(paths):
        x, y = (i % COLS) * CELL, (i // COLS) * CELL
        try:
            with Image.open(p) as im:
                im = im.convert("RGB")
                im.thumbnail((CELL - 4, CELL - 4))
                sheet.paste(im, (x + (CELL - im.width) // 2, y + (CELL - im.height) // 2))
        except Exception as e:  # ảnh lỗi: để ô trống, ghi chữ
            draw.text((x + 10, y + 90), f"LOI: {type(e).__name__}", fill="red")
        draw.rectangle([x, y, x + 22, y + 14], fill="black")
        draw.text((x + 3, y + 2), str(i + 1), fill="yellow")
    sheet.save(out, quality=90)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--classes", nargs="+", required=True)
    ap.add_argument("--n", type=int, default=COLS * ROWS)
    ap.add_argument("--seed", type=int, default=42)
    ap.add_argument("--out", default=str(ROOT / "docs/samples"))
    args = ap.parse_args()

    cmap = load_class_map()
    pool = defaultdict(list)  # (class_id, bo) -> paths
    for d in done_datasets():
        ref = ref_of(d)
        for p, cls, _ in iter_images(d):
            m = cmap.get((ref, cls))
            if m and m["trang_thai"] == "chac_chan" and m["class_id"] in args.classes:
                pool[(m["class_id"], BO[ref])].append(p)

    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    for (cid, bo), paths in sorted(pool.items(), key=lambda kv: (int(kv[0][0]), kv[0][1])):
        pick = random.Random(args.seed).sample(sorted(paths), min(args.n, len(paths)))
        name = f"{cid}_{bo}"
        make_sheet(pick, out / f"{name}.jpg")
        (out / f"{name}.txt").write_text(
            "\n".join(f"{i + 1}\t{p.relative_to(ROOT).as_posix()}" for i, p in enumerate(pick)) + "\n",
            encoding="utf-8")
        print(f"{name}.jpg: {len(pick)}/{len(paths)} ảnh")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
