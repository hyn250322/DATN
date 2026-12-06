"""Tập ngoài phạm vi (out-of-scope) từ dữ liệu công khai -> data_meta/out_of_scope.csv. Không xóa file.

Nguồn: thư mục có trang_thai = out_of_scope trong kaggle_class_map.csv của các bộ đã tải, TRỪ
  - thư mục không nhãn (S9 test/<số>): có thể chứa chính 30 lớp;
  - ảnh thối của một trong 30 lớp (ghi_chu "gốc lớp N"): vẫn là loại đó, không phải ngoài phạm vi.
Các bước:
  1. băm sha256 + pHash (cùng hàm với dedupe.py); invalid nếu không mở được / cạnh ngắn < --min-side;
  2. loại ảnh trùng/gần trùng (sha256 hoặc Hamming <= --phash-max) với BẤT KỲ ảnh nào của 30 lớp
     trong images_metadata.csv (mọi trạng thái) -> trang_thai = trung_30_lop;
  3. trùng/gần trùng trong chính tập ngoài phạm vi, cùng tên chuẩn hóa -> giữ 1 ảnh/nhóm, còn lại trung_oos;
  4. mỗi tên chuẩn hóa (vd. "Apple" S6 và "apple" S9 là một tên) lấy ngẫu nhiên tối đa --cap ảnh (seed) làm
     oos_val (để chọn ngưỡng từ chối); phần ok còn lại = de_danh. oos_val KHÔNG phải tập test (test tự chụp).

Chạy: python -I src/out_of_scope.py --run-name oos-20261020
"""
import argparse
import csv
import json
import random
import re
import sys
import time
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))  # chạy được với python -I
from dedupe import DSU, LICENSE_RANK, META, hash_image, log, near_pairs
from inventory import BO, ROOT, UNLABELED, done_datasets, iter_images, load_class_map, load_sources, ref_of

OUT = ROOT / "data_meta/out_of_scope.csv"
FIELDS = ["image_id", "duong_dan", "bo_nguon", "ten_goc", "sha256", "phash", "giay_phep_khai_bao",
          "ten_chuan", "muc_gan", "rong", "cao", "trang_thai", "split_oos"]
# số nhiều -> số ít (không cắt chữ "s" tự động: tránh asparagus -> asparagu, lemongrass -> lemongras)
PLURAL = {"beans": "bean", "peas": "pea", "grapes": "grape", "dates": "date", "shallots": "shallot",
          "taroroots": "taroroot"}
# tên ngoài phạm vi gần giống một lớp trong 30 lớp (người dùng đưa, chờ duyệt: docs/oos_gan_list.md)
GAN = {"cempedak", "sugarapple", "custardapple", "chico", "sapodilla", "strawberryguava", "mandarine", "grapefruit",
       "uglifruit", "langsat", "jambul", "ridgegourd", "waxgourd", "mangosteen", "javaapple", "salak", "cherimoya",
       "hogplum"}


def oos_name(folder):
    """Tên chuẩn hóa: chữ thường, chỉ a-z, bỏ tiền tố fresh (giữ rotten), đổi số nhiều theo PLURAL."""
    s = re.sub(r"[^a-z]", "", folder.lower())
    if s.startswith("fresh") and len(s) > 5:
        s = s[5:]
    return PLURAL.get(s, s)


def bits_of(hex_list):
    v = np.array([int(h, 16) for h in hex_list], dtype=np.uint64)
    return ((v[:, None] >> np.arange(63, -1, -1, dtype=np.uint64)) & np.uint64(1)).astype(np.float32)


def near_any(query_hex, ref_hex, max_d, chunk=512):
    """-> mảng bool: ảnh query có Hamming <= max_d với ít nhất 1 ảnh ref."""
    rb = bits_of(ref_hex)
    rp = rb.sum(1)
    out = np.zeros(len(query_hex), dtype=bool)
    for s in range(0, len(query_hex), chunk):
        qb = bits_of(query_hex[s:s + chunk])
        d = qb.sum(1)[:, None] + rp[None, :] - 2 * qb @ rb.T
        out[s:s + chunk] = (d <= max_d + 0.5).any(1)
    return out


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser()
    ap.add_argument("--run-name", required=True)
    ap.add_argument("--phash-max", type=int, default=6)
    ap.add_argument("--min-side", type=int, default=100)
    ap.add_argument("--cap", type=int, default=100, help="tối đa số ảnh oos_val mỗi tên chuẩn hóa")
    ap.add_argument("--seed", type=int, default=42)
    ap.add_argument("--progress", type=int, default=2000)
    args = ap.parse_args()
    run_dir = ROOT / "runs" / args.run_name
    run_dir.mkdir(parents=True, exist_ok=True)
    (run_dir / "config.json").write_text(json.dumps(vars(args), ensure_ascii=False, indent=1), encoding="utf-8")
    fh = (run_dir / "log.txt").open("w", encoding="utf-8")
    timing = {}

    t0 = time.time()
    cmap, sources = load_class_map(), load_sources()
    items, skipped = [], Counter()
    for d in done_datasets():
        ref = ref_of(d)
        for p, cls, _ in iter_images(d):
            m = cmap.get((ref, cls))
            if not m or m["trang_thai"] != "out_of_scope":
                continue
            if cls == UNLABELED or "gốc lớp" in m["ghi_chu"]:
                skipped[f"{BO[ref]}/{cls}"] += 1
                continue
            items.append((BO[ref], ref, cls, p))
    items.sort(key=lambda x: (int(x[0][1:]), x[3].as_posix()))
    timing["1_liet_ke"] = time.time() - t0
    log(f"[1] {len(items)} ảnh ngoài phạm vi; bỏ qua {sum(skipped.values())}: {dict(skipped)}", fh)

    t0 = time.time()
    rows, seq = [], Counter()
    for k, (bo, ref, cls, p) in enumerate(items, 1):
        seq[bo] += 1
        r = {"image_id": f"OOS-{bo}-{seq[bo]:06d}", "duong_dan": p.relative_to(ROOT).as_posix(), "bo_nguon": bo,
             "ten_goc": cls, "giay_phep_khai_bao": sources[ref]["giay_phep"], "ten_chuan": oos_name(cls), "split_oos": ""}
        r["muc_gan"] = "gan" if r["ten_chuan"] in GAN else "xa"
        r.update(hash_image(p, args.min_side))
        rows.append(r)
        if k % args.progress == 0 or k == len(items):
            el = time.time() - t0
            log(f"[2] băm {k}/{len(items)} ({el:.0f}s, còn ~{el / k * (len(items) - k):.0f}s)", fh)
    timing["2_bam"] = time.time() - t0

    t0 = time.time()
    with META.open(encoding="utf-8-sig") as f:
        inscope = [r for r in csv.DictReader(f) if r["phash"]]
    in_sha = {r["sha256"] for r in inscope}
    valid = [i for i, r in enumerate(rows) if r["trang_thai"] == "ok"]
    hit = near_any([rows[i]["phash"] for i in valid], [r["phash"] for r in inscope], args.phash_max)
    for i, h in zip(valid, hit):
        if h or rows[i]["sha256"] in in_sha:
            rows[i]["trang_thai"] = "trung_30_lop"
    timing["3_so_voi_30_lop"] = time.time() - t0
    log(f"[3] trùng với 30 lớp: {sum(r['trang_thai'] == 'trung_30_lop' for r in rows)} "
        f"(so với {len(inscope)} ảnh 30 lớp, {timing['3_so_voi_30_lop']:.0f}s)", fh)

    t0 = time.time()
    by_name = defaultdict(list)
    for i, r in enumerate(rows):
        if r["trang_thai"] == "ok":
            by_name[r["ten_chuan"]].append(i)
    dsu = DSU(len(rows))
    for idx in by_name.values():
        first = {}
        for i in idx:
            s = rows[i]["sha256"]
            if s in first:
                dsu.union(first[s], i)
            first.setdefault(s, i)
        for a, b, _ in near_pairs([int(rows[i]["phash"], 16) for i in idx], args.phash_max):
            dsu.union(idx[a], idx[b])
    groups = defaultdict(list)
    for idx in by_name.values():
        for i in idx:
            groups[dsu.find(i)].append(i)
    for mem in groups.values():
        keep = min(mem, key=lambda i: (-int(rows[i]["rong"]) * int(rows[i]["cao"]),
                                       LICENSE_RANK.get(rows[i]["giay_phep_khai_bao"], 9), rows[i]["duong_dan"]))
        for i in mem:
            if i != keep:
                rows[i]["trang_thai"] = "trung_oos"
    timing["4_dedupe_noi_bo"] = time.time() - t0
    log(f"[4] trùng nội bộ ngoài phạm vi: {sum(r['trang_thai'] == 'trung_oos' for r in rows)}", fh)

    rng = random.Random(args.seed)
    for name in sorted(by_name):
        ok = sorted((i for i in by_name[name] if rows[i]["trang_thai"] == "ok"), key=lambda i: rows[i]["duong_dan"])
        pick = set(rng.sample(ok, min(args.cap, len(ok))))
        for i in ok:
            rows[i]["split_oos"] = "oos_val" if i in pick else "de_danh"

    with OUT.open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=FIELDS, extrasaction="ignore")
        w.writeheader()
        w.writerows(rows)
    st = Counter(r["trang_thai"] for r in rows)
    sp = Counter(r["split_oos"] for r in rows if r["split_oos"])
    log(f"ghi {OUT.relative_to(ROOT)}: {len(rows)} dòng; trạng thái {dict(st)}; split {dict(sp)}; "
        f"{len(by_name)} tên chuẩn hóa", fh)
    (run_dir / "timing.json").write_text(json.dumps(timing, indent=1), encoding="utf-8")
    (run_dir / "skipped.json").write_text(json.dumps(skipped, ensure_ascii=False, indent=1), encoding="utf-8")
    log(f"thời gian (s): {json.dumps({k: round(v, 1) for k, v in timing.items()})}", fh)


if __name__ == "__main__":
    main()
