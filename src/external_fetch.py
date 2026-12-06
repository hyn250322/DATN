"""Tải tập ảnh NGOÀI (dev_ext + test_ext) từ nguồn độc lập với 5 bộ Kaggle đã dùng cho train/val.

Nguồn theo thứ tự ưu tiên (quyết định người dùng):
  1. Wikimedia Commons API: chỉ CC0, CC BY, CC BY-SA (bỏ GFDL, public domain không phải CC0, mọi giấy phép khác).
     Lấy theo DANH MỤC (Category:<loại> + danh mục con tới độ sâu 2), không tìm từ khóa (người dùng yêu cầu 06/12/2026:
     bớt sơ đồ và ảnh lẫn lộn). Chỉ lọc bằng quy tắc không liên quan nhãn: tên danh mục con, tên tệp (svg, sơ đồ,
     bản vẽ...), định dạng, kích thước, trùng lặp. KHÔNG dùng mô hình để lọc hay xếp hạng trước khi người dùng duyệt.
  2. iNaturalist API: ảnh của quan sát research-grade, giấy phép ảnh CC0, CC BY, CC BY-NC (ghi rõ từng ảnh).
Không cào Google/Bing; User-Agent chung, không ghi email. Tên trường API đã kiểm bằng gọi thử (xem docs/PROGRESS.md).

Mỗi mục tiêu (30 lớp + các loại ngoài phạm vi) lấy tới --ung_vien ứng viên (dư so với 20 để còn đủ sau lọc trùng và
người dùng duyệt), mỗi tác giả tối đa --toi_da_tac_gia ảnh. Bỏ ảnh cạnh ngắn < 224 px. Ảnh lưu ở
data/raw/external/<nguon>/<image_id>.<đuôi>; metadata ghi data_meta/external_metadata.csv (utf-8-sig). Chạy lại: bỏ qua
ảnh đã có (theo url_trang), tiếp tục phần còn thiếu.

Chạy: python -I src/external_fetch.py [--chi 1 2 oos_buoi] [--ung_vien 30]
"""
import argparse
import csv
import hashlib
import html
import io
import json
import re
import sys
import time
import urllib.parse
import urllib.request
from datetime import date
from pathlib import Path

from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
from dedupe import phash  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
OUT_DIR = ROOT / "data/raw/external"
META = ROOT / "data_meta/external_metadata.csv"
LOG = ROOT / "data/raw/external/fetch.log"
UA = "DATN-rau-cu-qua-dataset-builder/0.1 (academic thesis project)"
# iiurlwidth=960: một trong các cỡ chuẩn của Wikimedia (https://www.mediawiki.org/wiki/Common_thumbnail_sizes);
# cỡ không chuẩn hoặc tệp gốc bị giới hạn tốc độ (HTTP 429).
MIN_SIDE = 224
COLS = ["image_id", "class_id", "mo_ta_oos", "muc_gan", "dang_anh", "nguon", "url_trang", "url_anh", "tac_gia",
        "giay_phep", "ngay_tai", "sha256", "phash", "rong", "cao", "nhom", "tu_khoa", "duong_dan", "trang_thai", "ly_do",
        "split_ext", "danh_muc"]

# (khóa, class_id hoặc "oos", mô tả oos, mức gần, truy vấn Wikimedia, tên khoa học cho iNaturalist hoặc None)
# Truy vấn nhắm ảnh sản phẩm (quả/củ đã thu hoạch) hơn là cây ngoài đồng; người dùng duyệt lại bằng contact sheet.
# (khóa, class_id|oos, mô tả OOS, mức gần/xa, danh mục Wikimedia Commons, tên khoa học iNaturalist).
# Tên danh mục đã kiểm bằng API (list=search namespace 14 + categoryinfo), 06/12/2026; không đoán. Với loài cây, dùng
# danh mục quả ("... (fruit)" hoặc tên thường như "Durian") thay cho danh mục loài (nhiều ảnh cây, hoa, lá).
MUC_TIEU = [
    ("1", "1", "", "", ["Tomatoes"], "Solanum lycopersicum"),
    ("2", "2", "", "", ["Carrots"], None),
    ("3", "3", "", "", ["Potatoes"], None),
    ("4", "4", "", "", ["Onions", "Red onions"], None),
    ("5", "5", "", "", ["Garlic"], None),
    ("6", "6", "", "", ["Cucumbers"], "Cucumis sativus"),
    ("7", "7", "", "", ["Pumpkins"], None),
    ("8", "8", "", "", ["Cabbage", "Brassica oleracea var. capitata", "Brassica oleracea var. capitata f. alba"], None),
    ("9", "9", "", "", ["Broccoli"], None),
    ("10", "10", "", "", ["Cauliflower"], None),
    ("11", "11", "", "", ["Eggplant", "Solanum melongena (fruit)"], "Solanum melongena"),
    ("12", "12", "", "", ["Chili peppers"], None),
    ("13", "13", "", "", ["Momordica charantia (fruit)", "Bitter melon"], "Momordica charantia"),
    ("14", "14", "", "", ["Lagenaria siceraria", "Upo"], "Lagenaria siceraria"),
    ("15", "15", "", "", ["Daikon"], None),
    ("16", "16", "", "", ["Sweet potatoes"], None),
    ("17", "17", "", "", ["Ipomoea aquatica"], "Ipomoea aquatica"),
    ("18", "18", "", "", ["Bananas"], None),
    ("19", "19", "", "", ["Oranges", "Orange fruit"], None),
    ("20", "20", "", "", ["Mango"], "Mangifera indica"),
    ("21", "21", "", "", ["Citrullus lanatus (fruit)"], None),
    ("22", "22", "", "", ["Pitaya"], "Selenicereus undatus"),
    ("23", "23", "", "", ["Pineapples"], None),
    ("24", "24", "", "", ["Papaya", "Carica papaya (fruit)"], "Carica papaya"),
    ("25", "25", "", "", ["Guava"], "Psidium guajava"),
    ("26", "26", "", "", ["Rambutan", "Nephelium lappaceum (fruit)"], "Nephelium lappaceum"),
    ("27", "27", "", "", ["Jackfruit", "Artocarpus heterophyllus (fruit)"], "Artocarpus heterophyllus"),
    ("28", "28", "", "", ["Durian"], None),
    ("29", "29", "", "", ["Dimocarpus longan (fruit)"], "Dimocarpus longan"),
    ("30", "30", "", "", ["Lychees"], "Litchi chinensis"),
    # ngoài phạm vi gần (rau củ quả khác, nhiều loại giống các lớp)
    ("oos_buoi", "oos", "bưởi", "gan", ["Pomelos"], "Citrus maxima"),
    ("oos_quyt", "oos", "quýt", "gan", ["Tangerines", "Citrus unshiu group"], None),
    ("oos_chanh", "oos", "chanh", "gan", ["Limes"], None),
    ("oos_mang_cut", "oos", "măng cụt", "gan", ["Mangosteen"], "Garcinia mangostana"),
    ("oos_bon_bon", "oos", "bòn bon", "gan", ["Lansium domesticum"], "Lansium parasiticum"),
    ("oos_hong_xiem", "oos", "hồng xiêm", "gan", ["Sapodilla"], "Manilkara zapota"),
    ("oos_na", "oos", "na", "gan", ["Annona squamosa (fruit)", "Sugar-apple"], "Annona squamosa"),
    ("oos_bi_ngoi", "oos", "bí ngòi", "gan", ["Cucurbita pepo zucchini group"], None),
    ("oos_muop", "oos", "mướp", "gan", ["Luffa aegyptiaca", "Luffa acutangula"], "Luffa aegyptiaca"),
    ("oos_su_su", "oos", "su su", "gan", ["Sicyos edulis"], "Sicyos edulis"),
    ("oos_bi_dao", "oos", "bí đao", "gan", ["Benincasa hispida"], "Benincasa hispida"),
    ("oos_khoai_mon", "oos", "khoai môn", "gan", ["Colocasia esculenta roots"], None),
    ("oos_cu_den", "oos", "củ dền", "gan", ["Beetroot"], None),
    ("oos_gung", "oos", "gừng", "gan", ["Ginger"], None),
    ("oos_ot_chuong", "oos", "ớt chuông", "gan", ["Bell peppers", "Red bell peppers", "Green bell peppers"], None),
    # ngoài phạm vi xa (không phải rau củ quả)
    ("oos_ban_tay", "oos", "bàn tay", "xa", ["Close-up photographs of human hands"], None),
    ("oos_dia_com", "oos", "đĩa cơm", "xa", ["Cooked rice", "White rice", "Steamed rice"], None),
    ("oos_tui_nilon", "oos", "túi nilon", "xa", ["Plastic bags"], None),
    ("oos_quay_cho", "oos", "quầy chợ trống", "xa", ["Market stalls", "Market stands"], None),
]


def _mo(url, timeout, lan=4):
    """GET có User-Agent chung; gặp 429 thì chờ theo Retry-After (tối đa 11 phút) rồi thử lại."""
    import urllib.error
    for k in range(lan):
        req = urllib.request.Request(url, headers={"User-Agent": UA})
        try:
            with urllib.request.urlopen(req, timeout=timeout) as r:
                return r.read()
        except urllib.error.HTTPError as e:
            if e.code != 429 or k == lan - 1:
                raise
            cho = min(int(e.headers.get("Retry-After") or 120), 660)
            log(f"429 từ máy chủ, chờ {cho}s rồi thử lại ({k + 1}/{lan - 1})")
            time.sleep(cho)


def get_json(url):
    return json.loads(_mo(url, 60))


def get_bytes(url):
    return _mo(url, 90)


def strip_html(s):
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", s or ""))).strip()


def wm_license_ok(short):
    """Chỉ CC0, CC BY x, CC BY-SA x (theo LicenseShortName của Commons)."""
    s = (short or "").strip()
    return s.upper().startswith("CC0") or bool(re.match(r"^CC BY(-SA)? \d", s, re.I))


API = "https://commons.wikimedia.org/w/api.php?format=json&maxlag=5&"
# Quy tắc lọc KHÔNG dựa vào nhãn hay mô hình (người dùng yêu cầu 06/12/2026): chỉ theo tên danh mục / tên tệp.
# Danh mục con bỏ qua: tranh vẽ, biểu tượng, sơ đồ, bệnh hại, động vật, cây/hoa/lá, món ăn, chế biến...
LOAI_DANH_MUC_CHUNG = r"art|arts|in art|paintings?|drawings?|illustrations?|svg|icons?|logos?|diagrams?|maps?|heraldry|" \
    r"stamps?|pronunciation|named after|shaped|cartoons?|clip ?art|emoji|posters?|sculptures?|symbol|stereotype|" \
    r"low quality|by country|textures?|songs?|members|website|surname|records|typhoon|signs"
LOAI_DANH_MUC_RAU_QUA = r"people|scarecrows?|festivals?|diseases?|disorders?|virus|pests?|insects?|animals?|ants|" \
    r"lepidoptera|houseflies|mutations?|microscop\w*|pollen|seedlings?|sprouts|seeds?|flowers?|leaves|leaf|trees?|" \
    r"trunks|plantations?|fields?|cultivation|production|processing|harvest|juice|soups?|salads?|dish|dishes|food|" \
    r"cakes?|pies?|cooked|fried|stuffed|dried|pickled|sauces?|recipes?|botanical|watercolors|pomological|" \
    r"germinated|park|island|with other|plates?|videos?|museums?|historical|history|appliances|beverages?|drinks?|"     r"meta-analysis|and stick|on roads|wine|oil|powder|chips|candy|candies|jam|ice cream"
RE_DM_CHUNG = re.compile(rf"\b({LOAI_DANH_MUC_CHUNG})\b", re.I)
RE_DM_RAU_QUA = re.compile(rf"\b({LOAI_DANH_MUC_RAU_QUA})\b", re.I)
# Tên tệp bỏ qua: hình vẽ / sơ đồ / bản in / trang sách (không phải ảnh chụp).
RE_TEP_BO = re.compile(r"\b(svg|diagram|chart|map|logo|icon|drawing|illustration|painting|plate \d+|pl\. ?\d+|herbarium|"
                       r"stamp|coat of arms|botanical|watercolou?r|pomolog\w*|sketch|clipart|cartoon|poster|lithograph|"
                       r"engraving|tafel|tab\. ?\d+|page \d+|scan)\b", re.I)
SO_DANH_MUC_TOI_DA = 30


TU_CHUNG = {"fruit", "fruits", "var", "group", "the", "and", "with", "from"}


def goc_tu(goc):
    """Gốc từ (5 chữ đầu) của các từ có nghĩa trong tên danh mục gốc: ["Tomatoes"] -> {"tomat"}."""
    tu = set()
    for g in goc:
        for w in re.findall(r"[a-zà-ỹ]+", g.lower()):
            if len(w) >= 4 and w not in TU_CHUNG:
                tu.add(w[:5])
    return tu


def danh_muc_bo(ten, rau_qua=True, goc=None):
    """True nếu danh mục con bị bỏ theo tên (không xét nội dung ảnh). Với rau quả, danh mục con phải chứa từ của danh mục
    gốc (vd. "Cherry tomato" dưới "Tomatoes"), để không lan sang loài khác ("Shallot" dưới "Onions")."""
    if RE_DM_CHUNG.search(ten) or (rau_qua and RE_DM_RAU_QUA.search(ten)):
        return True
    if rau_qua and goc:
        tu = {w[:5] for w in re.findall(r"[a-zà-ỹ]+", ten.lower()) if len(w) >= 4}
        return not (tu & goc_tu(goc))
    return False


def tep_bo(ten):
    return bool(RE_TEP_BO.search(ten))


def wm_thanh_vien(cat):
    """-> (tệp, danh mục con) của Category:<cat> (tối đa 2000 tệp)."""
    files, subs, cont = [], [], {}
    for _ in range(4):
        u = API + urllib.parse.urlencode({"action": "query", "list": "categorymembers", "cmtitle": f"Category:{cat}",
                                          "cmtype": "file|subcat", "cmlimit": 500, **cont})
        d = get_json(u)
        for m in d.get("query", {}).get("categorymembers", []):
            (files if m["ns"] == 6 else subs).append(m["title"])
        if "continue" not in d:
            break
        cont = d["continue"]
        time.sleep(1.0)
    return files, [x[len("Category:"):] for x in subs]


def wm_tep_theo_danh_muc(goc, rau_qua=True, sau=2):
    """Duyệt danh mục gốc và danh mục con tới độ sâu `sau` -> {tên tệp: danh mục đầu tiên chứa nó}, danh sách danh mục."""
    tep, da_xet, hang = {}, [], [(c, 0) for c in goc]
    while hang and len(da_xet) < SO_DANH_MUC_TOI_DA:
        cat, d = hang.pop(0)
        if cat in da_xet:
            continue
        da_xet.append(cat)
        files, subs = wm_thanh_vien(cat)
        for f in files:
            tep.setdefault(f, cat)
        if d < sau:
            hang += [(x, d + 1) for x in subs if not danh_muc_bo(x, rau_qua, goc)]
        time.sleep(1.0)
    return tep, da_xet


def wm_candidates(goc, limit, khoa, rau_qua=True, sau=2, bo_ten=None):
    """Ứng viên Wikimedia Commons lấy theo danh mục: trộn tệp bằng seed cố định theo khóa, rồi đọc giấy phép theo lô 50.
    -> dict(url_trang, url_anh, tac_gia, giay_phep, nhom, danh_muc)."""
    import random
    tep, da_xet = wm_tep_theo_danh_muc(goc, rau_qua, sau)
    ten = sorted(t for t in tep if not tep_bo(t) and re.search(r"\.(jpe?g|png)$", t, re.I)
                 and not (bo_ten and bo_ten.search(t)))
    random.Random(f"{khoa}-42").shuffle(ten)
    log(f"{khoa}: {len(da_xet)} danh mục ({', '.join(da_xet[:8])}{'...' if len(da_xet) > 8 else ''}), "
        f"{len(tep)} tệp, {len(ten)} tệp ảnh sau lọc tên")
    out = []
    for s in range(0, len(ten), 50):
        lo = ten[s:s + 50]
        u = API + urllib.parse.urlencode({"action": "query", "titles": "|".join(lo), "prop": "imageinfo",
                                          "iiprop": "url|size|mime|extmetadata", "iiurlwidth": 960,
                                          "iiextmetadatafilter": "LicenseShortName|Artist|LicenseUrl"})
        pages = {p["title"]: p for p in get_json(u).get("query", {}).get("pages", {}).values()}
        for t in lo:  # giữ thứ tự đã trộn
            p = pages.get(t)
            ii = ((p or {}).get("imageinfo") or [{}])[0]
            em = ii.get("extmetadata", {})
            lic = em.get("LicenseShortName", {}).get("value", "")
            if ii.get("mime") not in ("image/jpeg", "image/png") or not wm_license_ok(lic):
                continue
            if min(ii.get("width", 0), ii.get("height", 0)) < MIN_SIDE:
                continue
            tac = strip_html(em.get("Artist", {}).get("value", "")) or "không rõ"
            out.append({"url_trang": ii.get("descriptionurl", ""), "url_anh": ii.get("thumburl") or ii.get("url"),
                        "tac_gia": tac[:200], "giay_phep": lic, "nhom": "wm:" + tac.lower()[:80], "nguon": "wikimedia",
                        "danh_muc": tep[t]})
        if len(out) >= limit:
            break
        time.sleep(1.0)
    return out


INAT_LIC = {"cc0": "CC0", "cc-by": "CC BY", "cc-by-nc": "CC BY-NC"}
_taxon_cache = {}


def inat_taxon(name):
    if name not in _taxon_cache:
        d = get_json("https://api.inaturalist.org/v1/taxa?q=" + urllib.parse.quote(name) + "&per_page=10")
        ids = [t["id"] for t in d.get("results", []) if t.get("name", "").lower() == name.lower()]
        _taxon_cache[name] = ids[0] if ids else None
        time.sleep(1.0)
    return _taxon_cache[name]


# Bổ sung iNaturalist cho lớp thiếu ảnh sau duyệt (người dùng yêu cầu 07/12/2026). taxon_id tra bằng /v1/taxa:
# - 15: iNat không có Raphanus sativus var. longipinnatus -> dùng Raphanus raphanistrum sativus (995125, củ cải nói chung).
# - 19: "Citrus sinensis" trên iNat trả về Citrus × aurantium (331122, gộp cả cam chua/cam đắng).
# uu_tien_qua: lấy trước quan sát có chú thích "Flowers and Fruits" = "Fruits or Seeds" (term_id=12, term_value_id=14,
# kiểm qua /v1/controlled_terms), rồi mới đến quan sát khác. Không dùng cho 15, 17 (phần ăn được là củ / lá).
INAT_BO_SUNG = {
    "15": (995125, False), "17": (164077, False), "7": (122869, True),
    "14": (164415, True), "18": (62911, True), "19": (331122, True),
}


# Bổ sung Wikimedia lần 2 cho lớp 15 (người dùng yêu cầu 07/12/2026). Kiểm bằng API: "Daikon" có 154 tệp + 14 danh mục
# con; "Raphanus sativus var. longipinnatus" tồn tại nhưng rỗng; "Mooli", "Radishes (white)" không tồn tại. Danh mục con
# của Daikon chỉ lấy các giống củ (Miura, Miyashige, Nerima, Sakurajima); bỏ món ăn / dạng chế biến (Takuan, Daikon
# oroshi, Kiriboshi, Kaiware, Buri daikon, Bettarazuke, Daikotaki, Moriguchizuke, Lady Salad, Daikon in art).
# Duyệt không đệ quy (sau=0). Tên tệp có từ chỉ hoa / ruộng / củ cải đỏ / món ăn thì bỏ (lọc theo tên, không theo nội dung).
WM_BO_SUNG = {
    "15": (["Daikon", "Raphanus sativus var. longipinnatus", "Miura daikon", "Miyashige Daikon", "Nerima Daikon",
            "Sakurajima radish"],
           re.compile(r"flower|blossom|bloom|field|farm|garden|plant|seedling|sprout|seed|leaf|leaves|red|pink|purple|"
                      r"pickl|takuan|oroshi|grated|dish|soup|cook|oden|stew|salad|sushi|dried|kiriboshi|kaiware|"
                      r"花|畑|漬", re.I)),
}


def inat_candidates(sci, limit, taxon_id=None, chi_qua=False):
    tid = taxon_id or inat_taxon(sci)
    if tid is None:
        return []
    loc = "&term_id=12&term_value_id=14" if chi_qua else ""
    out = []
    for page in (1, 2, 3):
        d = get_json(f"https://api.inaturalist.org/v1/observations?taxon_id={tid}&quality_grade=research"
                     f"&photo_license=cc0,cc-by,cc-by-nc&per_page=50&page={page}&order_by=votes{loc}")
        for o in d.get("results", []):
            for ph in o.get("photos", [])[:1]:  # ảnh đầu của mỗi quan sát
                lic = INAT_LIC.get(ph.get("license_code") or "")
                dim = ph.get("original_dimensions") or {}
                if not lic or min(dim.get("width", 0), dim.get("height", 0)) < MIN_SIDE:
                    continue
                login = (o.get("user") or {}).get("login", "")
                out.append({"url_trang": o.get("uri", ""), "url_anh": ph["url"].replace("/square.", "/large."),
                            "tac_gia": strip_html(ph.get("attribution", ""))[:200], "giay_phep": lic,
                            "nhom": "inat:" + login.lower(), "nguon": "inaturalist"})
        if len(out) >= limit or len(d.get("results", [])) < 50:
            break
        time.sleep(1.0)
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


def log(msg):
    print(msg, flush=True)
    LOG.parent.mkdir(parents=True, exist_ok=True)
    with LOG.open("a", encoding="utf-8") as f:
        f.write(time.strftime("%Y-%m-%d %H:%M:%S ") + msg + "\n")


def main(argv=None):
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--chi", nargs="*", help="chỉ chạy các khóa này (vd. 1 2 oos_buoi)")
    ap.add_argument("--ung_vien", type=int, default=30, help="số ứng viên tối đa mỗi lớp")
    ap.add_argument("--ung_vien_oos", type=int, default=10, help="số ứng viên tối đa mỗi loại ngoài phạm vi")
    ap.add_argument("--toi_da_tac_gia", type=int, default=3)
    ap.add_argument("--bo_sung_wm", type=int, default=0,
                    help="chỉ lấy thêm N ảnh Wikimedia theo WM_BO_SUNG cho mỗi khóa (dùng kèm --chi)")
    ap.add_argument("--bo_sung_inat", type=int, default=0,
                    help="chỉ lấy thêm N ảnh iNaturalist cho mỗi khóa trong INAT_BO_SUNG (dùng kèm --chi)")
    args = ap.parse_args(argv)
    rows = read_meta()
    seen_url = {r["url_trang"] for r in rows}
    seen_sha = {r["sha256"] for r in rows if r["sha256"]}
    next_no = {}
    for r in rows:
        k = r["image_id"].rsplit("-", 1)[0]
        next_no[k] = max(next_no.get(k, 0), int(r["image_id"].rsplit("-", 1)[1]))
    hom_nay = date.today().isoformat()
    for key, cid, mo_ta, gan, goc, sci in MUC_TIEU:
        if args.chi and key not in args.chi:
            continue
        lim = args.ung_vien if cid != "oos" else args.ung_vien_oos
        mine = [r for r in rows if r["tu_khoa"] == key]
        if args.bo_sung_wm:
            if key not in WM_BO_SUNG:
                log(f"{key}: không có trong WM_BO_SUNG, bỏ qua")
                continue
            lim = len(mine) + args.bo_sung_wm
        elif args.bo_sung_inat:
            if key not in INAT_BO_SUNG:
                log(f"{key}: không có trong INAT_BO_SUNG, bỏ qua")
                continue
            lim = len(mine) + args.bo_sung_inat
        if len(mine) >= lim:
            log(f"{key}: đã có {len(mine)}, bỏ qua")
            continue
        try:
            if args.bo_sung_wm:
                dm, bo_ten = WM_BO_SUNG[key]
                cands = wm_candidates(dm, args.bo_sung_wm * 4, f"{key}b", sau=0, bo_ten=bo_ten)
            elif args.bo_sung_inat:
                tid, uu_tien_qua = INAT_BO_SUNG[key]
                n = args.bo_sung_inat * 4
                cands = (inat_candidates(None, n, tid, chi_qua=True) if uu_tien_qua else []) \
                    + inat_candidates(None, n, tid)
                log(f"{key}: iNaturalist taxon {tid}, {len(cands)} ứng viên"
                    + (" (có chú thích quả xếp trước)" if uu_tien_qua else ""))
            else:
                cands = wm_candidates(goc, lim * 3, key, rau_qua=gan != "xa")
                if sci:
                    cands += inat_candidates(sci, lim * 3)
        except Exception as e:  # mạng lỗi: ghi log, sang mục sau
            log(f"{key}: lỗi API {type(e).__name__}: {e}")
            continue
        per_group = {}
        for r in mine:
            per_group[r["nhom"]] = per_group.get(r["nhom"], 0) + 1
        prefix = f"EXT-{'OOS' if cid == 'oos' else int(cid):0>2}"
        added = 0
        for c in cands:
            if len(mine) + added >= lim:
                break
            if c["url_trang"] in seen_url or per_group.get(c["nhom"], 0) >= args.toi_da_tac_gia:
                continue
            seen_url.add(c["url_trang"])
            try:
                data = get_bytes(c["url_anh"])
                with Image.open(io.BytesIO(data)) as im:
                    im.load()
                    w, h = im.size
                    fmt = (im.format or "").lower()
                    ph = f"{phash(im.convert('RGB')):016x}"
            except Exception as e:
                log(f"{key}: bỏ {c['url_trang']} (tải/đọc lỗi {type(e).__name__}: {e})")
                continue
            if min(w, h) < MIN_SIDE:
                continue
            sha = hashlib.sha256(data).hexdigest()
            if sha in seen_sha:
                continue
            seen_sha.add(sha)
            next_no[prefix] = next_no.get(prefix, 0) + 1
            iid = f"{prefix}-{next_no[prefix]:04d}"
            ext = {"jpeg": "jpg", "png": "png"}.get(fmt, "jpg")
            dst = OUT_DIR / c["nguon"] / f"{iid}.{ext}"
            dst.parent.mkdir(parents=True, exist_ok=True)
            dst.write_bytes(data)
            rows.append({**c, "image_id": iid, "class_id": cid, "mo_ta_oos": mo_ta, "muc_gan": gan, "dang_anh": "",
                         "ngay_tai": hom_nay, "sha256": sha, "phash": ph, "rong": w, "cao": h, "tu_khoa": key,
                         "duong_dan": dst.relative_to(ROOT).as_posix(), "trang_thai": "cho_duyet", "ly_do": "",
                         "split_ext": ""})
            per_group[c["nhom"]] = per_group.get(c["nhom"], 0) + 1
            added += 1
            time.sleep(1.5)
        write_meta(rows)
        n_wm = sum(1 for r in rows if r["tu_khoa"] == key and r["nguon"] == "wikimedia")
        log(f"{key}: +{added} ảnh (tổng {len(mine) + added}: wikimedia {n_wm}, inaturalist {len(mine) + added - n_wm})")
    write_meta(rows)


if __name__ == "__main__":
    main()
