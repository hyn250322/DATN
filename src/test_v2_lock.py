"""Chốt và khóa test_v2 (v2, 2026-12-08).

1. chot: từ data_meta/test_v2_metadata.csv (sau test_v2_fetch.py --buoc loc + duyệt tay data_meta/test_v2_review.txt),
   ảnh cho_duyet = ảnh đạt. Mỗi lớp giữ tối đa 15 ảnh (dư thì chọn ngẫu nhiên random.Random(42) trên danh sách sắp theo
   image_id); nhóm ngoài phạm vi giữ hết ảnh đạt. trang_thai: giu | du | loai.
2. khoa: ghi docs/test_v2_lock.md: SHA-256 từng tệp ảnh giữ + SHA-256 của danh sách "image_id,class_id,sha256" (sắp
   theo image_id, nối bằng \\n). eval_test.py --tap test_v2 kiểm lại đúng giá trị này trước khi đọc ảnh.
Chạy: python -I src/test_v2_lock.py chot | khoa | kiem
"""
import csv
import datetime
import hashlib
import random
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
META = ROOT / "data_meta/test_v2_metadata.csv"
LOCK = ROOT / "docs/test_v2_lock.md"
TOI_DA = 15


def read():
    with META.open(encoding="utf-8-sig", newline="") as f:
        r = csv.DictReader(f)
        return list(r), r.fieldnames


def write(rows, cols):
    with META.open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=cols)
        w.writeheader()
        w.writerows(rows)


def sha_file(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def danh_sach(rows):
    giu = sorted((r for r in rows if r["trang_thai"] == "giu"), key=lambda r: r["image_id"])
    return giu, "\n".join(f"{r['image_id']},{r['class_id']},{r['sha256']}" for r in giu)


def chot():
    rows, cols = read()
    for cid in sorted({r["class_id"] for r in rows}):
        dat = sorted((r for r in rows if r["class_id"] == cid and r["trang_thai"] in ("cho_duyet", "giu", "du")),
                     key=lambda r: r["image_id"])
        chon = dat if cid == "oos" or len(dat) <= TOI_DA else random.Random(42).sample(dat, TOI_DA)
        ids = {r["image_id"] for r in chon}
        for r in dat:
            r["trang_thai"] = "giu" if r["image_id"] in ids else "du"
            r["ly_do"] = "" if r["image_id"] in ids else f"vượt {TOI_DA} ảnh/lớp (seed 42)"
    write(rows, cols)
    c = Counter((r["class_id"], r["trang_thai"]) for r in rows)
    for cid in sorted({r["class_id"] for r in rows}, key=lambda x: (x == "oos", int(x) if x.isdigit() else 0)):
        print(cid, {t: c[(cid, t)] for t in ("giu", "du", "loai")})


def khoa():
    rows, _ = read()
    giu, ds = danh_sach(rows)
    for r in giu:
        assert sha_file(ROOT / r["duong_dan"]) == r["sha256"], r["image_id"]
    h = hashlib.sha256(ds.encode("utf-8")).hexdigest()
    c = Counter(r["class_id"] for r in giu)
    n_oos = c.pop("oos", 0)
    now = datetime.datetime.now().astimezone().isoformat(timespec="seconds")
    lines = ["# Khóa test_v2", "",
             f"Khóa lúc {now}, TRƯỚC khi lọc / chọn ảnh train bổ sung v2 và trước khi train v2.",
             "Chỉ `src/eval_test.py --tap test_v2 --confirm-final` được đọc ảnh test_v2; nó kiểm lại SHA-256 danh sách "
             "dưới đây trước khi mở ảnh và chạy đúng một lần cho mỗi checkpoint (data_meta/test_runs.csv).",
             "Không dùng test_v2 để train, chọn ngưỡng hay chọn model. Ảnh không được xem dự đoán của model nào trước lần "
             "chạy đó.", "",
             f"- Số ảnh: {len(giu)} ({sum(c.values())} trong phạm vi, {len(c)} lớp; {n_oos} ngoài phạm vi)",
             f"- SHA-256 danh sách (`image_id,class_id,sha256` theo image_id, nối bằng \\n): `{h}`",
             f"- Theo lớp: " + ", ".join(f"{k}: {v}" for k, v in sorted(c.items(), key=lambda x: int(x[0]))), "",
             "| image_id | class_id | khoa | nguon | giay_phep | sha256 |", "|---|---|---|---|---|---|"]
    lines += [f"| {r['image_id']} | {r['class_id']} | {r['khoa']} | {r['nguon']} | {r['giay_phep']} | {r['sha256']} |"
              for r in giu]
    LOCK.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"{len(giu)} ảnh, sha danh sách {h} -> {LOCK}")


def sha_khoa():
    for line in LOCK.read_text(encoding="utf-8").splitlines():
        if line.startswith("- SHA-256 danh sách"):
            return line.rsplit("`", 2)[-2]
    raise SystemExit(f"{LOCK}: không thấy dòng SHA-256 danh sách")


def kiem():
    """-> danh sách dòng giu nếu khớp khóa (cả SHA từng tệp); sai thì SystemExit, không trả ảnh nào."""
    rows, _ = read()
    giu, ds = danh_sach(rows)
    h = hashlib.sha256(ds.encode("utf-8")).hexdigest()
    if h != sha_khoa():
        raise SystemExit(f"test_v2 KHÔNG khớp khóa: {h} khác {sha_khoa()}")
    for r in giu:
        if sha_file(ROOT / r["duong_dan"]) != r["sha256"]:
            raise SystemExit(f"test_v2: tệp {r['image_id']} đổi nội dung so với khóa")
    return giu


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    lenh = sys.argv[1] if len(sys.argv) > 1 else ""
    if lenh == "chot":
        chot()
    elif lenh == "khoa":
        khoa()
    elif lenh == "kiem":
        print(len(kiem()), "ảnh khớp khóa")
    else:
        raise SystemExit(__doc__)


if __name__ == "__main__":
    main()
