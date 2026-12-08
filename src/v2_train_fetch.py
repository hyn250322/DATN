"""v2: tải ứng viên ảnh TRAIN bổ sung từ Wikimedia Commons + iNaturalist (research-grade). KHÔNG dùng Openverse/Open Images.

Giấy phép: Wikimedia CC0 / CC BY / CC BY-SA; iNaturalist CC0 / CC BY / CC BY-NC (như external_fetch.py).
Chỉ tìm bằng danh mục / taxon (văn bản), không dùng ảnh nào làm truy vấn.
Bỏ ngay khi tải: url_trang đã có trong external_metadata.csv (mọi ảnh ngoài đã từng tải, gồm dev_ext/test_ext) hoặc trong
test_v2_metadata.csv; tác giả có trong dev_ext / test_ext / test_v2 (tên chuẩn hóa, tên đăng nhập iNaturalist).
Mỗi tác giả tối đa --toi_da_tac_gia ảnh mỗi lớp. Cạnh ngắn < 224 bỏ.
Ảnh: data/raw/v2_extra/<nguon>/<image_id>.jpg; ứng viên ghi data/raw/v2_extra/ung_vien_<nguon>.csv (mỗi nguồn một tệp để
chạy song song). Bước lọc (v2_train_filter.py) gộp vào data_meta/v2_train_extra.csv.
Chạy: python -I src/v2_train_fetch.py --nguon wikimedia|inaturalist [--chi 7 14]
"""
import argparse
import csv
import hashlib
import io
import sys
import time
from collections import Counter
from datetime import date
from pathlib import Path

from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
import external_fetch as ef  # noqa: E402
from dedupe import phash  # noqa: E402
from test_v2_fetch import ten_chuan  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "data/raw/v2_extra"
COLS = ["image_id", "class_id", "khoa", "nguon", "url_trang", "url_anh", "tac_gia", "giay_phep", "ngay_tai", "truy_van",
        "danh_muc", "sha256", "phash", "rong", "cao", "nhom", "duong_dan"]
YEU = {"3", "5", "7", "12", "14", "15", "28"}  # 7 lớp yếu: mục tiêu 100–150 ảnh; lớp khác 30–50

# Mỗi lớp: danh sách nguồn con (khóa nhóm, "wm", [danh mục], độ sâu) hoặc (khóa, "inat", taxon_id, ưu tiên quả).
# Danh mục Wikimedia: đã kiểm bằng API (list=search ns 14 + categoryinfo, 2026-12-08 và 06/12/2026 trong external_fetch).
# taxon iNaturalist: /v1/taxa (2026-12-08). Brassica oleracea (54516) gồm bắp cải / súp lơ: lọc lớp bằng CLIP.
NGUON = {
    "1": [("ca_chua", "wm", ["Tomatoes"], 1), ("ca_chua_inat", "inat", 51737, True)],
    "2": [("ca_rot", "wm", ["Carrots"], 1), ("ca_rot_inat", "inat", 123454, False)],
    "3": [("khoai_tay", "wm", ["Potatoes"], 2), ("khoai_tay_inat", "inat", 53858, False)],
    "4": [("hanh_tay", "wm", ["Onions", "Red onions"], 1), ("hanh_inat", "inat", 48592, False)],
    "5": [("toi", "wm", ["Garlic"], 2), ("toi_inat", "inat", 75363, False)],
    "6": [("dua_leo", "wm", ["Cucumbers"], 1), ("dua_leo_inat", "inat", 54919, True)],
    "7": [("bi_ngo", "wm", ["Pumpkins"], 1), ("bi_moschata", "wm", ["Cucurbita moschata (pumpkins)"], 0),
          ("bi_maxima", "wm", ["Cucurbita maxima", "Cucurbita maxima kabocha group",
                               "Cucurbita maxima hokkaido group"], 0),
          ("bi_moschata_inat", "inat", 122869, True), ("bi_maxima_inat", "inat", 122866, True)],
    "8": [("bap_cai", "wm", ["Cabbage", "Brassica oleracea var. capitata",
                             "Brassica oleracea var. capitata f. alba"], 1), ("brassica_inat", "inat", 54516, False)],
    "9": [("sup_lo_xanh", "wm", ["Broccoli"], 1)],
    "10": [("sup_lo_trang", "wm", ["Cauliflower"], 1)],
    "11": [("ca_tim", "wm", ["Eggplant", "Solanum melongena (fruit)"], 1), ("ca_tim_inat", "inat", 63190, True)],
    "12": [("ot", "wm", ["Chili peppers"], 1), ("ot_chi_thien", "wm", ["Capsicum frutescens", "Bird's eye chili"], 1),
           ("ot_khac", "wm", ["Cayenne pepper", "Capsicum 'Siling Tingala'", "Capsicum baccatum", "Korean chili"], 0),
           ("ot_frutescens_inat", "inat", 122796, True), ("ot_chinense_inat", "inat", 69135, True),
           ("ot_baccatum_inat", "inat", 280907, True), ("ot_annuum_inat", "inat", 48514, True)],
    "13": [("kho_qua", "wm", ["Momordica charantia (fruit)", "Bitter melon"], 1), ("kho_qua_inat", "inat", 61369, True)],
    "14": [("bau", "wm", ["Lagenaria siceraria", "Upo", "Bottle gourds", "Lagenaria siceraria in the Philippines",
                          "Pear-shaped calabash"], 0), ("bau_inat", "inat", 164415, True)],
    "15": [("cu_cai", "wm", ["Daikon", "Miura daikon", "Miyashige Daikon", "Nerima Daikon", "Labanos"], 0),
           ("cu_cai_inat", "inat", 995125, False)],
    "16": [("khoai_lang", "wm", ["Sweet potatoes"], 1), ("khoai_lang_inat", "inat", 62941, False)],
    "17": [("rau_muong", "wm", ["Ipomoea aquatica"], 1), ("rau_muong_inat", "inat", 164077, False)],
    "18": [("chuoi", "wm", ["Bananas"], 1), ("chuoi_inat", "inat", 62911, True)],
    "19": [("cam", "wm", ["Oranges", "Orange fruit"], 1), ("cam_inat", "inat", 331122, True)],
    "20": [("xoai", "wm", ["Mango"], 1), ("xoai_inat", "inat", 48872, True)],
    "21": [("dua_hau", "wm", ["Citrullus lanatus (fruit)"], 1), ("dua_hau_inat", "inat", 70054, True)],
    "22": [("thanh_long", "wm", ["Pitaya"], 1), ("thanh_long_inat", "inat", 1038928, True)],
    "23": [("dua", "wm", ["Pineapples"], 1), ("dua_inat", "inat", 122965, True)],
    "24": [("du_du", "wm", ["Papaya", "Carica papaya (fruit)"], 1), ("du_du_inat", "inat", 62811, True)],
    "25": [("oi", "wm", ["Guava"], 1), ("oi_inat", "inat", 62859, True)],
    "26": [("chom_chom", "wm", ["Rambutan", "Nephelium lappaceum (fruit)"], 1), ("chom_chom_inat", "inat", 278605, True)],
    "27": [("mit", "wm", ["Jackfruit", "Artocarpus heterophyllus (fruit)"], 1), ("mit_inat", "inat", 123003, True)],
    "28": [("sau_rieng", "wm", ["Durian", "Durio zibethinus", "Musang King"], 1),
           ("sau_rieng_inat", "inat", 64443, True)],
    "29": [("nhan", "wm", ["Dimocarpus longan (fruit)"], 1), ("nhan_inat", "inat", 191503, True)],
    "30": [("vai", "wm", ["Lychees"], 1), ("vai_inat", "inat", 223964, True)],
}


def tac_gia_cam():
    """Tên tác giả / nhóm (chuẩn hóa) của dev_ext, test_ext, test_v2 (mọi ứng viên test_v2, kể cả bị loại)."""
    from test_v2_fetch import tac_gia_cam as ext_cam
    cam = ext_cam()
    p = ROOT / "data_meta/test_v2_metadata.csv"
    with p.open(encoding="utf-8-sig") as f:
        for r in csv.DictReader(f):
            cam.add(ten_chuan(r["tac_gia"]))
    cam.discard("")
    cam.discard("không rõ")
    return cam


def url_da_co():
    out = set()
    for p in ("data_meta/external_metadata.csv", "data_meta/test_v2_metadata.csv"):
        with (ROOT / p).open(encoding="utf-8-sig") as f:
            out |= {r["url_trang"] for r in csv.DictReader(f)}
    return out


def inat_nhieu(tid, n, chi_qua):
    """Như ef.inat_candidates nhưng tới n ứng viên (nhiều trang hơn)."""
    loc = "&term_id=12&term_value_id=14" if chi_qua else ""
    out = []
    for page in range(1, 11):
        d = ef.get_json(f"https://api.inaturalist.org/v1/observations?taxon_id={tid}&quality_grade=research"
                        f"&photo_license=cc0,cc-by,cc-by-nc&per_page=100&page={page}&order_by=votes{loc}")
        for o in d.get("results", []):
            for ph in o.get("photos", [])[:1]:
                lic = ef.INAT_LIC.get(ph.get("license_code") or "")
                dim = ph.get("original_dimensions") or {}
                if not lic or min(dim.get("width", 0), dim.get("height", 0)) < ef.MIN_SIDE:
                    continue
                login = (o.get("user") or {}).get("login", "")
                out.append({"url_trang": o.get("uri", ""), "url_anh": ph["url"].replace("/square.", "/large."),
                            "tac_gia": ef.strip_html(ph.get("attribution", ""))[:200], "giay_phep": lic,
                            "nhom": "inat:" + login.lower(), "nguon": "inaturalist", "danh_muc": f"taxon {tid}",
                            "_login": login})
        if len(out) >= n or len(d.get("results", [])) < 100:
            break
        time.sleep(1.0)
    return out


def main(argv=None):
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--nguon", required=True, choices=["wikimedia", "inaturalist"])
    ap.add_argument("--chi", nargs="*")
    ap.add_argument("--yeu", type=int, default=220, help="số ứng viên tối đa mỗi lớp yếu (theo nguồn này)")
    ap.add_argument("--khac", type=int, default=70, help="số ứng viên tối đa mỗi lớp khác (theo nguồn này)")
    ap.add_argument("--toi_da_tac_gia", type=int, default=4)
    a = ap.parse_args(argv)
    ef.LOG = OUT / f"fetch_{a.nguon}.log"
    meta = OUT / f"ung_vien_{a.nguon}.csv"
    rows = []
    if meta.exists():
        with meta.open(encoding="utf-8-sig") as f:
            rows = list(csv.DictReader(f))
    seen_url = url_da_co() | {r["url_trang"] for r in rows}
    seen_sha = {r["sha256"] for r in rows}
    cam = tac_gia_cam()
    so = Counter()
    for r in rows:
        k, n = r["image_id"].rsplit("-", 1)
        so[k] = max(so[k], int(n))
    loai = "wm" if a.nguon == "wikimedia" else "inat"
    tag = "W" if loai == "wm" else "I"

    def luu():
        tmp = meta.with_suffix(".tmp")
        with tmp.open("w", encoding="utf-8-sig", newline="") as f:
            w = csv.DictWriter(f, fieldnames=COLS, extrasaction="ignore")
            w.writeheader()
            w.writerows(rows)
        tmp.replace(meta)

    for cid, nguon in NGUON.items():
        if a.chi and cid not in a.chi:
            continue
        con = [x for x in nguon if x[1] == loai]
        if not con:
            continue
        tran = a.yeu if cid in YEU else a.khac
        mine = [r for r in rows if r["class_id"] == cid]
        if len(mine) >= tran:
            continue
        per = Counter(r["nhom"] for r in mine)
        # chia đều chỉ tiêu cho các nguồn con
        chi_tieu = {x[0]: (tran - len(mine)) // len(con) + 1 for x in con}
        for khoa, _, q, p in con:
            try:
                if loai == "wm":
                    cands = ef.wm_candidates(q, chi_tieu[khoa] * 3, f"v2-{khoa}", rau_qua=True, sau=p)
                else:
                    cands = (inat_nhieu(q, chi_tieu[khoa] * 3, True) if p else []) + inat_nhieu(q, chi_tieu[khoa] * 3,
                                                                                              False)
            except Exception as e:
                ef.log(f"{cid}/{khoa}: lỗi API {type(e).__name__}: {e}")
                continue
            them = 0
            for c in cands:
                if them >= chi_tieu[khoa]:
                    break
                if c["url_trang"] in seen_url or per[c["nhom"]] >= a.toi_da_tac_gia:
                    continue
                seen_url.add(c["url_trang"])
                ten = {ten_chuan(c["tac_gia"]), ten_chuan(c["nhom"].split(":", 1)[-1]),
                       ten_chuan(c.get("_login", ""))} - {""}
                if ten & cam:
                    ef.log(f"{cid}/{khoa}: bỏ {c['url_trang']} (tác giả có trong dev_ext/test_ext/test_v2)")
                    continue
                try:
                    data = ef.get_bytes(c["url_anh"])
                    with Image.open(io.BytesIO(data)) as im:
                        im.load()
                        w, h = im.size
                        ph = f"{phash(im.convert('RGB')):016x}"
                except Exception as e:
                    ef.log(f"{cid}/{khoa}: bỏ {c['url_trang']} (tải/đọc lỗi {type(e).__name__})")
                    continue
                sha = hashlib.sha256(data).hexdigest()
                if min(w, h) < ef.MIN_SIDE or sha in seen_sha:
                    continue
                seen_sha.add(sha)
                pre = f"V2{tag}-{int(cid):02d}"
                so[pre] += 1
                iid = f"{pre}-{so[pre]:04d}"
                dst = OUT / a.nguon / f"{iid}.jpg"
                dst.parent.mkdir(parents=True, exist_ok=True)
                dst.write_bytes(data)
                rows.append({**c, "image_id": iid, "class_id": cid, "khoa": khoa, "ngay_tai": date.today().isoformat(),
                             "truy_van": str(q), "sha256": sha, "phash": ph, "rong": w, "cao": h,
                             "duong_dan": dst.relative_to(ROOT).as_posix()})
                per[c["nhom"]] += 1
                them += 1
                time.sleep(1.5 if loai == "wm" else 1.0)
            luu()
            ef.log(f"{cid}/{khoa}: +{them} ({a.nguon}; lớp {cid} có {sum(r['class_id'] == cid for r in rows)})")
    luu()


if __name__ == "__main__":
    main()
