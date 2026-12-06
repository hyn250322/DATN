"""Phần A: chia tập ảnh ngoài đã duyệt thành dev_ext / test_ext (mặc định 30/70).

- Chỉ dùng ảnh trang_thai != loai trong data_meta/external_metadata.csv (sau lọc trùng + danh sách duyệt).
- Chia THEO TÁC GIẢ (cột nhom, vd. "wm:<tác giả>", "inat:<login>"): mọi ảnh cùng nhom nằm cùng một phía, kể cả khi
  tác giả có ảnh ở nhiều lớp. Ảnh không rõ tác giả gom chung một nhom ("wm:không rõ").
- Phân tầng theo tu_khoa (30 lớp + từng nhóm ngoài phạm vi): mục tiêu dev = tỉ lệ × số ảnh của mỗi tu_khoa.
- Cách chia (tham lam, tất định): xếp nhóm theo cỡ giảm dần (cùng cỡ thì theo thứ tự trộn bằng seed), lần lượt cho
  vào dev nếu làm tổng độ lệch |dev - mục tiêu| trên các tu_khoa của nhóm giảm; ngược lại vào test.
- KHÔNG đọc ảnh: chỉ đọc metadata.

Ghi data_meta/external_split.csv (image_id, class_id, tu_khoa, nhom, nguon, split_ext) và runs/<run_name>/config.json,
summary.json. Chạy: python -I src/external_split.py [--ti_le_dev 0.3] [--seed 42]
"""
import argparse
import csv
import json
import random
import sys
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
META = ROOT / "data_meta/external_metadata.csv"
OUT = ROOT / "data_meta/external_split.csv"
COLS = ["image_id", "class_id", "tu_khoa", "nhom", "nguon", "split_ext"]


def chia(rows, ti_le_dev=0.3, seed=42):
    """rows: dict có image_id, tu_khoa, nhom -> {image_id: 'dev_ext' | 'test_ext'}."""
    tong = Counter(r["tu_khoa"] for r in rows)
    muc_tieu = {k: ti_le_dev * v for k, v in tong.items()}
    nhom = defaultdict(list)
    for r in rows:
        nhom[r["nhom"]].append(r)
    ten = sorted(nhom)
    random.Random(seed).shuffle(ten)
    thu_tu = {t: i for i, t in enumerate(ten)}
    ten.sort(key=lambda t: (-len(nhom[t]), thu_tu[t]))
    dev = Counter()
    out = {}
    for t in ten:
        g = Counter(r["tu_khoa"] for r in nhom[t])
        doi = sum(abs(dev[k] + n - muc_tieu[k]) - abs(dev[k] - muc_tieu[k]) for k, n in g.items())
        phia = "dev_ext" if doi < 0 else "test_ext"
        if phia == "dev_ext":
            dev.update(g)
        for r in nhom[t]:
            out[r["image_id"]] = phia
    return out


def khoa_sap(k):
    return (not k.isdigit(), int(k) if k.isdigit() else 0, k)


def main(argv=None):
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--meta", default=str(META))
    ap.add_argument("--out", default=str(OUT))
    ap.add_argument("--ti_le_dev", type=float, default=0.3)
    ap.add_argument("--seed", type=int, default=42)
    ap.add_argument("--runs_dir", default=str(ROOT / "runs"))
    ap.add_argument("--run_name", default="external_split")
    a = ap.parse_args(argv)

    with Path(a.meta).open(encoding="utf-8-sig", newline="") as f:
        rows = [r for r in csv.DictReader(f) if r["trang_thai"] != "loai"]
    sp = chia(rows, a.ti_le_dev, a.seed)

    # Kiểm: mỗi nhom chỉ một phía.
    phia_nhom = defaultdict(set)
    for r in rows:
        phia_nhom[r["nhom"]].add(sp[r["image_id"]])
    hai_phia = [t for t, s in phia_nhom.items() if len(s) > 1]
    assert not hai_phia, f"nhóm nằm cả hai phía: {hai_phia[:5]}"

    rows.sort(key=lambda r: r["image_id"])
    with Path(a.out).open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=COLS, extrasaction="ignore")
        w.writeheader()
        w.writerows({**r, "split_ext": sp[r["image_id"]]} for r in rows)

    dem = Counter((r["tu_khoa"], sp[r["image_id"]]) for r in rows)
    keys = sorted({r["tu_khoa"] for r in rows}, key=khoa_sap)
    bang = {k: {"dev_ext": dem[(k, "dev_ext")], "test_ext": dem[(k, "test_ext")]} for k in keys}
    nd = sum(v["dev_ext"] for v in bang.values())
    nt = sum(v["test_ext"] for v in bang.values())
    so_nhom = Counter(next(iter(s)) for s in phia_nhom.values())
    print(f"{len(rows)} ảnh, {len(phia_nhom)} nhóm tác giả (dev {so_nhom['dev_ext']}, test {so_nhom['test_ext']}); "
          f"dev_ext {nd} ({nd / len(rows):.1%}), test_ext {nt}; nhóm nằm hai phía: 0")
    print("tu_khoa: dev/test")
    print(", ".join(f"{k}: {v['dev_ext']}/{v['test_ext']}" for k, v in bang.items()))

    run = Path(a.runs_dir) / a.run_name
    run.mkdir(parents=True, exist_ok=True)
    (run / "config.json").write_text(json.dumps({**vars(a), "so_anh": len(rows)}, ensure_ascii=False, indent=2),
                                     encoding="utf-8")
    (run / "summary.json").write_text(json.dumps({"dev_ext": nd, "test_ext": nt, "nhom_dev": so_nhom["dev_ext"],
                                                  "nhom_test": so_nhom["test_ext"], "theo_tu_khoa": bang},
                                                 ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"ghi {a.out}, {run}")
    return bang


if __name__ == "__main__":
    main()
