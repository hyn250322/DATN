"""Phần A: lọc trùng / gần trùng cho tập ảnh ngoài (data_meta/external_metadata.csv) và làm bảng ảnh để người dùng duyệt.

Ảnh ngoài bị đánh dấu trang_thai=loai (KHÔNG xóa tệp, chỉ ghi ly_do) khi:
  1. trùng sha256 với ảnh train/val/oos (images_metadata.csv, out_of_scope.csv) hoặc với ảnh ngoài khác;
  2. pHash Hamming <= 6 với bất kỳ ảnh nào trong images_metadata.csv / out_of_scope.csv (mọi split, đủ 126 nghìn ảnh);
  3. cosine đặc trưng >= 0.95 với ảnh train/val/oos_val đã trích đệm của model nền (runs/<run>/cache/*.npz);
  4. gần trùng giữa các ảnh ngoài (pHash <= 6 hoặc cosine >= 0.95): giữ ảnh có image_id nhỏ nhất của mỗi cụm;
  5. cạnh ngắn < 224 (external_fetch.py đã lọc, kiểm lại).
Người dùng duyệt bảng ảnh rồi ghi ảnh cần loại vào data_meta/external_review.txt, mỗi dòng "<image_id> <lý do>"
(dòng trống, dòng bắt đầu bằng # bỏ qua). Các ảnh đó -> trang_thai=loai, ly_do="duyet: <lý do>". Chạy lại bao nhiêu lần cũng được.

Đặc trưng ảnh ngoài: cùng model + biến đổi val (infer_common.extract), lưu đệm runs/<run>/cache/external.npz.
Bảng ảnh: runs/external_review/<tu_khoa>.jpg (ô đỏ = bị loại, kèm lý do ngắn); runs/ nằm trong .gitignore.

Chạy (sau khi external_fetch.py xong; không chạy song song vì cùng ghi external_metadata.csv):
  python -I src/external_dedupe.py [--run runs/baseline-mnv3] [--dry]
"""
import argparse
import csv
import math
import sys
import time
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, str(Path(__file__).resolve().parent))
from dedupe import DSU  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
META = ROOT / "data_meta/external_metadata.csv"
REVIEW = ROOT / "runs/external_review"
DUYET = ROOT / "data_meta/external_review.txt"
PH_MAX = 6
COS_MIN = 0.95
MIN_SIDE = 224


def read_csv(p):
    with Path(p).open(encoding="utf-8-sig", newline="") as f:
        r = csv.DictReader(f)
        return list(r), r.fieldnames


def bits_of(hexes):
    """['bf14c069979178e6', ...] -> ma trận 0/1 float32 [N, 64]."""
    v = np.array([int(h, 16) for h in hexes], dtype=np.uint64)
    return ((v[:, None] >> np.arange(63, -1, -1, dtype=np.uint64)) & np.uint64(1)).astype(np.float32)


def hamming_min(qb, rb, chunk=256):
    """Mỗi dòng của qb: (khoảng cách Hamming nhỏ nhất tới rb, chỉ số)."""
    pq, pr = qb.sum(1), rb.sum(1)
    best_d = np.full(len(qb), 99, dtype=np.int32)
    best_i = np.full(len(qb), -1, dtype=np.int64)
    for s in range(0, len(qb), chunk):
        d = pq[s:s + chunk, None] + pr[None, :] - 2 * qb[s:s + chunk] @ rb.T
        best_i[s:s + chunk] = d.argmin(1)
        best_d[s:s + chunk] = np.rint(d[np.arange(len(d)), best_i[s:s + chunk]]).astype(np.int32)
    return best_d, best_i


def cos_max(qf, rf, chunk=256):
    best_c = np.full(len(qf), -1.0, dtype=np.float32)
    best_i = np.full(len(qf), -1, dtype=np.int64)
    for s in range(0, len(qf), chunk):
        c = qf[s:s + chunk] @ rf.T
        best_i[s:s + chunk] = c.argmax(1)
        best_c[s:s + chunk] = c[np.arange(len(c)), best_i[s:s + chunk]]
    return best_c, best_i


def norm(f):
    f = f.astype(np.float32)
    return f / np.maximum(np.linalg.norm(f, axis=1, keepdims=True), 1e-12)


def ext_features(rows, run, device_name):
    """Trích đặc trưng ảnh ngoài bằng model nền (đệm theo danh sách image_id)."""
    from infer_common import cached_extract, load_model, pick_device
    dev = pick_device(device_name)
    model, cfg, _ = load_model(run, device=dev)
    roots = {"EXT": {"prefix": "data/raw/external", "root": "data/raw/external"}}
    rr = [{"image_id": r["image_id"], "bo_nguon": "EXT", "duong_dan": r["duong_dan"]} for r in rows]
    feats, _ = cached_extract(run, "external", rr, model, cfg, roots, dev, batch_size=32, num_workers=0, log_every=5)
    return norm(feats)


def contact_sheets(rows, out_dir, cell=200, cols=6):
    out_dir.mkdir(parents=True, exist_ok=True)
    try:
        font = ImageFont.truetype("arial.ttf", 13)
    except OSError:
        font = ImageFont.load_default()
    by = defaultdict(list)
    for r in rows:
        by[r["tu_khoa"]].append(r)
    for key, rs in sorted(by.items()):
        rs.sort(key=lambda r: r["image_id"])
        n_rows = math.ceil(len(rs) / cols)
        sheet = Image.new("RGB", (cols * cell, n_rows * (cell + 34) + 30), "white")
        d = ImageDraw.Draw(sheet)
        ok = sum(r["trang_thai"] != "loai" for r in rs)
        d.text((6, 6), f"{key}: {ok} giữ / {len(rs)} ảnh (ô đỏ = loại)", fill="black", font=font)
        for k, r in enumerate(rs):
            x, y = (k % cols) * cell, 30 + (k // cols) * (cell + 34)
            try:
                with Image.open(ROOT / r["duong_dan"]) as im:
                    im = im.convert("RGB")
                    im.thumbnail((cell - 8, cell - 8))
                    sheet.paste(im, (x + 4 + (cell - 8 - im.width) // 2, y + 4 + (cell - 8 - im.height) // 2))
            except OSError:
                d.text((x + 10, y + 80), "không mở được", fill="red", font=font)
            loai = r["trang_thai"] == "loai"
            d.rectangle([x + 1, y + 1, x + cell - 2, y + cell - 2], outline="red" if loai else "#2e7d32", width=4 if loai else 1)
            d.text((x + 4, y + cell + 1), f"{r['image_id']} {r['giay_phep']}", fill="black", font=font)
            d.text((x + 4, y + cell + 16), (r["ly_do"] or r["tac_gia"])[:30], fill="red" if loai else "#555", font=font)
        sheet.save(out_dir / f"{key}.jpg", quality=85)


def doc_duyet(path, ids):
    """data_meta/external_review.txt -> {image_id: lý do}. image_id lạ thì báo lỗi (gõ nhầm)."""
    p = Path(path)
    if not p.exists():
        return {}
    out = {}
    for k, line in enumerate(p.read_text(encoding="utf-8-sig").splitlines(), 1):
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        iid, _, lydo = line.partition(" ")
        if iid not in ids:
            raise SystemExit(f"{p.name} dòng {k}: không có image_id {iid!r}")
        out[iid] = lydo.strip() or "người dùng loại"
    return out


def main(argv=None):
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--run", default=str(ROOT / "runs/baseline-mnv3"))
    ap.add_argument("--meta", default=str(META))
    ap.add_argument("--images", default=str(ROOT / "data_meta/images_metadata.csv"))
    ap.add_argument("--oos", default=str(ROOT / "data_meta/out_of_scope.csv"))
    ap.add_argument("--review", default=str(REVIEW))
    ap.add_argument("--duyet", default=str(DUYET))
    ap.add_argument("--device", default="auto")
    ap.add_argument("--no_feat", action="store_true", help="bỏ bước cosine (chỉ để thử nhanh)")
    ap.add_argument("--dry", action="store_true", help="không ghi lại external_metadata.csv")
    ap.add_argument("--khong_bang", action="store_true", help="không vẽ bảng ảnh (chỉ áp lọc trùng + danh sách duyệt)")
    ap.add_argument("--bang", nargs="*", default=[],
                    help="bảng ảnh riêng TEN:ID_DAU:ID_CUOI (vd. 15b:EXT-15-0046:EXT-15-0099) -> runs/external_review/bo_sung/TEN.jpg")
    ap.add_argument("--bo_sung", action="store_true",
                    help="thêm bảng ảnh riêng cho ảnh iNaturalist bổ sung: runs/external_review/bo_sung/<tu_khoa>.jpg")
    a = ap.parse_args(argv)
    t0 = time.time()

    rows, cols = read_csv(a.meta)
    tay = doc_duyet(a.duyet, {r["image_id"] for r in rows})
    for r in rows:  # tính lại từ đầu mỗi lần
        r["trang_thai"], r["ly_do"] = "cho_duyet", ""
    ly_do = defaultdict(list)

    # 1-2. Kho tham chiếu: toàn bộ ảnh huấn luyện/kiểm định và ảnh ngoài phạm vi đã có.
    img, _ = read_csv(a.images)
    oos, _ = read_csv(a.oos)
    ref = [(r["image_id"], r["sha256"], r["phash"]) for r in img + oos if r["phash"]]
    ref_sha = {s: i for i, s, _ in ref}
    print(f"kho tham chiếu: {len(img)} ảnh lớp + {len(oos)} ảnh OOS, {len(ref)} có pHash", flush=True)
    for r in rows:
        if r["sha256"] in ref_sha:
            ly_do[r["image_id"]].append(f"sha_trung:{ref_sha[r['sha256']]}")
        if r["rong"] and min(int(r["rong"]), int(r["cao"])) < MIN_SIDE:
            ly_do[r["image_id"]].append(f"canh_ngan<{MIN_SIDE}")
    qb, rb = bits_of([r["phash"] for r in rows]), bits_of([p for _, _, p in ref])
    hd, hi = hamming_min(qb, rb)
    for r, d, i in zip(rows, hd, hi):
        if d <= PH_MAX:
            ly_do[r["image_id"]].append(f"phash_train:{ref[i][0]} d={d}")
    print(f"pHash so với kho: {int((hd <= PH_MAX).sum())} ảnh gần trùng ({time.time() - t0:.0f}s)", flush=True)

    # 3. Cosine với đặc trưng đã đệm.
    ef = None
    if not a.no_feat:
        ef = ext_features(rows, a.run, a.device)
        for name in ("train", "val", "oos_val"):
            z = np.load(Path(a.run) / "cache" / f"{name}.npz", allow_pickle=False)
            c, i = cos_max(ef, norm(z["feats"]))
            for r, cc, ii in zip(rows, c, i):
                if cc >= COS_MIN:
                    ly_do[r["image_id"]].append(f"cos_{name}:{z['ids'][ii]} {cc:.3f}")
            print(f"cosine so với {name} ({len(z['ids'])} ảnh): {int((c >= COS_MIN).sum())} ảnh >= {COS_MIN}", flush=True)

    # 4. Trùng trong chính tập ngoài: gom cụm, giữ image_id nhỏ nhất.
    n = len(rows)
    dsu = DSU(n)
    pq = qb.sum(1)
    d = pq[:, None] + pq[None, :] - 2 * qb @ qb.T
    pairs = {(i, j) for i, j in zip(*np.nonzero(np.rint(d) <= PH_MAX)) if i < j}
    if ef is not None:
        c = ef @ ef.T
        pairs |= {(i, j) for i, j in zip(*np.nonzero(c >= COS_MIN)) if i < j}
    by_sha = defaultdict(list)
    for k, r in enumerate(rows):
        by_sha[r["sha256"]].append(k)
    pairs |= {(v[0], k) for v in by_sha.values() for k in v[1:]}
    for i, j in pairs:
        dsu.union(int(i), int(j))
    cum = defaultdict(list)
    for k in range(n):
        cum[dsu.find(k)].append(k)
    khac_lop = 0
    for ks in cum.values():
        if len(ks) < 2:
            continue
        ks.sort(key=lambda k: rows[k]["image_id"])
        giu = rows[ks[0]]["image_id"]
        if len({rows[k]["tu_khoa"] for k in ks}) > 1:
            khac_lop += 1
        for k in ks[1:]:
            ly_do[rows[k]["image_id"]].append(f"trung_ngoai:{giu}")
    print(f"cụm trùng trong tập ngoài: {sum(len(v) > 1 for v in cum.values())} (khác từ khóa: {khac_lop})", flush=True)

    for r in rows:
        ld = ([f"duyet: {tay[r['image_id']]}"] if r["image_id"] in tay else []) + ly_do[r["image_id"]]
        if ld:
            r["trang_thai"], r["ly_do"] = "loai", "; ".join(ld)
    print(f"loại theo duyệt tay: {len(tay)}", flush=True)

    dem = Counter((r["tu_khoa"], r["trang_thai"] != "loai") for r in rows)
    keys = sorted({r["tu_khoa"] for r in rows}, key=lambda k: (not k[0].isdigit(), int(k) if k.isdigit() else 0, k))
    print("tu_khoa: giữ/tổng")
    print(", ".join(f"{k}: {dem[(k, True)]}/{dem[(k, True)] + dem[(k, False)]}" for k in keys))
    print(f"tổng giữ {sum(v for (k, ok), v in dem.items() if ok)} / {n}; loại {sum(v for (k, ok), v in dem.items() if not ok)}")
    if not a.dry:
        with Path(a.meta).open("w", encoding="utf-8-sig", newline="") as f:
            w = csv.DictWriter(f, fieldnames=cols)
            w.writeheader()
            w.writerows(rows)
        print(f"ghi {a.meta}")
    if a.khong_bang:
        return
    contact_sheets(rows, Path(a.review))
    for b in a.bang:
        ten, dau, cuoi = b.split(":")
        rs = [{**r, "tu_khoa": ten} for r in rows if dau <= r["image_id"] <= cuoi]
        contact_sheets(rs, Path(a.review) / "bo_sung")
        print(f"bảng {ten}: {len(rs)} ảnh ({dau}..{cuoi})")
    if a.bo_sung:
        contact_sheets([r for r in rows if r["nguon"] == "inaturalist"], Path(a.review) / "bo_sung")
    print(f"bảng ảnh: {a.review} ({len(keys)} tệp), xong sau {time.time() - t0:.0f}s")
    return rows


if __name__ == "__main__":
    main()
