"""Kiểm tra thành phần ảnh lớp 7 bí đỏ (CHỈ XEM: không sửa dữ liệu, không train).

1. Train cũ (data_meta/images_metadata.csv, trang_thai = ok, split = train, class_id = 7): mỗi bộ nguồn (bo_nguon)
   lấy ngẫu nhiên tối đa 60 ảnh (random.Random(42), trên danh sách sắp theo image_id) ->
   runs/kiem_tra_bi_do/train_cu_<bo_nguon>.png.
2. Ảnh bổ sung v2 lớp 7 (data_meta/v2_train_extra.csv, trang_thai = ok) -> runs/kiem_tra_bi_do/v2_bo_sung.png.
Danh sách ảnh trên mỗi sheet (số thứ tự ô -> image_id): runs/kiem_tra_bi_do/danh_sach.csv.

Chạy: python -I src/kiem_tra_bi_do.py
"""
import csv
import random
import sys
from collections import Counter, defaultdict
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont, ImageOps

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))
from data_common import load_roots, load_split_rows, resolve_path  # noqa: E402

OUT = ROOT / "runs/kiem_tra_bi_do"
LOP, MAX_MOI_BO, SEED = "7", 60, 42
C, COLS = 200, 10


def sheet(rows, paths, out, tieu_de, font):
    n = (len(rows) + COLS - 1) // COLS
    im = Image.new("RGB", (COLS * C, 30 + n * (C + 18)), "white")
    d = ImageDraw.Draw(im)
    d.text((5, 5), tieu_de, fill="black", font=font)
    for i, (r, p) in enumerate(zip(rows, paths)):
        x, y = (i % COLS) * C, 30 + (i // COLS) * (C + 18)
        try:
            t = ImageOps.exif_transpose(Image.open(p)).convert("RGB")
            t.thumbnail((C - 6, C - 6))
            im.paste(t, (x + 3 + (C - 6 - t.width) // 2, y + 3 + (C - 6 - t.height) // 2))
        except Exception as e:  # noqa: BLE001
            d.text((x + 5, y + 50), str(e)[:24], fill="red", font=font)
        d.text((x + 3, y + C), f"{i + 1}. {r['image_id']}", fill="black", font=font)
    im.save(out)


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    OUT.mkdir(parents=True, exist_ok=True)
    font = ImageFont.truetype(str(ROOT / "app/assets/fonts/BeVietnamPro-Regular.ttf"), 13)
    roots = load_roots(ROOT / "data_meta/data_roots.json")
    train = [r for r in load_split_rows()["train"] if r["class_id"] == LOP]
    theo_bo = defaultdict(list)
    for r in sorted(train, key=lambda r: r["image_id"]):
        theo_bo[r["bo_nguon"]].append(r)
    ds = []
    print("train cũ lớp 7:", len(train), dict(Counter(r["bo_nguon"] for r in train)))
    for bo in sorted(theo_bo):
        rs = list(theo_bo[bo])
        random.Random(SEED).shuffle(rs)
        rs = sorted(rs[:MAX_MOI_BO], key=lambda r: r["image_id"])
        out = OUT / f"train_cu_{bo}.png"
        sheet(rs, [resolve_path(r, roots) for r in rs], out, f"Train cũ lớp 7 bí đỏ, bộ {bo}: {len(rs)}/{len(theo_bo[bo])} ảnh (seed {SEED})", font)
        ds += [{"sheet": out.name, "o": i + 1, "image_id": r["image_id"]} for i, r in enumerate(rs)]
        print(out.relative_to(ROOT), len(rs), "/", len(theo_bo[bo]))
    with (ROOT / "data_meta/v2_train_extra.csv").open(encoding="utf-8-sig") as f:
        ex = sorted((r for r in csv.DictReader(f) if r["trang_thai"] == "ok" and r["class_id"] == LOP),
                    key=lambda r: r["image_id"])
    out = OUT / "v2_bo_sung.png"
    sheet(ex, [ROOT / r["duong_dan"] for r in ex], out, f"Ảnh bổ sung v2 lớp 7 bí đỏ: {len(ex)} ảnh", font)
    ds += [{"sheet": out.name, "o": i + 1, "image_id": r["image_id"]} for i, r in enumerate(ex)]
    print(out.relative_to(ROOT), len(ex))
    with (OUT / "danh_sach.csv").open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["sheet", "o", "image_id"])
        w.writeheader()
        w.writerows(ds)


if __name__ == "__main__":
    main()
