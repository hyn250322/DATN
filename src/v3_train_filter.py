"""v3: lọc ứng viên ảnh TRAIN bổ sung (data/raw/v3_extra/ung_vien_*.csv) -> data_meta/v3_train_extra.csv + bảng ảnh,
rồi gộp tập bổ sung dùng để train v3 -> data_meta/v3_train_tong.csv.

Giống v2_train_filter.py (dùng lại clip_diem, bang, đọc duyệt tay), khác:
  - Trùng pHash / sha thêm kho data_meta/v2_train_extra.csv (mọi ứng viên v2); cosine thêm đệm ứng viên v2
    (runs/baseline-mnv3/cache/v2_extra_ung_vien.npz). Kho đánh giá như v2: dev_ext/test_ext (external), test_v2, val,
    oos_val; kho train: train, de_danh, khac_pool.
  - Prompt CLIP lớp 7 thêm "butternut squash", "kabocha squash"; lớp 29 thêm "longan fruits"; thêm nhãn âm
    "orange Halloween pumpkins" (lớp 7: không thêm bí ngô cam Halloween, v3_log mục 0).
  - Trần: lớp 7 tối đa 120, lớp khác tối đa 100 (seed 42, xoay vòng theo khoa như v2).
  - Gộp: v3_train_tong.csv = v2_train_extra.csv (ok) TRỪ 4 ảnh nhiễu + v3_train_extra.csv (ok).
Chạy: python -I src/v3_train_filter.py [--chi_clip]
"""
import argparse
import csv
import json
import random
import sys
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import v2_train_filter as v2f  # noqa: E402
from dedupe import DSU  # noqa: E402
from external_dedupe import bits_of, cos_max, doc_duyet, hamming_min, norm  # noqa: E402
from test_v2_fetch import ten_chuan  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "data/raw/v3_extra"
OUT = ROOT / "data_meta/v3_train_extra.csv"
TONG = ROOT / "data_meta/v3_train_tong.csv"
DUYET = ROOT / "data_meta/v3_train_review.txt"
REVIEW = ROOT / "runs/v3_data/review"
PH_MAX, COS_MIN = v2f.PH_MAX, v2f.COS_MIN
TRAN = {"7": 120}
TRAN_KHAC = 100
NHIEU_V2 = {"V2W-07-0165", "V2I-07-0186", "V2W-07-0008", "V2W-07-0155"}  # người dùng, 2026-12-09

v2f.CLIP_IMG = ROOT / "runs/v3_data/clip_img.npz"
v2f.TEN_EN = {**v2f.TEN_EN, "7": ["pumpkins", "a squash pumpkin", "butternut squash", "kabocha squash"],
              "29": ["longans", "longan fruits"]}
v2f.AM = {**v2f.AM, "halloween": ("orange Halloween pumpkins", set())}


def doc_ung_vien():
    rows = []
    for p in sorted(SRC.glob("ung_vien_*.csv")):
        rows += v2f.read(p)
    return sorted(rows, key=lambda r: (int(r["class_id"]), r["image_id"]))


def dac_trung(rows, device="cpu"):
    import torch
    from infer_common import cached_extract, load_model, pick_device
    torch.set_num_threads(1)
    run = ROOT / "runs/baseline-mnv3"
    dev = pick_device(device)
    model, cfg, _ = load_model(run, device=dev)
    roots = {"V3": {"prefix": "data/raw/v3_extra", "root": "data/raw/v3_extra"}}
    rr = [{"image_id": r["image_id"], "bo_nguon": "V3", "duong_dan": r["duong_dan"]} for r in rows]
    return norm(cached_extract(run, "v3_extra_ung_vien", rr, model, cfg, roots, dev, batch_size=32, num_workers=0)[0])


def loc_tu_dong(rows, clip_min):
    ly = defaultdict(list)
    cam = v2f.tac_gia_cam()
    for r in rows:
        ten = {ten_chuan(r["tac_gia"]), ten_chuan(r["nhom"].split(":", 1)[-1])} - {""}
        if ten & cam:
            ly[r["image_id"]].append("tac_gia_trong_tap_danh_gia")
    ref = []
    for p in ("images_metadata.csv", "out_of_scope.csv", "external_metadata.csv", "test_v2_metadata.csv",
              "v2_train_extra.csv"):
        ref += [(r["image_id"], r["sha256"], r["phash"]) for r in v2f.read(ROOT / "data_meta" / p) if r.get("phash")]
    ref_sha = {s: i for i, s, _ in ref}
    for r in rows:
        if r["sha256"] in ref_sha:
            ly[r["image_id"]].append(f"sha_trung:{ref_sha[r['sha256']]}")
    qb = bits_of([r["phash"] for r in rows])
    hd, hi = hamming_min(qb, bits_of([p for _, _, p in ref]))
    for r, d, i in zip(rows, hd, hi):
        if d <= PH_MAX:
            ly[r["image_id"]].append(f"phash:{ref[i][0]} d={d}")
    print(f"pHash/sha: kho {len(ref)} ảnh; gần trùng {int((hd <= PH_MAX).sum())}", flush=True)
    ef = dac_trung(rows)
    cache = ROOT / "runs/baseline-mnv3/cache"
    for name in ("train", "val", "oos_val", "de_danh", "khac_pool", "external", "test_v2_ung_vien",
                 "v2_extra_ung_vien"):
        z = np.load(cache / f"{name}.npz", allow_pickle=False)
        c, i = cos_max(ef, norm(z["feats"]))
        for r, cc, ii in zip(rows, c, i):
            if cc >= COS_MIN:
                ly[r["image_id"]].append(f"cos_{name}:{z['ids'][ii]} {cc:.3f}")
        print(f"cosine với {name} ({len(z['ids'])}): {int((c >= COS_MIN).sum())} ảnh >= {COS_MIN}", flush=True)
    n = len(rows)
    dsu = DSU(n)
    pq = qb.sum(1)
    d = pq[:, None] + pq[None, :] - 2 * qb @ qb.T
    pairs = {(i, j) for i, j in zip(*np.nonzero(np.rint(d) <= PH_MAX)) if i < j}
    pairs |= {(i, j) for i, j in zip(*np.nonzero(ef @ ef.T >= COS_MIN)) if i < j}
    for i, j in pairs:
        dsu.union(int(i), int(j))
    cum = defaultdict(list)
    for k in range(n):
        cum[dsu.find(k)].append(k)
    for ks in cum.values():
        ks.sort(key=lambda k: rows[k]["image_id"])
        for k in ks[1:]:
            ly[rows[k]["image_id"]].append(f"trung_noi_bo:{rows[ks[0]]['image_id']}")
    p, nhan = v2f.clip_diem(rows)
    for r, pr in zip(rows, p):
        cid = r["class_id"]
        hop = np.array([k == cid or (k in v2f.AM and cid not in v2f.AM[k][1]) or (k not in v2f.AM) for k in nhan])
        pr = np.where(hop, pr, 0.0)
        pr = pr / pr.sum()
        gop = defaultdict(float)
        for k, v in zip(nhan, pr):
            gop[k] += float(v)
        top = max(gop, key=gop.get)
        r["diem_clip"] = f"{gop[cid]:.4f}"
        r["clip_top"] = top
        if top != cid or gop[cid] < clip_min:
            ly[r["image_id"]].append(f"clip:{top} {gop[top]:.2f} (lớp {gop[cid]:.2f})")
    return ly


def chot(rows, ly, tay, seed=42):
    for r in rows:
        if ly.get(r["image_id"]):
            r["trang_thai"], r["ly_do"] = "loai", "tu_dong: " + "; ".join(ly[r["image_id"]])
        elif r["image_id"] in tay:
            r["trang_thai"], r["ly_do"] = "loai", f"duyet: {tay[r['image_id']]}"
        else:
            r["trang_thai"], r["ly_do"] = "ok", ""
    for cid in {r["class_id"] for r in rows}:
        tran = TRAN.get(cid, TRAN_KHAC)
        ok = [r for r in rows if r["class_id"] == cid and r["trang_thai"] == "ok"]
        if len(ok) <= tran:
            continue
        tu_dong_ok = [r for r in rows if r["class_id"] == cid and not ly.get(r["image_id"])]
        theo = defaultdict(list)
        for r in sorted(tu_dong_ok, key=lambda r: r["image_id"]):
            theo[r["khoa"]].append(r)
        rng = random.Random(seed)
        for k in sorted(theo):
            rng.shuffle(theo[k])
            theo[k] = [r for r in theo[k] if r["trang_thai"] == "ok"]
        giu = []
        while len(giu) < tran:
            for k in sorted(theo):
                if theo[k] and len(giu) < tran:
                    giu.append(theo[k].pop())
        giu_id = {r["image_id"] for r in giu}
        for r in ok:
            if r["image_id"] not in giu_id:
                r["trang_thai"], r["ly_do"] = "du", f"vượt trần {tran}/lớp (seed {seed})"


def gop(rows):
    v2 = [r for r in v2f.read(ROOT / "data_meta/v2_train_extra.csv") if r["trang_thai"] == "ok"]
    assert NHIEU_V2 <= {r["image_id"] for r in v2}, "ảnh nhiễu không có trong v2 ok"
    tong = [r for r in v2 if r["image_id"] not in NHIEU_V2] + [r for r in rows if r["trang_thai"] == "ok"]
    with TONG.open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=v2f.COLS, extrasaction="ignore")
        w.writeheader()
        w.writerows(tong)
    return len(v2), len(tong)


def main(argv=None):
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--clip_min", type=float, default=0.30)
    ap.add_argument("--khong_bang", action="store_true")
    ap.add_argument("--chi_clip", action="store_true")
    a = ap.parse_args(argv)
    rows = doc_ung_vien()
    print(f"{len(rows)} ứng viên", flush=True)
    if a.chi_clip:
        v2f.clip_diem(rows)
        return
    ly = loc_tu_dong(rows, a.clip_min)
    tay = doc_duyet(DUYET, {r["image_id"] for r in rows}) if DUYET.exists() else {}
    chot(rows, ly, tay)
    with OUT.open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=v2f.COLS, extrasaction="ignore")
        w.writeheader()
        w.writerows(rows)
    if not a.khong_bang:
        v2f.bang(rows, REVIEW)
    dem = Counter((r["class_id"], r["trang_thai"]) for r in rows)
    tom = {}
    for cid in sorted({r["class_id"] for r in rows}, key=int):
        tom[cid] = {t: dem[(cid, t)] for t in ("ok", "loai", "du")}
        print(f"{cid}\t" + "\t".join(f"{t} {dem[(cid, t)]}" for t in ("ok", "loai", "du")))
    n2, nt = gop(rows)
    (ROOT / "runs/v3_data").mkdir(parents=True, exist_ok=True)
    (ROOT / "runs/v3_data/tom_tat.json").write_text(json.dumps(tom, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"v3 ok {sum(r['trang_thai'] == 'ok' for r in rows)} / {len(rows)} -> {OUT}")
    print(f"gộp: v2 ok {n2} - {len(NHIEU_V2)} nhiễu + v3 ok -> {nt} dòng -> {TONG}")


if __name__ == "__main__":
    main()
