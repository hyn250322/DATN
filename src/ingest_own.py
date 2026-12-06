"""Nhập ảnh tự chụp: data/own/ -> bản sạch data/processed/own/<image_id>.jpg + data_meta/own_metadata.csv.

Cấu trúc thư mục (người dùng đặt ảnh vào; KHÔNG sửa/xóa ảnh gốc):
  data/own/trong_pham_vi/<class_id>/<phien_chup>/[<dang_anh>/]<ảnh>
  data/own/ngoai_pham_vi/<phien_chup>/[<mo_ta>/]<ảnh>
  data/own/phien_chup.csv  (tùy chọn) phien_chup, nen, anh_sang, ghi_chu        -> mặc định cho cả phiên
  data/own/ghi_chu_anh.csv (tùy chọn) duong_dan, dang_anh, nen, anh_sang, mo_ta_oos -> ghi đè cho từng ảnh
                                     (duong_dan tương đối từ data/own, dấu "/")
- phien_chup = tên thư mục con, phải DUY NHẤT toàn cục cho một nơi/lần chụp (vd. 2026-11-02_cho-thu-duc). Cùng tên ở
  nhiều lớp = cùng một phiên (khi chia dev/test, cả phiên đi cùng một phía).
- dang_anh ∈ nguyen_qua, mui, cat_lat, nhieu_qua, khac (thư mục cấp 3 hoặc ghi_chu_anh.csv). Mít/sầu riêng bắt buộc
  (cảnh báo nếu thiếu).
- Bản sạch: xoay theo EXIF Orientation, lưu JPEG quality 95; EXIF chỉ GIỮ ngày giờ (DateTime, DateTimeOriginal,
  DateTimeDigitized, OffsetTime*) + hãng/đời máy; mọi thứ khác (GPS, MakerNote, ...) bị bỏ. Ảnh gốc giữ nguyên.
- Trạng thái: ok | trung_noi_bo (cùng sha256 với ảnh tự chụp khác) | gan_trung_khac_phien (pHash <= 6 với ảnh tự chụp
  ở phiên khác) | trung_cong_khai (pHash <= 6 với ảnh công khai bất kỳ trong images_metadata.csv) | invalid |
  khong_ho_tro (vd. HEIC: chưa có thư viện đọc, KHÔNG tự cài). Không xóa ảnh, chỉ ghi nhãn.
- Chạy lại: ảnh đã có (theo sha256_goc) giữ image_id, split_own và các trường đã điền; ghi chú chỉ điền ô trống.
  Đổi lớp/phiên của ảnh đã chia -> cảnh báo.

Chạy: python -I src/ingest_own.py            (thêm --dry_run để chỉ in, không ghi)
"""
import argparse
import csv
import hashlib
import sys
import time
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np
from PIL import ExifTags, Image, ImageOps

sys.path.insert(0, str(Path(__file__).resolve().parent))  # chạy được với python -I
from dedupe import phash  # noqa: E402
from own_data import DANG_ANH, OWN_CLEAN, OWN_DIR, ROOT, read_own_meta, write_own_meta  # noqa: E402

PUBLIC_META = ROOT / "data_meta/images_metadata.csv"
CLASSES = ROOT / "data_meta/classes.csv"
EXTS = {".jpg", ".jpeg", ".png", ".webp", ".bmp"}
UNSUPPORTED = {".heic", ".heif", ".dng", ".raw"}
KEEP_IFD0 = (ExifTags.Base.Make, ExifTags.Base.Model, ExifTags.Base.DateTime)
KEEP_EXIF = (ExifTags.Base.DateTimeOriginal, ExifTags.Base.DateTimeDigitized, ExifTags.Base.OffsetTime,
             ExifTags.Base.OffsetTimeOriginal, ExifTags.Base.OffsetTimeDigitized)
CAN_DANG_ANH = ("mít", "sầu riêng")


def rel(p):
    p = Path(p)
    try:
        return p.resolve().relative_to(ROOT.resolve()).as_posix()
    except ValueError:
        return p.as_posix()


def clean_exif(src_exif):
    """EXIF mới chỉ chứa ngày giờ + hãng/đời máy (không GPS, không Orientation vì đã xoay pixel)."""
    out = Image.Exif()
    for k in KEEP_IFD0:
        if k in src_exif:
            out[k] = src_exif[k]
    sub = src_exif.get_ifd(ExifTags.IFD.Exif)
    keep = {k: sub[k] for k in KEEP_EXIF if k in sub}
    if keep:
        dst = out.get_ifd(ExifTags.IFD.Exif)
        dst.update(keep)
    return out


def ngay_chup(exif):
    v = exif.get_ifd(ExifTags.IFD.Exif).get(ExifTags.Base.DateTimeOriginal) or exif.get(ExifTags.Base.DateTime)
    if not v:
        return ""
    v = str(v).strip().replace("\x00", "")
    return v[:10].replace(":", "-") + v[10:] if len(v) >= 10 else v


def process(src, dst, min_side):
    """-> dict thông tin; ghi bản sạch vào dst (trừ khi invalid)."""
    data = src.read_bytes()
    info = {"sha256_goc": hashlib.sha256(data).hexdigest()}
    try:
        with Image.open(src) as im:
            exif = im.getexif()
            info["ngay_chup"] = ngay_chup(exif)
            im = ImageOps.exif_transpose(im)
            im = im.convert("RGB")
            w, h = im.size
            info.update(rong=w, cao=h, phash=f"{phash(im):016x}")
            if min(w, h) < min_side:
                info.update(trang_thai="invalid", ghi_chu=f"cạnh ngắn {min(w, h)} < {min_side}")
                return info
            if dst is not None:
                dst.parent.mkdir(parents=True, exist_ok=True)
                im.save(dst, "JPEG", quality=95, exif=clean_exif(exif))
                info["sha256"] = hashlib.sha256(dst.read_bytes()).hexdigest()
        info["trang_thai"] = "ok"
    except Exception as e:  # ảnh hỏng
        info.update(trang_thai="invalid", ghi_chu=f"không mở được: {type(e).__name__}")
    return info


def read_notes(path, key):
    if not path.exists():
        return {}
    with path.open(encoding="utf-8-sig") as f:
        return {r[key].strip(): {k: (v or "").strip() for k, v in r.items()} for r in csv.DictReader(f) if r.get(key)}


def scan(own_dir, class_ids, warn):
    """-> list dict(file, class_id, phien_chup, dang_anh, mo_ta_oos)."""
    items = []
    tp, op = own_dir / "trong_pham_vi", own_dir / "ngoai_pham_vi"
    if tp.exists():
        for cdir in sorted(p for p in tp.iterdir() if p.is_dir()):
            cid = cdir.name.lstrip("0") or "0"
            if cid not in class_ids:
                warn(f"bỏ qua thư mục lớp không có trong classes.csv: {rel(cdir)}")
                continue
            for f in sorted(p for p in cdir.rglob("*") if p.is_file()):
                parts = f.relative_to(cdir).parts
                if len(parts) < 2:
                    warn(f"ảnh không nằm trong thư mục phiên chụp (bỏ qua): {rel(f)}")
                    continue
                dang = parts[1] if len(parts) >= 3 and parts[1] in DANG_ANH else ""
                items.append({"file": f, "class_id": cid, "phien_chup": parts[0], "dang_anh": dang, "mo_ta_oos": ""})
    if op.exists():
        for f in sorted(p for p in op.rglob("*") if p.is_file()):
            parts = f.relative_to(op).parts
            if len(parts) < 2:
                warn(f"ảnh ngoài phạm vi không nằm trong thư mục phiên chụp (bỏ qua): {rel(f)}")
                continue
            items.append({"file": f, "class_id": "oos", "phien_chup": parts[0], "dang_anh": "",
                          "mo_ta_oos": parts[1] if len(parts) >= 3 else ""})
    return items


def hamming_matrix(a, b):
    """a: list int, b: list int -> ma trận Hamming [len(a), len(b)]."""
    def bits(hs):
        return np.array([[(h >> (63 - k)) & 1 for k in range(64)] for h in hs], dtype=np.float32)
    A, B = bits(a), bits(b)
    return (A.sum(1)[:, None] + B.sum(1)[None, :] - 2 * A @ B.T).round().astype(int)


def main(argv=None):
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser()
    ap.add_argument("--own_dir", default=str(OWN_DIR))
    ap.add_argument("--clean_dir", default=str(OWN_CLEAN))
    ap.add_argument("--meta", default=None, help="mặc định data_meta/own_metadata.csv")
    ap.add_argument("--public_meta", default=str(PUBLIC_META))
    ap.add_argument("--tac_gia", default="người dùng (tác giả đồ án)")
    ap.add_argument("--min_side", type=int, default=100)
    ap.add_argument("--phash_max", type=int, default=6)
    ap.add_argument("--dry_run", action="store_true")
    args = ap.parse_args(argv)
    own_dir, clean_dir = Path(args.own_dir), Path(args.clean_dir)
    t0 = time.time()
    warns = []

    def warn(m):
        warns.append(m)
        print("CẢNH BÁO:", m, flush=True)

    with CLASSES.open(encoding="utf-8-sig") as f:
        cls = {r["class_id"]: r["ten_viet"] for r in csv.DictReader(f)}
    for sub in ("trong_pham_vi", "ngoai_pham_vi"):
        (own_dir / sub).mkdir(parents=True, exist_ok=True)
    for cid in cls:
        (own_dir / "trong_pham_vi" / cid).mkdir(exist_ok=True)
    sess_notes = read_notes(own_dir / "phien_chup.csv", "phien_chup")
    img_notes = read_notes(own_dir / "ghi_chu_anh.csv", "duong_dan")

    old = read_own_meta(args.meta)
    by_sha = {r["sha256_goc"]: r for r in old if r["image_id"]}  # dòng không có id được dựng lại
    next_no = 1 + max([int(r["image_id"].rsplit("-", 1)[1]) for r in old if r["image_id"]] or [0])
    items = scan(own_dir, set(cls), warn)
    print(f"tìm thấy {len(items)} file trong {rel(own_dir)}", flush=True)

    rows, seen = [], set()
    for k, it in enumerate(items, 1):
        f = it["file"]
        key = f.relative_to(own_dir).as_posix()
        ext = f.suffix.lower()
        if ext not in EXTS:
            if ext in UNSUPPORTED:
                warn(f"{key}: định dạng {ext} chưa đọc được (cần thư viện, chưa cài) -> khong_ho_tro")
                rows.append({**{x: it[x] for x in ("class_id", "phien_chup", "dang_anh", "mo_ta_oos")},
                             "image_id": "", "duong_dan_goc": rel(f), "trang_thai": "khong_ho_tro",
                             "sha256_goc": hashlib.sha256(f.read_bytes()).hexdigest()})
            continue
        sha_goc = hashlib.sha256(f.read_bytes()).hexdigest()
        prev = by_sha.get(sha_goc)
        if sha_goc in seen:
            rows.append({**{x: it[x] for x in ("class_id", "phien_chup", "dang_anh", "mo_ta_oos")}, "image_id": "",
                         "duong_dan_goc": rel(f), "sha256_goc": sha_goc, "trang_thai": "trung_noi_bo",
                         "trung_voi": "cùng sha256 với một ảnh tự chụp khác"})
            continue
        seen.add(sha_goc)
        if prev:
            r = dict(prev)
            if (r["class_id"], r["phien_chup"]) != (it["class_id"], it["phien_chup"]):
                warn(f"{r['image_id']}: lớp/phiên đổi {r['class_id']}/{r['phien_chup']} -> "
                     f"{it['class_id']}/{it['phien_chup']}" + (f" (ĐÃ CHIA: {r['split_own']})" if r["split_own"] else ""))
                r.update(class_id=it["class_id"], phien_chup=it["phien_chup"])
            r["duong_dan_goc"] = rel(f)
        else:
            iid = f"OWN-{'OOS' if it['class_id'] == 'oos' else int(it['class_id']):0>2}-{next_no:05d}"
            next_no += 1
            dst = clean_dir / f"{iid}.jpg"
            info = process(f, None if args.dry_run else dst, args.min_side)
            r = {**{x: it[x] for x in ("class_id", "phien_chup", "dang_anh", "mo_ta_oos")}, "image_id": iid,
                 "duong_dan": rel(dst) if info["trang_thai"] == "ok" else "", "duong_dan_goc": rel(f),
                 "tac_gia": args.tac_gia, "giay_phep": "tự chụp (tác giả giữ quyền)", "loai_nguon": "tu_chup",
                 "split_own": "", **info, "sha256_goc": sha_goc}
        sn, im = sess_notes.get(it["phien_chup"], {}), img_notes.get(key, {})
        for fld in ("dang_anh", "nen", "anh_sang", "mo_ta_oos"):
            v = im.get(fld) or (sn.get(fld) if fld in ("nen", "anh_sang") else "")
            if v and not r.get(fld):
                r[fld] = v
        if sn.get("ghi_chu") and sn["ghi_chu"] not in (r.get("ghi_chu") or ""):
            r["ghi_chu"] = "; ".join(filter(None, [r.get("ghi_chu"), sn["ghi_chu"]]))
        if r.get("dang_anh") and r["dang_anh"] not in DANG_ANH:
            warn(f"{r['image_id']}: dang_anh '{r['dang_anh']}' không hợp lệ (cho phép {', '.join(DANG_ANH)})")
        if cls.get(r["class_id"]) in CAN_DANG_ANH and r.get("dang_anh") not in ("nguyen_qua", "mui"):
            warn(f"{r['image_id']} ({cls[r['class_id']]}): thiếu dang_anh nguyen_qua/mui")
        if r["class_id"] == "oos" and not r.get("mo_ta_oos"):
            warn(f"{r['image_id']}: ảnh ngoài phạm vi chưa có mô tả (thư mục con hoặc ghi_chu_anh.csv)")
        rows.append(r)
        if k % 50 == 0 or k == len(items):
            print(f"xử lý {k}/{len(items)} ({time.time() - t0:.0f}s)", flush=True)
    gone = [r for r in old if r["image_id"] and r["sha256_goc"] not in seen]
    if gone:
        warn(f"{len(gone)} ảnh có trong metadata nhưng không còn trong {rel(own_dir)} — giữ dòng, trang_thai=thieu_file")
        for r in gone:
            rows.append({**r, "trang_thai": "thieu_file"})

    # gần trùng: với ảnh công khai và giữa các phiên (chỉ xét ảnh có phash, không tính ảnh đã trùng)
    cand = [r for r in rows if r.get("phash") and r["trang_thai"] in ("ok", "gan_trung_khac_phien", "trung_cong_khai")]
    for r in cand:
        r["trang_thai"], r["trung_voi"] = "ok", ""  # tính lại mỗi lần chạy
    if cand and Path(args.public_meta).exists():
        with Path(args.public_meta).open(encoding="utf-8-sig") as f:
            pub = [(r["image_id"], int(r["phash"], 16)) for r in csv.DictReader(f) if r["phash"]]
        d = hamming_matrix([int(r["phash"], 16) for r in cand], [h for _, h in pub])
        for i, r in enumerate(cand):
            j = int(d[i].argmin())
            if d[i, j] <= args.phash_max:
                r["trang_thai"] = "trung_cong_khai"
                r["trung_voi"] = f"pHash {d[i, j]} với ảnh công khai {pub[j][0]}"
    if len(cand) > 1:
        d = hamming_matrix([int(r["phash"], 16) for r in cand], [int(r["phash"], 16) for r in cand])
        for i in range(len(cand)):
            for j in range(i):
                if d[i, j] <= args.phash_max and cand[i]["phien_chup"] != cand[j]["phien_chup"] \
                        and cand[i]["trang_thai"] == "ok":
                    cand[i]["trang_thai"] = "gan_trung_khac_phien"
                    cand[i]["trung_voi"] = f"pHash {d[i, j]} với {cand[j]['image_id']} (phiên {cand[j]['phien_chup']})"
                    break

    rows.sort(key=lambda r: (r.get("image_id") or "~", r["duong_dan_goc"]))
    cnt = Counter(r["trang_thai"] for r in rows)
    per = defaultdict(lambda: [0, set()])
    for r in rows:
        if r["trang_thai"] == "ok":
            per[r["class_id"]][0] += 1
            per[r["class_id"]][1].add(r["phien_chup"])
    print(f"tổng {len(rows)} dòng; trạng thái: {dict(cnt)}")
    for cid in sorted(per, key=lambda c: (c == "oos", int(c) if c != "oos" else 0)):
        n, s = per[cid]
        print(f"  {cid:>3} {cls.get(cid, 'ngoài phạm vi'):<14} {n:>4} ảnh, {len(s)} phiên")
    thieu = [cid for cid in cls if len(per[cid][1]) < 3]
    if items:
        print(f"lớp có < 3 phiên chụp: {len(thieu)}" + (f" ({', '.join(thieu)})" if thieu else ""))
    if args.dry_run:
        print("dry_run: không ghi")
    else:
        write_own_meta(rows, args.meta)
        print(f"ghi {args.meta or rel(ROOT / 'data_meta/own_metadata.csv')} ({time.time() - t0:.0f}s), "
              f"{len(warns)} cảnh báo")
    return rows


if __name__ == "__main__":
    main()
