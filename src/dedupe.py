"""Đánh dấu ảnh trùng / lỗi cho mọi ảnh thuộc 30 lớp -> data_meta/images_metadata.csv + docs/dedupe_report.md.

KHÔNG xóa hay di chuyển file nào; chỉ ghi trang_thai trong metadata.
- sha256 trên byte file -> trùng chính xác.
- pHash 64 bit (cách của imagehash: xám, resize 32x32 LANCZOS, DCT-II 2 chiều, lấy 8x8 tần số thấp,
  so với trung vị), tự cài bằng numpy + scipy -> gần trùng nếu Hamming <= --phash-max, so trong cùng lớp
  (trong cùng bộ và giữa các bộ).
- Gom nhóm bằng union-find; mỗi nhóm giữ 1 ảnh đại diện (độ phân giải lớn nhất, rồi giấy phép, rồi đường dẫn),
  còn lại trang_thai = duplicate_removed.
- Không mở được hoặc cạnh ngắn < --min-side -> invalid.

Chạy: python -I src/dedupe.py --run-name dedupe-20261020
"""
import argparse
import csv
import hashlib
import json
import sys
import time
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np
from PIL import Image
from scipy.fft import dct

sys.path.insert(0, str(Path(__file__).resolve().parent))  # chạy được với python -I
from inventory import BO, ROOT, done_datasets, iter_images, load_class_map, load_classes, load_sources, ref_of

META = ROOT / "data_meta/images_metadata.csv"
REPORT = ROOT / "docs/dedupe_report.md"
FIELDS = ["image_id", "duong_dan", "bo_nguon", "class_id", "split_goc", "sha256", "phash", "rong", "cao",
          "dung_luong", "giay_phep_khai_bao", "link_kaggle", "loai_nguon", "group_id", "dup_group", "trang_thai"]
# theo mô tả của từng bộ trên Kaggle (docs/sample_review.md, PROGRESS.md)
LOAI_NGUON = {"S4": "public", "S6": "web", "S7": "web", "S9": "khong_ro", "S12": "web"}
# giấy phép ít ràng buộc hơn được ưu tiên giữ khi độ phân giải bằng nhau
LICENSE_RANK = {"CC0-1.0": 0, "apache-2.0": 1, "CC-BY-SA-4.0": 2}
WEAK = 500
Image.MAX_IMAGE_PIXELS = None


def log(msg, fh):
    line = f"{time.strftime('%H:%M:%S')} {msg}"
    print(line, flush=True)
    fh.write(line + "\n")
    fh.flush()


def split_of(parts):
    for p in (x.lower() for x in parts):
        if p == "train":
            return "train"
        if p in ("val", "validation"):
            return "val"
        if p == "test":
            return "test"
    return "none"


def phash(im):
    g = np.asarray(im.convert("L").resize((32, 32), Image.Resampling.LANCZOS), dtype=np.float64)
    low = dct(dct(g, axis=0), axis=1)[:8, :8]
    bits = (low > np.median(low)).flatten()
    return int("".join("1" if b else "0" for b in bits), 2)


def hash_image(path, min_side):
    data = path.read_bytes()
    row = {"sha256": hashlib.sha256(data).hexdigest(), "dung_luong": len(data), "phash": "", "rong": "", "cao": ""}
    try:
        with Image.open(path) as im:
            im.seek(0)
            w, h = im.size
            im.load()
            row.update(rong=w, cao=h, phash=f"{phash(im):016x}")
        row["trang_thai"] = "invalid" if min(w, h) < min_side else "ok"
        row["_ly_do"] = f"cạnh ngắn {min(w, h)} < {min_side}" if min(w, h) < min_side else ""
    except Exception as e:
        row.update(trang_thai="invalid", _ly_do=f"không mở được: {type(e).__name__}")
    return row


class DSU:
    def __init__(self, n):
        self.p = list(range(n))

    def find(self, x):
        while self.p[x] != x:
            self.p[x] = self.p[self.p[x]]
            x = self.p[x]
        return x

    def union(self, a, b):
        a, b = self.find(a), self.find(b)
        if a != b:
            self.p[max(a, b)] = min(a, b)


def near_pairs(hashes, max_d, chunk=2000):
    """hashes: list int64-bit -> mảng (i, j, d) với i < j, Hamming d <= max_d."""
    n = len(hashes)
    if n < 2:
        return []
    bits = np.array([[(h >> (63 - k)) & 1 for k in range(64)] for h in hashes], dtype=np.float32)
    pop = bits.sum(1)
    out = []
    for s in range(0, n, chunk):
        d = pop[s:s + chunk, None] + pop[None, :] - 2 * bits[s:s + chunk] @ bits.T
        ii, jj = np.nonzero(d <= max_d + 0.5)
        ii = ii + s
        keep = jj > ii
        out += list(zip(ii[keep].tolist(), jj[keep].tolist(), d[ii[keep] - s, jj[keep]].round().astype(int).tolist()))
    return out


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser()
    ap.add_argument("--run-name", required=True)
    ap.add_argument("--phash-max", type=int, default=6)
    ap.add_argument("--min-side", type=int, default=100)
    ap.add_argument("--progress", type=int, default=2000)
    args = ap.parse_args()

    run_dir = ROOT / "runs" / args.run_name
    run_dir.mkdir(parents=True, exist_ok=True)
    (run_dir / "config.json").write_text(json.dumps(vars(args), ensure_ascii=False, indent=1), encoding="utf-8")
    fh = (run_dir / "log.txt").open("w", encoding="utf-8")
    timing = {}

    # 1. liệt kê ảnh thuộc 30 lớp
    t0 = time.time()
    classes, cmap, sources = load_classes(), load_class_map(), load_sources()
    items = []
    for d in done_datasets():
        ref = ref_of(d)
        for p, cls, _ in iter_images(d):
            m = cmap.get((ref, cls))
            if m and m["trang_thai"] == "chac_chan" and m["class_id"]:
                items.append((BO[ref], ref, m["class_id"], p))
    items.sort(key=lambda x: (int(x[0][1:]), x[3].as_posix()))
    timing["1_liet_ke"] = time.time() - t0
    log(f"[1] liệt kê: {len(items)} ảnh thuộc 30 lớp ({timing['1_liet_ke']:.1f}s)", fh)

    # 2. băm từng ảnh
    t0 = time.time()
    rows, seq = [], Counter()
    for k, (bo, ref, cid, p) in enumerate(items, 1):
        seq[bo] += 1
        rel = p.relative_to(ROOT)
        r = {"image_id": f"{bo}-{seq[bo]:06d}", "duong_dan": rel.as_posix(), "bo_nguon": bo, "class_id": cid,
             "split_goc": split_of(p.relative_to(ROOT / "data/raw/kaggle" / ref.replace("/", "__", 1)).parts[:-1]),
             "giay_phep_khai_bao": sources[ref]["giay_phep"], "link_kaggle": f"https://www.kaggle.com/datasets/{ref}",
             "loai_nguon": LOAI_NGUON[bo], "group_id": "", "dup_group": ""}
        r.update(hash_image(p, args.min_side))
        rows.append(r)
        if k % args.progress == 0 or k == len(items):
            el = time.time() - t0
            log(f"[2] băm {k}/{len(items)} ({el:.0f}s, còn ~{el / k * (len(items) - k):.0f}s)", fh)
    timing["2_bam"] = time.time() - t0

    # 3. tìm trùng trong từng lớp
    t0 = time.time()
    dsu = DSU(len(rows))
    edges = []  # (i, j, loại, d)
    by_class = defaultdict(list)
    for i, r in enumerate(rows):
        if r["trang_thai"] != "invalid":
            by_class[r["class_id"]].append(i)
    sha_seen = defaultdict(list)
    for i, r in enumerate(rows):
        sha_seen[r["sha256"]].append(i)
    for cid in sorted(by_class, key=int):
        idx = by_class[cid]
        first = {}
        for i in idx:
            s = rows[i]["sha256"]
            if s in first:
                edges.append((first[s], i, "sha256", 0))
                dsu.union(first[s], i)
            else:
                first[s] = i
        for a, b, dist in near_pairs([int(rows[i]["phash"], 16) for i in idx], args.phash_max):
            i, j = idx[a], idx[b]
            if rows[i]["sha256"] != rows[j]["sha256"]:
                edges.append((i, j, "phash", dist))
            dsu.union(i, j)
        log(f"[3] lớp {cid} {classes[cid]}: {len(idx)} ảnh, tổng cạnh trùng tới giờ {len(edges)}", fh)
    timing["3_so_trung"] = time.time() - t0

    # 4. gán dup_group + chọn ảnh đại diện
    t0 = time.time()
    groups = defaultdict(list)
    for i in range(len(rows)):
        if rows[i]["trang_thai"] != "invalid":
            groups[dsu.find(i)].append(i)
    gid = 0
    for root in sorted(groups):
        mem = groups[root]
        if len(mem) < 2:
            continue
        gid += 1
        order = sorted(mem, key=lambda i: (-int(rows[i]["rong"]) * int(rows[i]["cao"]),
                                           LICENSE_RANK.get(rows[i]["giay_phep_khai_bao"], 9), rows[i]["duong_dan"]))
        keep = order[0]
        # phương án so sánh (chỉ báo cáo, không ghi vào trang_thai): không bắc cầu — chỉ bỏ ảnh
        # nằm trong ngưỡng của một ảnh đã giữ
        kept = []
        for i in order:
            h = int(rows[i]["phash"], 16)
            if not any(rows[i]["sha256"] == rows[k]["sha256"] or bin(h ^ int(rows[k]["phash"], 16)).count("1")
                       <= args.phash_max for k in kept):
                kept.append(i)
        hk = int(rows[keep]["phash"], 16)
        for i in mem:
            rows[i]["dup_group"] = f"D{gid:05d}"
            rows[i]["_d_rep"] = bin(int(rows[i]["phash"], 16) ^ hk).count("1")
            if i != keep:
                rows[i]["trang_thai"] = "duplicate_removed"
        for i in kept:
            rows[i]["_giu_khong_bac_cau"] = True
    timing["4_gan_nhom"] = time.time() - t0

    with META.open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=FIELDS, extrasaction="ignore")
        w.writeheader()
        w.writerows(rows)
    log(f"[4] {gid} nhóm trùng; ghi {META.relative_to(ROOT)} ({len(rows)} dòng)", fh)

    write_report(rows, edges, groups, sha_seen, classes, args, timing)
    (run_dir / "timing.json").write_text(json.dumps(timing, indent=1), encoding="utf-8")
    log(f"xong. thời gian (s): {json.dumps({k: round(v, 1) for k, v in timing.items()})}", fh)


def write_report(rows, edges, groups, sha_seen, classes, args, timing):
    bos = sorted({r["bo_nguon"] for r in rows}, key=lambda b: int(b[1:]))
    before = defaultdict(Counter)
    after = defaultdict(Counter)
    alt = Counter()  # số ảnh còn lại nếu không bắc cầu
    status = Counter(r["trang_thai"] for r in rows)
    for r in rows:
        before[r["class_id"]][r["bo_nguon"]] += 1
        if r["trang_thai"] == "ok":
            after[r["class_id"]][r["bo_nguon"]] += 1
        if r["trang_thai"] != "invalid" and (not r["dup_group"] or r.get("_giu_khong_bac_cau")):
            alt[r["class_id"]] += 1

    L = ["# Báo cáo loại ảnh trùng (Việc 3)", "",
         f"Sinh bởi `python -I src/dedupe.py --run-name {args.run_name}` (log/thời gian ở runs/{args.run_name}/). "
         "Không xóa file nào; chỉ ghi trang_thai trong data_meta/images_metadata.csv.", "",
         f"Tham số: pHash 64 bit, gần trùng nếu Hamming ≤ {args.phash_max} (chỉ so trong cùng lớp); "
         f"invalid nếu không mở được hoặc cạnh ngắn < {args.min_side} px. "
         "Nhóm trùng gom bắc cầu (A~B, B~C → một nhóm); giữ 1 ảnh/nhóm.", "",
         f"Tổng: {len(rows)} ảnh; ok {status['ok']}; duplicate_removed {status['duplicate_removed']}; invalid {status['invalid']}.", ""]

    L += ["## 1. Số ảnh trước → sau dedupe theo lớp × bộ", "",
          "Cột \"Sau (không bắc cầu)\" chỉ để so sánh: giữ mọi ảnh không nằm trong ngưỡng của một ảnh đã giữ "
          "(không ghi vào metadata).", "",
          "| class_id | Tên | " + " | ".join(bos) + " | Tổng trước | Tổng sau | Giảm | < 500 sau | Sau (không bắc cầu) |",
          "|---|---|" + "---|" * (len(bos) + 5)]
    weak = []
    for cid in sorted(classes, key=int):
        b, a = before[cid], after[cid]
        tb, ta = sum(b.values()), sum(a.values())
        cells = " | ".join(f"{b[x]} → {a[x]}" if b[x] else "0" for x in bos)
        pct = f"{(tb - ta) / tb:.0%}" if tb else "-"
        L.append(f"| {cid} | {classes[cid]} | {cells} | {tb} | {ta} | {pct} | {'**YẾU**' if ta < WEAK else ''} | {alt[cid]} |")
        if ta < WEAK:
            weak.append((cid, ta, a))
    L.append("")

    # cặp trùng giữa các bộ
    cross = Counter()
    cross_d = defaultdict(Counter)
    for i, j, kind, d in edges:
        bi, bj = rows[i]["bo_nguon"], rows[j]["bo_nguon"]
        if bi != bj:
            key = "–".join(sorted((bi, bj), key=lambda b: int(b[1:])))
            cross[key] += 1
            cross_d[key][d] += 1
    L += ["## 2. Cặp trùng giữa các bộ", "",
          "Đếm cạnh trực tiếp (cặp ảnh có cùng sha256 hoặc Hamming ≤ ngưỡng), cùng lớp, khác bộ.", "",
          "| Cặp bộ | Số cặp | Theo khoảng cách Hamming (d: số cặp) |", "|---|---|---|"]
    for key in sorted(cross, key=lambda k: -cross[k]):
        L.append(f"| {key} | {cross[key]} | " + ", ".join(f"{d}: {n}" for d, n in sorted(cross_d[key].items())) + " |")
    if not cross:
        L.append("| (không có) | 0 | |")
    L.append("")
    # S4–S6 chi tiết theo lớp: số ảnh S6 có ít nhất 1 ảnh S4 trùng
    s46 = defaultdict(set)
    for i, j, _, _ in edges:
        pair = {rows[i]["bo_nguon"], rows[j]["bo_nguon"]}
        if pair == {"S4", "S6"}:
            s6 = i if rows[i]["bo_nguon"] == "S6" else j
            s46[rows[s6]["class_id"]].add(s6)
    L += ["### S4–S6 theo lớp", "", "| class_id | Tên | Ảnh S6 trùng ≥1 ảnh S4 | Tổng ảnh S6 của lớp | Tỉ lệ |", "|---|---|---|---|---|"]
    for cid in sorted(s46, key=int):
        n6 = before[cid]["S6"]
        L.append(f"| {cid} | {classes[cid]} | {len(s46[cid])} | {n6} | {len(s46[cid]) / n6:.0%} |")
    if not s46:
        L.append("| (không có) | | 0 | | |")
    L.append("")

    # rò rỉ giữa split gốc trong cùng bộ
    leak = defaultdict(Counter)
    leak_groups = Counter()
    for mem in groups.values():
        if len(mem) < 2:
            continue
        for bo in {rows[i]["bo_nguon"] for i in mem}:
            sp = [rows[i]["split_goc"] for i in mem if rows[i]["bo_nguon"] == bo]
            if "train" in sp and any(s in ("val", "test") for s in sp):
                leak_groups[bo] += 1
                for s in sp:
                    if s in ("val", "test"):
                        leak[bo][s] += 1
    split_tot = defaultdict(Counter)
    for r in rows:
        split_tot[r["bo_nguon"]][r["split_goc"]] += 1
    L += ["## 3. Rò rỉ giữa train gốc và val/test gốc trong cùng bộ", "",
          "Số ảnh val/test gốc nằm chung nhóm trùng với ít nhất 1 ảnh train gốc của cùng bộ.", "",
          "| Bộ | Split gốc có trong bộ | Nhóm rò rỉ | Ảnh val gốc bị rò | Ảnh test gốc bị rò |", "|---|---|---|---|---|"]
    for bo in bos:
        spl = ", ".join(f"{k}: {v}" for k, v in sorted(split_tot[bo].items()))
        L.append(f"| {bo} | {spl} | {leak_groups[bo]} | {leak[bo]['val']} ({leak[bo]['val'] / max(split_tot[bo]['val'], 1):.0%}) | "
                 f"{leak[bo]['test']} ({leak[bo]['test'] / max(split_tot[bo]['test'], 1):.0%}) |")
    L.append("")

    # trùng chính xác khác lớp (mâu thuẫn nhãn) - chỉ báo, không đánh dấu
    conflict = [v for v in sha_seen.values() if len({rows[i]["class_id"] for i in v}) > 1]
    L += ["## 4. Cùng sha256 nhưng khác lớp (mâu thuẫn nhãn, chỉ báo)", "", f"Số nhóm: {len(conflict)}.", ""]
    for v in conflict[:20]:
        L.append("- " + "; ".join(f"{rows[i]['image_id']} (lớp {rows[i]['class_id']}, {rows[i]['duong_dan']})" for i in v))
    L.append("")

    # cỡ nhóm, ảnh invalid
    sizes = Counter(len(m) for m in groups.values() if len(m) > 1)
    inv = Counter(r.get("_ly_do", "").split(":")[0].split(" <")[0] for r in rows if r["trang_thai"] == "invalid")
    inv_bo = Counter((r["bo_nguon"], r["class_id"]) for r in rows if r["trang_thai"] == "invalid")
    L += ["## 5. Nhóm trùng và ảnh invalid", "",
          f"Số nhóm trùng: {sum(sizes.values())}. Phân bố cỡ nhóm (cỡ: số nhóm): "
          + ", ".join(f"{k}: {v}" for k, v in sorted(sizes.items())) + ".", "",
          f"Nhóm có ảnh cách ảnh đại diện > {args.phash_max} (do bắc cầu): "
          f"{sum(1 for m in groups.values() if len(m) > 1 and max(rows[i]['_d_rep'] for i in m) > args.phash_max)}; "
          f"số ảnh như vậy: {sum(1 for r in rows if r.get('_d_rep', 0) > args.phash_max)}. "
          "Kiểm tra bằng mắt: nhóm lớn nhất (263 ảnh cà chua S6) là một quả cà chua chụp xoay nhiều góc; "
          "nhóm 160 ảnh cà rốt S4–S12 là ảnh chụp liên tiếp cùng cảnh, cùng tay cầm.", "",
          f"Ảnh invalid: {status['invalid']} (" + ", ".join(f"{k}: {v}" for k, v in inv.items()) + ").", ""]
    if inv_bo:
        L.append("Invalid theo bộ, lớp: " + ", ".join(f"{b}/lớp {c}: {n}" for (b, c), n in sorted(inv_bo.items())) + ".")
        L.append("")

    L += ["## 6. Lớp yếu (< 500 ảnh sau dedupe)", "", "| class_id | Tên | Sau dedupe | Theo bộ |", "|---|---|---|---|"]
    for cid, ta, a in weak:
        L.append(f"| {cid} | {classes[cid]} | {ta} | " + ", ".join(f"{b}: {n}" for b, n in sorted(a.items())) + " |")
    if not weak:
        L.append("| (không có) | | | |")
    L += ["", "## 7. Thời gian chạy", "", "| Bước | Giây |", "|---|---|"]
    L += [f"| {k} | {v:.1f} |" for k, v in timing.items()]
    REPORT.write_text("\n".join(L) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
