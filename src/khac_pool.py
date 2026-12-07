"""Phần B2: tập ảnh train cho lớp 31 "khac" lấy từ OOS de_danh -> data_meta/khac_train.csv.

Quyết định người dùng (2026-12-07): de_danh được phép dùng làm dữ liệu TRAIN lớp "khac" kể từ B2; không dùng để đánh giá.
Các bước (không mở ảnh dev_ext / test_ext; đặc trưng ảnh ngoài lấy từ đệm runs/baseline-mnv3/cache/external.npz đã
trích trước khi chia dev/test, chỉ dùng để lọc trùng):
  1. Chỉ dòng out_of_scope.csv có trang_thai = ok và split_oos = de_danh.
  2. Loại tên (ten_chuan) có thể trùng 30 lớp: LOAI_TEN (kèm lý do) + mọi tên chứa từ khóa tiếng Anh của 30 lớp.
  3. Lấy mẫu tối đa --per_name ảnh mỗi tên (seed 42).
  4. Lọc trùng với train/val 30 lớp, oos_val, dev_ext, test_ext: sha256 giống nhau, pHash Hamming <= 6, hoặc cosine đặc
     trưng (baseline-mnv3, biến đổi val) >= 0.95. Ảnh trùng bị loại (ghi lý do vào runs/khac_pool/loai.csv).
Đầu ra: data_meta/khac_train.csv (image_id, ten_chuan, muc_gan, bo_nguon), runs/khac_pool/summary.json, loai.csv.
Chạy: python -I src/khac_pool.py
"""
import argparse
import csv
import json
import random
import sys
import time
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from data_common import OOS, load_split_rows  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "data_meta/khac_train.csv"
EXT_META = ROOT / "data_meta/external_metadata.csv"
EXT_SPLIT = ROOT / "data_meta/external_split.csv"
BASE = ROOT / "runs/baseline-mnv3"
# Từ khóa tiếng Anh của 30 lớp: tên de_danh chứa một từ khóa thì loại.
TU_KHOA_30 = ["tomato", "carrot", "potato", "onion", "garlic", "cucumber", "pumpkin", "squash", "cabbage", "broccoli",
              "cauliflower", "eggplant", "aubergine", "brinjal", "chili", "chilli", "bittergourd", "bittermelon",
              "bottlegourd", "calabash", "radish", "daikon", "waterspinach", "morningglory", "banana", "orange", "mango",
              "watermelon", "dragonfruit", "pitaya", "pineapple", "papaya", "guava", "rambutan", "jackfruit", "durian",
              "longan", "lychee", "litchi"]
# Tên không chứa từ khóa nhưng có thể là một trong 30 lớp.
LOAI_TEN = {"capsicum": "có thể gồm ớt cay (lớp 12 ớt)", "pawpaw": "một số bộ dùng 'pawpaw' cho đu đủ (lớp 24)"}
# Tên chứa từ khóa nhưng KHÔNG phải loại trong 30 lớp (khớp chuỗi con bắt nhầm).
KHONG_LOAI = {"mangosteen": "măng cụt, không phải xoài (chứa 'mango')"}
PHASH_MAX = 6
COS_MIN = 0.95


def log(msg):
    print(f"{time.strftime('%H:%M:%S')} {msg}", flush=True)


def ham_matrix(a, b):
    """Khoảng cách Hamming giữa hai mảng pHash (uint64) -> min theo b cho mỗi a, theo khối."""
    pc = np.array([bin(i).count("1") for i in range(256)], dtype=np.uint8)
    best = np.full(len(a), 64, dtype=np.int16)
    arg = np.full(len(a), -1)
    for s in range(0, len(b), 4000):
        x = a[:, None] ^ b[None, s:s + 4000]
        d = pc[x.view(np.uint8).reshape(*x.shape, 8)].sum(-1)
        j = d.argmin(1)
        m = d[np.arange(len(a)), j]
        upd = m < best
        best[upd], arg[upd] = m[upd], j[upd] + s
    return best, arg


def to_u64(hexes):
    return np.array([int(h, 16) for h in hexes], dtype=np.uint64)


def norm(f):
    f = f.astype(np.float32)
    return f / np.linalg.norm(f, axis=1, keepdims=True)


def ly_do_loai_ten(ten):
    if ten in KHONG_LOAI:
        return None
    if ten in LOAI_TEN:
        return LOAI_TEN[ten]
    k = [w for w in TU_KHOA_30 if w in ten]
    return f"tên chứa '{k[0]}'" if k else None


def main(argv=None):
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--per_name", type=int, default=40)
    ap.add_argument("--seed", type=int, default=42)
    ap.add_argument("--device", default="cpu")
    a = ap.parse_args(argv)
    outd = ROOT / "runs/khac_pool"
    outd.mkdir(parents=True, exist_ok=True)

    with OOS.open(encoding="utf-8-sig") as f:
        oos = list(csv.DictReader(f))
    dd = [r for r in oos if r["trang_thai"] == "ok" and r["split_oos"] == "de_danh"]
    ov = [r for r in oos if r["trang_thai"] == "ok" and r["split_oos"] == "oos_val"]
    ten_loai = {t: ly_do_loai_ten(t) for t in sorted({r["ten_chuan"] for r in dd})}
    ten_loai = {t: v for t, v in ten_loai.items() if v}
    log(f"de_danh {len(dd)} ảnh, {len({r['ten_chuan'] for r in dd})} tên; loại {len(ten_loai)} tên: {ten_loai}")
    by = defaultdict(list)
    for r in dd:
        if r["ten_chuan"] not in ten_loai:
            by[r["ten_chuan"]].append(r)
    rng = random.Random(a.seed)
    pool = []
    for t in sorted(by):
        rs = sorted(by[t], key=lambda r: r["image_id"])
        pool += rs if len(rs) <= a.per_name else rng.sample(rs, a.per_name)
    pool.sort(key=lambda r: r["image_id"])
    log(f"lấy mẫu {len(pool)} ảnh ({len(by)} tên, tối đa {a.per_name}/tên)")

    # Tập tham chiếu: (tên tập, ids, sha256, phash, đặc trưng từ đệm)
    sp = load_split_rows()
    with EXT_SPLIT.open(encoding="utf-8-sig") as f:
        ext_split = {r["image_id"]: r["split_ext"] for r in csv.DictReader(f)}
    with EXT_META.open(encoding="utf-8-sig") as f:
        ext = [r for r in csv.DictReader(f) if r["image_id"] in ext_split]
    refs = {"train_30_lop": (sp["train"], "train"), "val_30_lop": (sp["val"], "val"), "oos_val": (ov, "oos_val"),
            "dev_ext": ([r for r in ext if ext_split[r["image_id"]] == "dev_ext"], "external"),
            "test_ext": ([r for r in ext if ext_split[r["image_id"]] == "test_ext"], "external")}

    # Đặc trưng ảnh pool (trích bằng baseline-mnv3, biến đổi val, đệm runs/baseline-mnv3/cache/khac_pool.npz).
    import torch  # noqa: F401
    from infer_common import cached_extract, load_model, pick_device, resolve_roots
    dev = pick_device(a.device)
    model, cfg, _ = load_model(BASE, device=dev)
    roots = resolve_roots(cfg, str(ROOT / "data_meta/data_roots.json"))
    pf, _ = cached_extract(BASE, "khac_pool", pool, model, cfg, roots, dev, batch_size=64, num_workers=0, log_every=10)
    pf = norm(pf)
    ph = to_u64([r["phash"] for r in pool])
    sha = {r["sha256"]: r["image_id"] for r in pool}

    loai = {}
    for name, (rows, cache) in refs.items():
        z = np.load(BASE / "cache" / f"{cache}.npz", allow_pickle=False)
        pos = {i: k for k, i in enumerate(z["ids"])}
        idx = [pos[r["image_id"]] for r in rows]
        assert len(idx) == len(rows), name
        rf = norm(z["feats"][idx])
        cmax = np.zeros(len(pool), dtype=np.float32)
        for s in range(0, len(rf), 8000):
            cmax = np.maximum(cmax, (pf @ rf[s:s + 8000].T).max(1))
        hmin, _ = ham_matrix(ph, to_u64([r["phash"] for r in rows]))
        same = {sha[r["sha256"]] for r in rows if r["sha256"] in sha}
        n_hit = 0
        for i, r in enumerate(pool):
            why = []
            if r["image_id"] in same:
                why.append("sha256")
            if hmin[i] <= PHASH_MAX:
                why.append(f"phash {int(hmin[i])}")
            if cmax[i] >= COS_MIN:
                why.append(f"cos {cmax[i]:.3f}")
            if why:
                n_hit += 1
                loai.setdefault(r["image_id"], []).append(f"{name}: " + ", ".join(why))
        log(f"so với {name} ({len(rows)} ảnh): {n_hit} ảnh pool trùng/gần trùng")

    keep = [r for r in pool if r["image_id"] not in loai]
    with OUT.open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(["image_id", "ten_chuan", "muc_gan", "bo_nguon"])
        for r in keep:
            w.writerow([r["image_id"], r["ten_chuan"], r["muc_gan"], r["bo_nguon"]])
    with (outd / "loai.csv").open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(["image_id", "ten_chuan", "ly_do"])
        for r in pool:
            if r["image_id"] in loai:
                w.writerow([r["image_id"], r["ten_chuan"], "; ".join(loai[r["image_id"]])])
    by_ref = Counter(x.split(":")[0] for v in loai.values() for x in v)
    summ = {"de_danh": len(dd), "ten_de_danh": len({r["ten_chuan"] for r in dd}), "ten_bi_loai": ten_loai, "ten_giu_du_chua_tu_khoa": KHONG_LOAI,
            "per_name": a.per_name, "seed": a.seed, "pool": len(pool), "ten_pool": len(by),
            "loai_trung": len(loai), "loai_theo_tap": dict(by_ref), "giu": len(keep),
            "giu_gan": sum(r["muc_gan"] == "gan" for r in keep), "giu_theo_nguon": dict(Counter(r["bo_nguon"] for r in keep)),
            "nguong": {"phash_max": PHASH_MAX, "cos_min": COS_MIN, "dac_trung": "baseline-mnv3, biến đổi val"},
            "ghi_chu": "đặc trưng test_ext lấy từ đệm external.npz trích trước khi chia; không mở ảnh test_ext"}
    (outd / "summary.json").write_text(json.dumps(summ, ensure_ascii=False, indent=1), encoding="utf-8")
    log(f"giữ {len(keep)} / {len(pool)} ảnh -> {OUT}")
    print(json.dumps(summ, ensure_ascii=False))


if __name__ == "__main__":
    main()
