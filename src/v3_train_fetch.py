"""v3: tải ứng viên ảnh TRAIN bổ sung cho 6 lớp (7, 16, 29, 15, 17, 30) từ Wikimedia, iNaturalist, Openverse/Flickr.

Người dùng cho phép Openverse/Flickr cho TRAIN ở v3 (docs/v3_log.md mục 0). Không dùng Open Images.
Giấy phép: Wikimedia CC0 / CC BY / CC BY-SA; iNaturalist CC0 / CC BY / CC BY-NC; Openverse (chỉ kết quả source = flickr)
CC0 / CC BY / CC BY-SA / CC BY-NC — như chính sách giấy phép train v2 (v2_log mục 2).
Bỏ ngay khi tải:
  - url_trang đã có trong external_metadata.csv, test_v2_metadata.csv, hoặc mọi ứng viên v2 (data/raw/v2_extra/ung_vien_*.csv);
  - tác giả (tên chuẩn hóa, tên đăng nhập iNaturalist, tên người dùng Flickr) có trong dev_ext / test_ext / test_v2.
Mỗi tác giả tối đa --toi_da_tac_gia ảnh mỗi lớp. Cạnh ngắn < 224 bỏ. Chỉ tìm bằng văn bản (danh mục / taxon / từ khóa).
Danh mục Wikimedia đã kiểm bằng API list=search ns 14 + categoryinfo (2026-12-09, docs/v3_log.md mục 1).
Ảnh: data/raw/v3_extra/<nguon>/<image_id>.jpg; ứng viên: data/raw/v3_extra/ung_vien_<nguon>.csv.
Chạy: python -I src/v3_train_fetch.py --nguon wikimedia|inaturalist|openverse [--chi 7 16] [--dot 2]
Đợt 2 (--dot 2, 2026-12-09): sau duyệt tay đợt 1 mọi lớp còn dưới mức prompt (7: 50; 15: 41; 16: 39; 17: 6; 29: 22;
30: 51) -> thêm danh mục Wikimedia (WM2, kiểm bằng API list=search ns 14 + categoryinfo) và từ khóa Openverse (OV2)
nhắm ảnh quả/củ/bó rau sống; tải thêm THEM2 ảnh mỗi lớp mỗi nguồn. Cùng quy tắc bỏ url/tác giả như đợt 1.
Đợt 3 (--dot 3): sau duyệt tay đợt 2 còn 7: 71; 15: 44; 16: 47; 17: 16; 29: 30 (30 đủ: 84) -> WM3, INAT3 (rau muống:
lá là phần ăn nên lấy cả ảnh cây), OV3. Đợt cuối; lớp nào vẫn thiếu thì ghi rõ trong docs/v3_log.md.
"""
import argparse
import csv
import hashlib
import sys
import time
from collections import Counter
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import external_fetch as ef  # noqa: E402
import test_v2_fetch as tf  # noqa: E402
from test_v2_fetch import ten_chuan  # noqa: E402
from v2_train_fetch import COLS, url_da_co  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "data/raw/v3_extra"
LOP = ("7", "16", "29", "15", "17", "30")

# (khóa nhóm, danh mục, độ sâu) — Wikimedia
WM = {
    "7": [("butternut", ["Cucurbita moschata bell group"], 1), ("moschata", ["Cucurbita moschata"], 0),
          ("kabocha", ["Cucurbita maxima buttercup type"], 0)],
    "16": [("khoai_lang", ["Sweet potatoes"], 2)],
    "29": [("nhan_ph", ["Longan in the Philippines"], 0)],
    "15": [("cu_cai", ["Daikon"], 1)],
    "17": [("rau_muong_ph", ["Ipomoea aquatica in the Philippines"], 0)],
    "30": [("vai", ["Litchi chinensis"], 1)],
}
# (khóa nhóm, taxon, chỉ ảnh có quả) — iNaturalist; chỉ các lớp mà v2 cho thấy ảnh iNat có ích
INAT = {"7": [("moschata_inat", 122869, True), ("maxima_inat", 122866, True)],
        "29": [("nhan_inat", 191503, True)], "30": [("vai_inat", 223964, True)]}
# (khóa nhóm, [từ khóa]) — Openverse/Flickr. Lớp 7: không dùng từ khóa "pumpkin" đơn lẻ (tránh bí ngô cam Halloween).
OV = {
    "7": [("ov_butternut", ["butternut squash", "butternut squash market", "Cucurbita moschata", "bí hồ lô"]),
          ("ov_kabocha", ["kabocha", "kabocha squash", "Cucurbita maxima", "kabocha market"]),
          ("ov_bi_do_chau_a", ["bí đỏ", "pumpkin market Vietnam", "squash market Asia", "pumpkin market Asia"])],
    "16": [("ov_khoai_lang", ["sweet potatoes", "sweet potato", "purple sweet potato", "sweet potatoes market",
                              "khoai lang", "sweet potato harvest", "japanese sweet potato", "sweet potatoes Vietnam"])],
    "29": [("ov_nhan", ["longan", "longan fruit", "longans", "longan market", "nhãn", "dimocarpus longan",
                        "longan Vietnam"])],
    "15": [("ov_cu_cai", ["daikon", "daikon radish", "white radish", "daikon market", "củ cải trắng", "mooli radish",
                          "radish market Asia"])],
    "17": [("ov_rau_muong", ["water spinach", "kangkong", "rau muống", "water spinach market", "ipomoea aquatica",
                             "morning glory vegetable"])],
    "30": [("ov_vai", ["lychee", "lychees", "lychee fruit", "litchi", "vải thiều", "lychee market"])],
}
TRAN = {"wikimedia": {"7": 90, "default": 60}, "inaturalist": {"7": 90, "default": 40},
        "openverse": {"7": 200, "default": 200}}
# Đợt 2. Danh mục (số tệp theo categoryinfo 2026-12-09): Ipomoea aquatica 145, Stacks of Chinese water spinach 7,
# Ipomoea aquatica harvest 2, Dimocarpus longan (fruit) 150, Dimocarpus longan 90, Lychees 85,
# Litchi chinensis (fruit) 49, Cucurbita maxima kabocha group 47.
WM2 = {
    "7": [("kabocha_wm2", ["Cucurbita maxima kabocha group"], 1)],
    "17": [("rau_muong_wm2", ["Ipomoea aquatica", "Stacks of Chinese water spinach", "Ipomoea aquatica harvest"], 0)],
    "29": [("nhan_qua_wm2", ["Dimocarpus longan (fruit)"], 1), ("nhan_wm2", ["Dimocarpus longan"], 0)],
    "30": [("vai_qua_wm2", ["Lychees", "Litchi chinensis (fruit)"], 1)],
}
OV2 = {
    "7": [("ov2_bi_do", ["butternut squash whole", "butternut squashes", "winter squash market", "squash farmers market",
                         "kabocha pumpkin", "green pumpkin", "japanese pumpkin", "pumpkin Vietnam market"])],
    "15": [("ov2_cu_cai", ["daikon radishes", "white radishes", "korean radish", "mu radish", "daikon farmers market",
                           "chinese radish", "lobak", "radish Vietnam"])],
    "16": [("ov2_khoai_lang", ["sweet potatoes farmers market", "sweet potato pile", "orange sweet potatoes", "camote",
                               "satsumaimo", "ubi jalar", "raw sweet potatoes", "sweet potato Vietnam market"])],
    "17": [("ov2_rau_muong", ["kangkung", "ong choy", "water spinach bunch", "water spinach vegetable", "kangkong market",
                              "rau muong", "water morning glory", "swamp cabbage", "pak boong", "water convolvulus"])],
    "29": [("ov2_nhan", ["longan fruits", "fresh longan", "longan bunch", "lamyai", "longan Thailand", "longan tree fruit",
                         "dragon eye fruit", "longans market"])],
    "30": [("ov2_vai", ["lychee fruits", "fresh lychee", "lychees market", "litchi fruit", "lychee bunch", "lychee tree",
                        "lychee Vietnam"])],
}
THEM2 = {"wikimedia": {"7": 40, "17": 100, "29": 120, "30": 80},
         "openverse": {"7": 200, "15": 150, "16": 150, "17": 250, "29": 200, "30": 120}}
# Đợt 3. Danh mục (list=search ns 14, 2026-12-09): Honeynut squash; White radishes; Raphanus sativus var.
# longipinnatus; Miura daikon; Labanos. iNat 164077 = Ipomoea aquatica (taxon v2 đã dùng; bỏ url đã gặp).
WM3 = {"7": [("honeynut_wm3", ["Honeynut squash"], 0)],
       "15": [("cu_cai_wm3", ["White radishes", "Raphanus sativus var. longipinnatus", "Miura daikon", "Labanos"], 0)]}
INAT3 = {"17": [("rau_muong_inat3", 164077, False)]}
OV3 = {
    "7": [("ov3_bi_do", ["butternut", "squash harvest", "squash pile", "green squash", "kabocha squash whole",
                         "pumpkins Japan market", "bí ngô"])],
    "15": [("ov3_cu_cai", ["daikon harvest", "white radish harvest", "daikon field", "japanese radish",
                           "white radish market", "mooli"])],
    "16": [("ov3_khoai_lang", ["sweet potato harvest field", "sweet potatoes pile", "purple sweet potatoes",
                               "sweet potatoes crate", "sweet potato farm", "japanese sweet potatoes market"])],
    "17": [("ov3_rau_muong", ["water spinach farm", "water spinach harvest", "morning glory vegetable market",
                              "kangkong vegetable", "pak bung", "water spinach Cambodia"])],
    "29": [("ov3_nhan", ["longan harvest", "longan orchard", "longan fruit tree", "longan Vietnam market",
                         "longan Taiwan", "longan China market"])],
}
THEM3 = {"wikimedia": {"7": 30, "15": 80}, "inaturalist": {"17": 150},
         "openverse": {"7": 150, "15": 150, "16": 150, "17": 150, "29": 150}}
BANG_DOT = {2: ({"wikimedia": WM2, "openverse": OV2}, THEM2),
            3: ({"wikimedia": WM3, "inaturalist": INAT3, "openverse": OV3}, THEM3)}


def dot_cua(khoa):
    """Số đợt tải của một khóa nhóm (1, 2, 3)."""
    for d, (bang, _) in BANG_DOT.items():
        if any(khoa == x[0] for b in bang.values() for xs in b.values() for x in xs):
            return d
    return 1


def tac_gia_cam():
    """Tên tác giả / nhóm (chuẩn hóa) của dev_ext, test_ext, test_v2 (mọi ứng viên test_v2, kể cả bị loại)."""
    cam = tf.tac_gia_cam()
    with (ROOT / "data_meta/test_v2_metadata.csv").open(encoding="utf-8-sig") as f:
        for r in csv.DictReader(f):
            cam.add(ten_chuan(r["tac_gia"]))
            cam.add(ten_chuan(r["nhom"].split(":", 1)[-1]))
    return cam - {"", "không rõ"}


def url_v2():
    out = set()
    for p in (ROOT / "data/raw/v2_extra").glob("ung_vien_*.csv"):
        with p.open(encoding="utf-8-sig") as f:
            out |= {r["url_trang"] for r in csv.DictReader(f)}
    return out


def inat_moi(tid, n, chi_qua, seen_url, trang_toi_da=40):
    """iNaturalist như v2_train_fetch.inat_nhieu nhưng bỏ url đã gặp NGAY khi gom (v2 đã dùng hết 10 trang đầu) và đi
    tới trang_toi_da trang (per_page 100, order_by votes)."""
    loc = "&term_id=12&term_value_id=14" if chi_qua else ""
    out = []
    for page in range(1, trang_toi_da + 1):
        d = ef.get_json(f"https://api.inaturalist.org/v1/observations?taxon_id={tid}&quality_grade=research"
                        f"&photo_license=cc0,cc-by,cc-by-nc&per_page=100&page={page}&order_by=votes{loc}")
        for o in d.get("results", []):
            for ph in o.get("photos", [])[:1]:
                lic = ef.INAT_LIC.get(ph.get("license_code") or "")
                dim = ph.get("original_dimensions") or {}
                if not lic or min(dim.get("width", 0), dim.get("height", 0)) < ef.MIN_SIDE or o.get("uri") in seen_url:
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


def ov_ung_vien(qs, n, so_trang, cho):
    """Openverse: lần lượt từng từ khóa, mỗi lượt một trang. -> dict như ứng viên Wikimedia/iNat."""
    lic = ["cc0", "by", "by-sa", "by-nc"]
    out, seen = [], set()
    for trang in range(1, so_trang + 1):
        for q in qs:
            if len(out) >= n:
                return out
            try:
                d = tf.ov_tim(q, lic, trang)
            except Exception as e:
                ef.log(f"Openverse lỗi '{q}' trang {trang}: {type(e).__name__}: {e}")
                continue
            time.sleep(cho)
            for x in d.get("results", []):
                u = x.get("foreign_landing_url") or ""
                if x.get("source") != "flickr" or not u or u in seen or not x.get("url"):
                    continue
                seen.add(u)
                gp = tf.OV_LIC.get((x.get("license") or "").lower())
                if gp is None:
                    continue
                gp = gp if gp == "CC0" else f"{gp} {x.get('license_version') or ''}".strip()
                tg = x.get("creator") or "không rõ"
                tg_url = x.get("creator_url") or ""
                user = tg_url.rstrip("/").rsplit("/", 1)[-1].lower() if tg_url else ""
                out.append({"url_trang": u, "url_anh": x["url"], "tac_gia": tg[:200], "giay_phep": gp,
                            "nhom": "flickr:" + (user or ten_chuan(tg)), "nguon": "openverse_flickr",
                            "danh_muc": f"openverse q={q}", "_login": user, "_q": q})
    return out


def main(argv=None):
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--nguon", required=True, choices=["wikimedia", "inaturalist", "openverse"])
    ap.add_argument("--chi", nargs="*")
    ap.add_argument("--toi_da_tac_gia", type=int, default=4)
    ap.add_argument("--so_trang", type=int, default=12, help="Openverse: số trang tối đa mỗi từ khóa")
    ap.add_argument("--cho", type=float, default=4.0, help="Openverse: giây chờ giữa hai lần gọi API")
    ap.add_argument("--dot", type=int, default=1, choices=[1, 2, 3])
    a = ap.parse_args(argv)
    OUT.mkdir(parents=True, exist_ok=True)
    ef.LOG = OUT / f"fetch_{a.nguon}.log"
    tf.LOG = ef.LOG
    meta = OUT / f"ung_vien_{a.nguon}.csv"
    rows = []
    if meta.exists():
        with meta.open(encoding="utf-8-sig") as f:
            rows = list(csv.DictReader(f))
    seen_url = url_da_co() | url_v2() | {r["url_trang"] for r in rows}
    seen_sha = {r["sha256"] for r in rows}
    cam = tac_gia_cam()
    so = Counter()
    for r in rows:
        k, n = r["image_id"].rsplit("-", 1)
        so[k] = max(so[k], int(n))
    tag = {"wikimedia": "W", "inaturalist": "I", "openverse": "O"}[a.nguon]
    bang = {"wikimedia": WM, "inaturalist": INAT, "openverse": OV}[a.nguon]
    if a.dot > 1:
        bang = BANG_DOT[a.dot][0].get(a.nguon, {})

    def luu():
        tmp = meta.with_suffix(".tmp")
        with tmp.open("w", encoding="utf-8-sig", newline="") as f:
            w = csv.DictWriter(f, fieldnames=COLS, extrasaction="ignore")
            w.writeheader()
            w.writerows(rows)
        tmp.replace(meta)

    for cid in LOP:
        if (a.chi and cid not in a.chi) or cid not in bang:
            continue
        mine = [r for r in rows if r["class_id"] == cid]
        tran = (TRAN[a.nguon].get(cid, TRAN[a.nguon]["default"]) if a.dot == 1
                else len([r for r in mine if dot_cua(r["khoa"]) != a.dot]) + BANG_DOT[a.dot][1][a.nguon][cid])
        if len(mine) >= tran:
            continue
        per = Counter(r["nhom"] for r in mine)
        con = bang[cid]
        chi_tieu = {x[0]: (tran - len(mine)) // len(con) + 1 for x in con}
        for x in con:
            khoa = x[0]
            try:
                if a.nguon == "wikimedia":
                    cands = ef.wm_candidates(x[1], chi_tieu[khoa] * 3, f"v3-{khoa}", rau_qua=True, sau=x[2])
                elif a.nguon == "inaturalist":
                    cands = inat_moi(x[1], chi_tieu[khoa] * 4, True, seen_url) if x[2] else []
                    cands += inat_moi(x[1], chi_tieu[khoa] * 4, False, seen_url)  # như v2: có quả trước, rồi tất cả
                else:
                    cands = ov_ung_vien(x[1], chi_tieu[khoa] * 3, a.so_trang, a.cho)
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
                kq = tf.tai_anh(c["url_anh"])
                if isinstance(kq, str):
                    ef.log(f"{cid}/{khoa}: bỏ {c['url_trang']} ({kq})")
                    continue
                data, w, h, ph = kq
                sha = hashlib.sha256(data).hexdigest()
                if sha in seen_sha:
                    continue
                seen_sha.add(sha)
                pre = f"V3{tag}-{int(cid):02d}"
                so[pre] += 1
                iid = f"{pre}-{so[pre]:04d}"
                dst = OUT / a.nguon / f"{iid}.jpg"
                dst.parent.mkdir(parents=True, exist_ok=True)
                dst.write_bytes(data)
                rows.append({**c, "image_id": iid, "class_id": cid, "khoa": khoa, "ngay_tai": date.today().isoformat(),
                             "truy_van": c.get("_q") or str(x[1]), "sha256": sha, "phash": ph, "rong": w, "cao": h,
                             "duong_dan": dst.relative_to(ROOT).as_posix()})
                per[c["nhom"]] += 1
                them += 1
                time.sleep(1.5 if a.nguon == "wikimedia" else 0.7)
            luu()
            ef.log(f"{cid}/{khoa}: +{them} ({a.nguon}; lớp {cid} có {sum(r['class_id'] == cid for r in rows)})")
    luu()


if __name__ == "__main__":
    main()
