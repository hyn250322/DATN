"""Tập kiểm thử mới test_v2 (v2, người dùng quyết định 08/12/2026): ảnh Flickr giấy phép CC, KHÔNG lọc bằng model.

Nguồn:
  1. Open Images V7 (chỉ split validation + test; tệp nhãn train 2,7 GB không tải). Nhãn ảnh do người xác nhận
     (oidv7-{val,test}-annotations-human-imagelabels.csv, Confidence = 1), giấy phép/tác giả theo
     {validation,test}-images-with-rotation.csv (mọi ảnh ghi CC BY 2.0), khung hình theo v5/{validation,test}-annotations-bbox.csv.
  2. Openverse API (source=flickr) cho lớp / nhóm ngoài phạm vi còn thiếu sau Open Images. Giấy phép CC0, CC BY, CC BY-SA
     (CC BY-NC chỉ khi chạy --nc, ghi rõ ở cột giay_phep).
Thứ tự ưu tiên ảnh Open Images (chỉ dùng nhãn/khung có sẵn của bộ dữ liệu, không model): bỏ ảnh có nhãn của lớp khác
trong 30 lớp; xếp trước ảnh có khung của lớp đó (không phải hình vẽ, IsDepiction = 0) chiếm >= 10% ảnh; trộn bằng seed cố định.
Mỗi tác giả (Flickr) tối đa --toi_da_tac_gia ảnh mỗi lớp; tác giả đã có trong dev_ext/test_ext (theo tên, so khớp không
phân biệt hoa thường) bị loại. Train/val (Kaggle) không có thông tin tác giả nên không so được theo tác giả.

Các bước (--buoc):
  oi   : tải ứng viên Open Images -> data/raw/test_v2/openimages/, ghi data_meta/test_v2_metadata.csv.
  ov   : bổ sung Openverse cho mục còn thiếu -> data/raw/test_v2/openverse/.
  loc  : đánh dấu trang_thai = loai (không xóa tệp) khi trùng sha256 / pHash <= 6 với images_metadata, out_of_scope,
         external_metadata (gồm ảnh Wikimedia); cosine >= 0.95 (đặc trưng model nền baseline-mnv3, chỉ để dò trùng) với đệm
         train, val, oos_val, external, khac_pool; gần trùng trong chính test_v2 (giữ image_id nhỏ nhất); ảnh Flickr đã gỡ
         (bị chuyển tới ảnh "photo unavailable"). Duyệt tay: data_meta/test_v2_review.txt, mỗi dòng "<image_id> <lý do>".
         Bảng ảnh: runs/test_v2_review/<khoa>.jpg (ô đỏ = loại).
Chạy: python -I src/test_v2_fetch.py --buoc oi | ov | loc
"""
import argparse
import csv
import hashlib
import io
import json
import random
import re
import sys
import time
import urllib.parse
import urllib.request
from collections import Counter, defaultdict
from datetime import date
from pathlib import Path

import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
from dedupe import DSU, phash  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
OI = ROOT / "data/raw/openimages_meta"
OUT = ROOT / "data/raw/test_v2"
META = ROOT / "data_meta/test_v2_metadata.csv"
DUYET = ROOT / "data_meta/test_v2_review.txt"
REVIEW = ROOT / "runs/test_v2_review"
LOG = OUT / "fetch.log"
UA = "DATN-rau-cu-qua-dataset-builder/0.1 (academic thesis project)"
MIN_SIDE, PH_MAX, COS_MIN = 224, 6, 0.95
COLS = ["image_id", "class_id", "khoa", "mo_ta_oos", "muc_gan", "dang_anh", "nguon", "oi_image_id", "oi_split",
        "url_trang", "url_anh", "tac_gia", "tac_gia_url", "giay_phep", "ngay_tai", "truy_van", "dien_tich_khung",
        "sha256", "phash", "rong", "cao", "nhom", "duong_dan", "trang_thai", "ly_do"]

# (khóa, class_id | "oos", mô tả OOS, mức gần/xa, nhãn Open Images (tên trong oidv7-class-descriptions.csv), truy vấn
# Openverse). Lớp 15: nhãn "Radish" của Open Images gồm cả củ cải đỏ -> không dùng, chỉ Openverse "daikon".
# Lớp 27/28 tìm riêng nguyên quả và múi (dạng ảnh do người dùng ghi khi duyệt).
MUC_TIEU = [
    ("01", "1", "", "", ["Tomato"], ["tomato"]),
    ("02", "2", "", "", ["Carrot"], ["carrots"]),
    ("03", "3", "", "", ["Potato"], ["potatoes"]),
    ("04", "4", "", "", ["Onion"], ["onions"]),
    ("05", "5", "", "", ["Garlic"], ["garlic bulbs"]),
    ("06", "6", "", "", ["Cucumber"], ["cucumber"]),
    ("07", "7", "", "", ["Pumpkin"], ["pumpkin"]),
    ("08", "8", "", "", ["Cabbage"], ["cabbage"]),
    ("09", "9", "", "", ["Broccoli"], ["broccoli head", "broccoli"]),
    ("10", "10", "", "", ["Cauliflower"], ["cauliflower head", "cauliflower"]),
    ("11", "11", "", "", ["Eggplant"], ["eggplant", "aubergine"]),
    ("12", "12", "", "", ["Chili pepper"], ["chili peppers", "chilli"]),
    ("13", "13", "", "", ["Bitter melon"], ["ampalaya", "bitter melon vegetable", "bitter melon", "bitter gourd"]),
    ("14", "14", "", "", ["Calabash"], ["opo squash", "lauki", "bottle gourd vegetable", "bottle gourd", "calabash gourd", "upo gourd"]),
    ("15", "15", "", "", [], ["daikon market", "japanese radish", "mu radish", "daikon", "daikon radish", "white radish"]),
    ("16", "16", "", "", ["Sweet potato"], ["sweet potato tubers", "camote", "Ipomoea batatas", "raw sweet potatoes", "sweet potato harvest", "satsumaimo", "sweet potato", "sweet potatoes"]),
    ("17", "17", "", "", ["Water spinach"], ["water spinach plant", "Ipomoea aquatica", "kangkung", "swamp cabbage", "kangkong market", "ong choy", "water spinach bunch", "rau muong", "water spinach", "kangkong", "morning glory vegetable"]),
    ("18", "18", "", "", ["Banana"], ["bananas"]),
    ("19", "19", "", "", ["Orange (fruit)"], ["navel oranges", "orange tree fruit", "oranges fruit"]),
    ("20", "20", "", "", ["Mango"], ["mango fruit", "mangoes"]),
    ("21", "21", "", "", ["Watermelon"], ["watermelon"]),
    ("22", "22", "", "", ["Pitaya"], ["dragonfruit", "dragon fruit market", "dragon fruit", "pitaya"]),
    ("23", "23", "", "", ["Pineapple"], ["pineapple"]),
    ("24", "24", "", "", ["Papaya"], ["papaya"]),
    ("25", "25", "", "", ["Guava"], ["guavas", "guava tree", "guava", "guava fruit"]),
    ("26", "26", "", "", ["Rambutan"], ["rambutan"]),
    ("27", "27", "", "", ["Jackfruit"], ["jackfruit", "jackfruit flesh", "jackfruit pods"]),
    ("28", "28", "", "", ["Durian"], ["durian", "durian flesh", "durian fruit market"]),
    ("29", "29", "", "", ["Longan"], ["longan market", "dragon eye fruit", "longan", "longan fruit"]),
    ("30", "30", "", "", ["Lychee"], ["lychees", "lychee fruit", "lychee", "litchi"]),
    ("oos_buoi", "oos", "bưởi", "gan", ["Pomelo"], ["pomelo fruit", "pomelo"]),
    ("oos_quyt", "oos", "quýt", "gan", ["Tangerine"], ["mandarin orange", "tangerines", "mandarin oranges"]),
    ("oos_chanh", "oos", "chanh", "gan", ["Lime (Fruit)"], ["lime fruit", "limes"]),
    ("oos_mang_cut", "oos", "măng cụt", "gan", [], ["mangosteen fruit", "mangosteen"]),
    ("oos_bon_bon", "oos", "bòn bon", "gan", [], ["langsat fruit", "duku fruit", "langsat", "longkong"]),
    ("oos_hong_xiem", "oos", "hồng xiêm", "gan", ["Sapodilla"], ["sapodilla fruit", "sapote", "sapodilla", "chiku fruit"]),
    ("oos_na", "oos", "na", "gan", ["Sugar apple"], ["sugar apple fruit", "sweetsop", "sugar apple", "custard apple"]),
    ("oos_bi_ngoi", "oos", "bí ngòi", "gan", ["Zucchini"], ["zucchini vegetable", "courgettes", "zucchini"]),
    ("oos_muop", "oos", "mướp", "gan", ["Luffa"], ["luffa gourd", "loofah vegetable", "luffa", "sponge gourd"]),
    ("oos_su_su", "oos", "su su", "gan", ["Chayote"], ["chayote squash", "chayote"]),
    ("oos_bi_dao", "oos", "bí đao", "gan", ["Winter melon"], ["winter melon vegetable", "ash gourd", "winter melon", "wax gourd"]),
    ("oos_khoai_mon", "oos", "khoai môn", "gan", ["Taro"], ["taro corm", "taro roots market", "taro root"]),
    ("oos_cu_den", "oos", "củ dền", "gan", ["Beet"], ["beets vegetable", "beetroot raw", "beetroot"]),
    ("oos_gung", "oos", "gừng", "gan", ["Ginger"], ["ginger root"]),
    ("oos_ot_chuong", "oos", "ớt chuông", "gan", ["Bell pepper"], ["bell peppers"]),
    ("oos_ban_tay", "oos", "bàn tay", "xa", ["Human hand"], ["hand closeup"]),
    ("oos_dia_com", "oos", "đĩa cơm", "xa", ["Rice"], ["plate of rice"]),
    ("oos_tui_nilon", "oos", "túi nilon", "xa", ["Plastic bag"], ["plastic bag"]),
    ("oos_quay_cho", "oos", "quầy chợ trống", "xa", ["Marketplace"], ["empty market stall"]),
]
# Nhãn Open Images ứng với 30 lớp (để bỏ ảnh có nhiều lớp trong phạm vi). "Radish" gồm cả củ cải trắng nên tính vào.
NHAN_TRONG_PHAM_VI = {n for m in MUC_TIEU if m[1] != "oos" for n in m[4]} | {"Radish", "Daikon"}


def log(msg):
    print(msg, flush=True)
    LOG.parent.mkdir(parents=True, exist_ok=True)
    with LOG.open("a", encoding="utf-8") as f:
        f.write(time.strftime("%Y-%m-%d %H:%M:%S ") + msg + "\n")


def mo(url, timeout=60, lan=4):
    """GET (User-Agent chung). 429/5xx: chờ rồi thử lại. -> (bytes, url cuối sau chuyển hướng)."""
    import urllib.error
    for k in range(lan):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": UA}), timeout=timeout) as r:
                return r.read(), r.geturl()
        except urllib.error.HTTPError as e:
            if (e.code != 429 and e.code < 500) or k == lan - 1:
                raise
            cho = min(int(e.headers.get("Retry-After") or 30 * (k + 1)), 600)
            log(f"HTTP {e.code}, chờ {cho}s ({k + 1}/{lan - 1})")
            time.sleep(cho)


def ten_chuan(s):
    s = re.sub(r"\s+", " ", (s or "").strip().lower())
    return s.split(" from ")[0].strip()  # ảnh Flickr chép sang Wikimedia ghi "<tác giả> from <nơi>"


def tac_gia_cam():
    """Tên tác giả (đã chuẩn hóa) của ảnh dev_ext/test_ext."""
    with (ROOT / "data_meta/external_split.csv").open(encoding="utf-8-sig") as f:
        sp = {r["image_id"]: r["split_ext"] for r in csv.DictReader(f)}
    out = set()
    with (ROOT / "data_meta/external_metadata.csv").open(encoding="utf-8-sig") as f:
        for r in csv.DictReader(f):
            if sp.get(r["image_id"]) in ("dev_ext", "test_ext"):
                out.add(ten_chuan(r["tac_gia"]))
                out.add(ten_chuan(r["nhom"].split(":", 1)[-1]))
    out.discard("")
    out.discard("không rõ")
    return out


def read_meta():
    if not META.exists():
        return []
    with META.open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def write_meta(rows):
    tmp = META.with_suffix(".csv.tmp")
    with tmp.open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=COLS, extrasaction="ignore")
        w.writeheader()
        w.writerows(rows)
    tmp.replace(META)


def tai_anh(url):
    """-> (data, w, h, phash hex) hoặc lý do lỗi (str). Flickr chuyển tới ảnh 'photo unavailable' khi ảnh đã gỡ."""
    try:
        data, cuoi = mo(url, 90)
    except Exception as e:
        return f"tải lỗi {type(e).__name__}: {e}"
    if "unavailable" in cuoi:
        return "flickr_da_go"
    try:
        with Image.open(io.BytesIO(data)) as im:
            im.load()
            w, h = im.size
            ph = f"{phash(im.convert('RGB')):016x}"
    except Exception as e:
        return f"đọc lỗi {type(e).__name__}"
    if min(w, h) < MIN_SIDE:
        return f"canh_ngan<{MIN_SIDE}"
    return data, w, h, ph


def them_anh(rows, c, khoa, cid, mo_ta, gan, so, seen_sha):
    kq = tai_anh(c["url_anh"])
    if isinstance(kq, str):
        log(f"{khoa}: bỏ {c['url_trang']} ({kq})")
        return False
    data, w, h, ph = kq
    sha = hashlib.sha256(data).hexdigest()
    if sha in seen_sha:
        return False
    seen_sha.add(sha)
    prefix = f"TV2-{'OOS' if cid == 'oos' else int(cid):0>2}"
    so[prefix] = so.get(prefix, 0) + 1
    iid = f"{prefix}-{so[prefix]:04d}"
    dst = OUT / c["nguon"] / f"{iid}.jpg"
    dst.parent.mkdir(parents=True, exist_ok=True)
    dst.write_bytes(data)
    rows.append({**c, "image_id": iid, "class_id": cid, "khoa": khoa, "mo_ta_oos": mo_ta, "muc_gan": gan,
                 "dang_anh": "", "ngay_tai": date.today().isoformat(), "sha256": sha, "phash": ph, "rong": w, "cao": h,
                 "duong_dan": dst.relative_to(ROOT).as_posix(), "trang_thai": "cho_duyet", "ly_do": ""})
    return True


def doc_open_images():
    names = {}
    with (OI / "oidv7-class-descriptions.csv").open(encoding="utf-8") as f:
        for r in csv.reader(f):
            names[r[0]] = r[1]
    can = {n for m in MUC_TIEU for n in m[4]} | NHAN_TRONG_PHAM_VI
    pos = defaultdict(set)
    split = {}
    for tep, s in (("oidv7-val-annotations-human-imagelabels.csv", "validation"),
                   ("oidv7-test-annotations-human-imagelabels.csv", "test")):
        with (OI / tep).open(encoding="utf-8") as f:
            for r in csv.DictReader(f):
                n = names.get(r["LabelName"])
                if n in can and r["Confidence"] == "1":
                    pos[n].add(r["ImageID"])
                    split[r["ImageID"]] = s
    ids = set(split)
    khung = defaultdict(float)  # (ImageID, nhãn) -> diện tích lớn nhất của khung không phải hình vẽ
    ve = set()  # (ImageID, nhãn) có khung là hình vẽ
    for tep in ("validation-annotations-bbox.csv", "test-annotations-bbox.csv"):
        with (OI / tep).open(encoding="utf-8") as f:
            for r in csv.DictReader(f):
                n = names.get(r["LabelName"])
                if n in can and r["ImageID"] in ids:
                    if r["IsDepiction"] == "1":
                        ve.add((r["ImageID"], n))
                        continue
                    a = (float(r["XMax"]) - float(r["XMin"])) * (float(r["YMax"]) - float(r["YMin"]))
                    khung[(r["ImageID"], n)] = max(khung[(r["ImageID"], n)], a)
    meta = {}
    for tep in ("validation-images-with-rotation.csv", "test-images-with-rotation.csv"):
        with (OI / tep).open(encoding="utf-8") as f:
            for r in csv.DictReader(f):
                if r["ImageID"] in ids:
                    meta[r["ImageID"]] = r
    return pos, split, khung, ve, meta


def buoc_oi(a):
    rows = read_meta()
    seen = {r["oi_image_id"] for r in rows if r["oi_image_id"]}
    seen_sha = {r["sha256"] for r in rows}
    so = {}
    for r in rows:
        k, n = r["image_id"].rsplit("-", 1)
        so[k] = max(so.get(k, 0), int(n))
    cam = tac_gia_cam()
    pos, split, khung, ve, meta = doc_open_images()
    for khoa, cid, mo_ta, gan, nhan, _ in MUC_TIEU:
        if a.chi and khoa not in a.chi:
            continue
        muc = a.oos_n if cid == "oos" else a.n
        mine = [r for r in rows if r["khoa"] == khoa]
        if not nhan or len(mine) >= muc:
            continue
        khac = NHAN_TRONG_PHAM_VI - set(nhan)
        ung = set().union(*(pos[n] for n in nhan)) - seen
        ung = [i for i in ung if not any(i in pos[n] for n in khac) and i in meta]
        dt = {i: max(khung.get((i, n), 0.0) for n in nhan) for i in ung}
        chi_ve = {i for i in ung if dt[i] == 0 and any((i, n) in ve for n in nhan)}
        bac = lambda i: 0 if dt[i] >= 0.10 else (1 if dt[i] > 0 else 2)  # noqa: E731
        ung = sorted((i for i in ung if i not in chi_ve), key=lambda i: (bac(i), i))
        rng = random.Random(f"test_v2-{khoa}-42")
        thu_tu = []
        for b in (0, 1, 2):
            nhom = [i for i in ung if bac(i) == b]
            rng.shuffle(nhom)
            thu_tu += nhom
        log(f"{khoa}: Open Images {len(thu_tu)} ứng viên (bỏ {len(chi_ve)} ảnh chỉ có khung hình vẽ)")
        theo_tg = Counter(r["nhom"] for r in mine)
        them = 0
        for i in thu_tu:
            if len(mine) + them >= muc:
                break
            m = meta[i]
            fid = m["AuthorProfileURL"].rstrip("/").rsplit("/", 1)[-1]
            nhom = "flickr:" + fid.lower()
            if theo_tg[nhom] >= a.toi_da_tac_gia:
                continue
            if ten_chuan(m["Author"]) in cam:
                log(f"{khoa}: bỏ {i} (tác giả có trong dev_ext/test_ext: {m['Author']})")
                continue
            c = {"nguon": "openimages", "oi_image_id": i, "oi_split": split[i], "url_trang": m["OriginalLandingURL"],
                 "url_anh": m["Thumbnail300KURL"] or m["OriginalURL"], "tac_gia": m["Author"][:200],
                 "tac_gia_url": m["AuthorProfileURL"], "giay_phep": "CC BY 2.0" if m["License"].endswith("/by/2.0/")
                 else m["License"], "truy_van": "|".join(nhan), "dien_tich_khung": f"{dt[i]:.3f}", "nhom": nhom}
            seen.add(i)
            if them_anh(rows, c, khoa, cid, mo_ta, gan, so, seen_sha):
                theo_tg[nhom] += 1
                them += 1
                time.sleep(0.5)
        write_meta(rows)
        log(f"{khoa}: +{them} ảnh Open Images (tổng {len(mine) + them}/{muc})")


OV_API = "https://api.openverse.org/v1/images/"
OV_LIC = {"cc0": "CC0", "by": "CC BY", "by-sa": "CC BY-SA", "by-nc": "CC BY-NC"}


def ov_tim(q, lic, trang):
    """Openverse /v1/images/. Tên trường đã kiểm bằng gọi thử 2026-12-08 (docs/v2_log.md). Tham số source=flickr làm API
    trả 504 liên tục nên không gửi; chỉ giữ kết quả có source == "flickr" ở buoc_ov."""
    u = OV_API + "?" + urllib.parse.urlencode({"q": q, "license": ",".join(lic),
                                               "page_size": 20, "page": trang, "mature": "false"})
    return json.loads(mo(u, 60)[0])


def buoc_ov(a):
    rows = read_meta()
    seen_url = {r["url_trang"] for r in rows}
    seen_sha = {r["sha256"] for r in rows}
    so = {}
    for r in rows:
        k, n = r["image_id"].rsplit("-", 1)
        so[k] = max(so.get(k, 0), int(n))
    cam = tac_gia_cam()
    lic = ["cc0", "by", "by-sa"] + (["by-nc"] if a.nc else [])
    # ảnh đã bị loại khi duyệt tay (test_v2_review.txt) không tính vào chỉ tiêu: Openverse bù cho đủ --n ứng viên chưa loại
    da_loai = set()
    if DUYET.exists():
        da_loai = {ln.split()[0] for ln in DUYET.read_text(encoding="utf-8").splitlines() if ln.strip() and ln[0] != "#"}
    for khoa, cid, mo_ta, gan, _, qs in MUC_TIEU:
        if a.chi and khoa not in a.chi:
            continue
        muc = a.oos_n if cid == "oos" else a.n
        mine = [r for r in rows if r["khoa"] == khoa and r["image_id"] not in da_loai]
        if len(mine) >= muc:
            continue
        theo_tg = Counter(r["nhom"] for r in mine)
        them = 0
        # lần lượt từng truy vấn, mỗi lượt một trang, tới khi đủ
        for trang in range(1, a.so_trang + 1):
            for q in qs:
                if len(mine) + them >= muc:
                    break
                try:
                    d = ov_tim(q, lic, trang)
                except Exception as e:
                    log(f"{khoa}: Openverse lỗi '{q}' trang {trang}: {type(e).__name__}: {e}")
                    continue
                time.sleep(a.cho)
                for x in d.get("results", []):
                    if len(mine) + them >= muc:
                        break
                    url_trang = x.get("foreign_landing_url") or ""
                    if x.get("source") != "flickr" or not url_trang or url_trang in seen_url:
                        continue
                    seen_url.add(url_trang)
                    gp = OV_LIC.get((x.get("license") or "").lower())
                    if gp is None or (x.get("license") == "by-nc" and not a.nc):
                        continue
                    gp = gp if gp == "CC0" else f"{gp} {x.get('license_version') or ''}".strip()
                    tg = x.get("creator") or "không rõ"
                    tg_url = x.get("creator_url") or ""
                    nhom = "flickr:" + (tg_url.rstrip("/").rsplit("/", 1)[-1].lower() if tg_url else ten_chuan(tg))
                    if theo_tg[nhom] >= a.toi_da_tac_gia:
                        continue
                    if ten_chuan(tg) in cam:
                        log(f"{khoa}: bỏ {url_trang} (tác giả có trong dev_ext/test_ext: {tg})")
                        continue
                    c = {"nguon": "openverse_flickr", "oi_image_id": "", "oi_split": "", "url_trang": url_trang,
                         "url_anh": x.get("url") or "", "tac_gia": tg[:200], "tac_gia_url": tg_url, "giay_phep": gp,
                         "truy_van": q, "dien_tich_khung": "", "nhom": nhom}
                    if c["url_anh"] and them_anh(rows, c, khoa, cid, mo_ta, gan, so, seen_sha):
                        theo_tg[nhom] += 1
                        them += 1
                        time.sleep(0.5)
        write_meta(rows)
        log(f"{khoa}: +{them} ảnh Openverse (tổng {len(mine) + them}/{muc})")


def buoc_loc(a):
    from external_dedupe import bits_of, contact_sheets, cos_max, doc_duyet, hamming_min, norm
    rows = read_meta()
    tay = doc_duyet(DUYET, {r["image_id"] for r in rows}) if DUYET.exists() else {}
    ly_do = defaultdict(list)
    ref = []
    for tep in ("images_metadata.csv", "out_of_scope.csv", "external_metadata.csv"):
        with (ROOT / "data_meta" / tep).open(encoding="utf-8-sig") as f:
            ref += [(r["image_id"], r["sha256"], r["phash"]) for r in csv.DictReader(f) if r.get("phash")]
    ref_sha = {s: i for i, s, _ in ref}
    for r in rows:
        if r["sha256"] in ref_sha:
            ly_do[r["image_id"]].append(f"sha_trung:{ref_sha[r['sha256']]}")
    qb = bits_of([r["phash"] for r in rows])
    hd, hi = hamming_min(qb, bits_of([p for _, _, p in ref]))
    for r, d, i in zip(rows, hd, hi):
        if d <= PH_MAX:
            ly_do[r["image_id"]].append(f"phash:{ref[i][0]} d={d}")
    print(f"kho tham chiếu pHash/sha: {len(ref)} ảnh; gần trùng pHash: {int((hd <= PH_MAX).sum())}", flush=True)

    import torch
    torch.set_num_threads(1)  # máy cục bộ quá nhiệt khi CPU 100% (docs/v2_log.md 1.5)
    from infer_common import cached_extract, load_model, pick_device
    run = ROOT / "runs/baseline-mnv3"
    dev = pick_device("auto")
    model, cfg, _ = load_model(run, device=dev)
    roots = {"TV2": {"prefix": "data/raw/test_v2", "root": "data/raw/test_v2"}}
    rr = [{"image_id": r["image_id"], "bo_nguon": "TV2", "duong_dan": r["duong_dan"]} for r in rows]
    ef = norm(cached_extract(run, "test_v2_ung_vien", rr, model, cfg, roots, dev, batch_size=32, num_workers=0)[0])
    for name in ("train", "val", "oos_val", "external", "khac_pool", "de_danh"):
        z = np.load(run / "cache" / f"{name}.npz", allow_pickle=False)
        c, i = cos_max(ef, norm(z["feats"]))
        for r, cc, ii in zip(rows, c, i):
            if cc >= COS_MIN:
                ly_do[r["image_id"]].append(f"cos_{name}:{z['ids'][ii]} {cc:.3f}")
        print(f"cosine với {name} ({len(z['ids'])} ảnh): {int((c >= COS_MIN).sum())} ảnh >= {COS_MIN}", flush=True)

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
        ks.sort(key=lambda k: (rows[k]["image_id"] in tay, rows[k]["image_id"]))  # giữ ảnh chưa bị loại tay
        for k in ks[1:]:
            ly_do[rows[k]["image_id"]].append(f"trung_trong_test_v2:{rows[ks[0]]['image_id']}")
    for r in rows:
        ld = ([f"duyet: {tay[r['image_id']]}"] if r["image_id"] in tay else []) + ly_do[r["image_id"]]
        r["trang_thai"], r["ly_do"] = ("loai", "; ".join(ld)) if ld else ("cho_duyet", "")
    write_meta(rows)
    for r in rows:
        r["tu_khoa"] = r["khoa"]
    contact_sheets(rows, REVIEW)
    dem = Counter((r["khoa"], r["trang_thai"] != "loai") for r in rows)
    for khoa, *_ in MUC_TIEU:
        tong = dem[(khoa, True)] + dem[(khoa, False)]
        nguon = Counter(r["nguon"] for r in rows if r["khoa"] == khoa and r["trang_thai"] != "loai")
        print(f"{khoa}\tgiữ {dem[(khoa, True)]}/{tong}\t{dict(nguon)}")
    print(f"tổng giữ {sum(v for (k, ok), v in dem.items() if ok)}/{n}; bảng ảnh: {REVIEW}")


def main(argv=None):
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--buoc", required=True, choices=["oi", "ov", "loc"])
    ap.add_argument("--chi", nargs="*")
    ap.add_argument("--n", type=int, default=25, help="số ứng viên mỗi lớp")
    ap.add_argument("--oos_n", type=int, default=5, help="số ứng viên mỗi nhóm ngoài phạm vi")
    ap.add_argument("--toi_da_tac_gia", type=int, default=2)
    ap.add_argument("--nc", action="store_true", help="Openverse: cho phép CC BY-NC")
    ap.add_argument("--so_trang", type=int, default=5)
    ap.add_argument("--cho", type=float, default=2.0, help="giây chờ giữa các lần gọi Openverse")
    a = ap.parse_args(argv)
    {"oi": buoc_oi, "ov": buoc_ov, "loc": buoc_loc}[a.buoc](a)


if __name__ == "__main__":
    main()
