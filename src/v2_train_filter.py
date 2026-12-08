"""v2: lọc ứng viên ảnh TRAIN bổ sung (data/raw/v2_extra/ung_vien_*.csv) -> data_meta/v2_train_extra.csv + bảng ảnh.

Các bước (không xóa tệp; ảnh bị loại ghi trang_thai = loai + ly_do):
  1. Tác giả có trong dev_ext / test_ext / test_v2 (kiểm lại với test_v2 đã khóa).
  2. Trùng sha256 / pHash Hamming <= 6 với images_metadata (train/val), out_of_scope (oos_val + de_danh),
     external_metadata (dev_ext/test_ext...), test_v2_metadata.
  3. Cosine >= 0.95 (đặc trưng model nền baseline-mnv3, biến đổi val; chỉ để dò trùng) với đệm train, val, oos_val,
     de_danh, khac_pool, external, test_v2_ung_vien.
  4. Gần trùng trong chính tập bổ sung: giữ image_id nhỏ nhất.
  5. CLIP zero-shot (openai/clip-vit-large-patch14 qua transformers; CHỈ cho train, người dùng cho phép 2026-12-08):
     prompt cho 30 lớp + nhãn âm (tranh vẽ, món đã nấu, hoa, lá, ớt chuông, quýt...). Loại nếu nhãn có xác suất cao nhất
     không phải lớp đích, hoặc xác suất lớp đích < --clip_min. Ghi diem_clip (xác suất lớp đích) và clip_top.
  6. Duyệt tay (Claude xem bảng ảnh): data_meta/v2_train_review.txt, mỗi dòng "<image_id> <lý do>".
  7. Giới hạn số ảnh: lớp yếu tối đa 150, lớp khác tối đa 50; dư thì lấy ngẫu nhiên seed 42, xoay vòng theo khoa
     (giống / kiểu ảnh) để giữ đủ các kiểu. Ảnh bị bớt: trang_thai = du (không loại vì lỗi).
Bảng ảnh: runs/v2_data/review/<class_id>_<tên>.jpg (ô đỏ = bị lọc tự động, ô cam = duyệt tay loại, ô xám = dư).
Chạy: python -I src/v2_train_filter.py [--buoc tat_ca | clip | chot]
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
from dedupe import DSU  # noqa: E402
from external_dedupe import bits_of, cos_max, doc_duyet, hamming_min, norm  # noqa: E402
from test_v2_fetch import ten_chuan  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "data/raw/v2_extra"
OUT = ROOT / "data_meta/v2_train_extra.csv"
DUYET = ROOT / "data_meta/v2_train_review.txt"
REVIEW = ROOT / "runs/v2_data/review"
CLIP_IMG = ROOT / "runs/v2_data/clip_img.npz"
CLIP_MODEL = "openai/clip-vit-large-patch14"
PH_MAX, COS_MIN = 6, 0.95
YEU = {"3", "5", "7", "12", "14", "15", "28"}
COLS = ["image_id", "class_id", "khoa", "nguon", "url_trang", "url_anh", "tac_gia", "giay_phep", "ngay_tai", "truy_van",
        "danh_muc", "sha256", "phash", "rong", "cao", "nhom", "duong_dan", "diem_clip", "clip_top", "trang_thai", "ly_do"]

# Tên tiếng Anh cho prompt CLIP (theo ghi_chu "gốc:" trong classes.csv).
TEN_EN = {
    "1": ["tomatoes"], "2": ["carrots"], "3": ["potatoes"], "4": ["onions"], "5": ["garlic bulbs"],
    "6": ["cucumbers"], "7": ["pumpkins", "a squash pumpkin"], "8": ["cabbage"], "9": ["broccoli"],
    "10": ["cauliflower"], "11": ["eggplants"], "12": ["chili peppers", "hot chilies"], "13": ["bitter melon"],
    "14": ["bottle gourds", "calabash gourds"], "15": ["daikon white radish"], "16": ["sweet potatoes"],
    "17": ["water spinach (kangkong) vegetable"], "18": ["bananas"], "19": ["oranges"], "20": ["mangoes"],
    "21": ["watermelons"], "22": ["dragon fruit"], "23": ["pineapples"], "24": ["papayas"], "25": ["guavas"],
    "26": ["rambutans"], "27": ["jackfruit", "jackfruit flesh pods"], "28": ["durian", "durian flesh"],
    "29": ["longans"], "30": ["lychees"],
}
AM = {  # nhãn âm: (khóa, prompt, các lớp KHÔNG áp nhãn này)
    "tranh_ve": ("a drawing or painting or illustration", set()),
    "mon_nau": ("a cooked dish of food on a plate", set()),
    "hoa": ("flowers of a plant", set()),
    "la": ("green leaves of a plant", {"17", "8"}),
    "ot_chuong": ("bell peppers (capsicum)", set()),
    "quyt": ("tangerines or mandarins", set()),
    "buoi": ("pomelos", set()),
    "chanh": ("limes or lemons", set()),
    "cu_cai_do": ("red radishes", set()),
    "bi_ngoi": ("zucchini", set()),
    "muop": ("luffa sponge gourd", set()),
    "vai_hat": ("seeds", set()),
    "nguoi": ("people", set()),
    "chu": ("a document or text", set()),
}


def read(p):
    with Path(p).open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def doc_ung_vien():
    rows = []
    for p in sorted(SRC.glob("ung_vien_*.csv")):
        rows += read(p)
    return sorted(rows, key=lambda r: (int(r["class_id"]), r["image_id"]))


def tac_gia_cam():
    from test_v2_fetch import tac_gia_cam as ext_cam
    cam = ext_cam()
    for r in read(ROOT / "data_meta/test_v2_metadata.csv"):
        cam.add(ten_chuan(r["tac_gia"]))
        cam.add(ten_chuan(r["nhom"].split(":", 1)[-1]))
    return cam - {"", "không rõ"}


def dac_trung(rows, device="cpu"):
    import torch
    from infer_common import cached_extract, load_model, pick_device
    torch.set_num_threads(1)
    run = ROOT / "runs/baseline-mnv3"
    dev = pick_device(device)
    model, cfg, _ = load_model(run, device=dev)
    roots = {"V2": {"prefix": "data/raw/v2_extra", "root": "data/raw/v2_extra"}}
    rr = [{"image_id": r["image_id"], "bo_nguon": "V2", "duong_dan": r["duong_dan"]} for r in rows]
    return norm(cached_extract(run, "v2_extra_ung_vien", rr, model, cfg, roots, dev, batch_size=32, num_workers=0)[0])


def clip_diem(rows, threads=1):
    """-> (xác suất [N, L], nhãn L). Đệm đặc trưng ảnh CLIP theo từng image_id (runs/v2_data/clip_img.npz) nên chạy
    thêm ảnh mới không phải tính lại ảnh cũ; đặc trưng chữ tính lại mỗi lần (rẻ)."""
    import torch
    from PIL import Image, ImageOps
    from transformers import CLIPModel, CLIPProcessor
    torch.set_num_threads(threads)  # máy cục bộ quá nhiệt khi CPU 100% (docs/v2_log.md 1.5)
    torch.manual_seed(42)
    nhan = [(c, t) for c in TEN_EN for t in TEN_EN[c]] + [(k, v[0]) for k, v in AM.items()]
    cache = {}
    if CLIP_IMG.exists():
        z = np.load(CLIP_IMG, allow_pickle=False)
        cache = dict(zip(z["ids"].tolist(), z["feats"]))
    m = CLIPModel.from_pretrained(CLIP_MODEL, use_safetensors=True).eval()
    proc = CLIPProcessor.from_pretrained(CLIP_MODEL)
    thieu = [r for r in rows if r["image_id"] not in cache]
    with torch.no_grad():
        te = m.get_text_features(**proc(text=[f"a photo of {t}." for _, t in nhan], return_tensors="pt", padding=True))
        te = te / te.norm(dim=-1, keepdim=True)
        for s in range(0, len(thieu), 16):
            ims = []
            for r in thieu[s:s + 16]:
                with Image.open(ROOT / r["duong_dan"]) as im:
                    ims.append(ImageOps.exif_transpose(im).convert("RGB"))
            ie = m.get_image_features(**proc(images=ims, return_tensors="pt"))
            ie = (ie / ie.norm(dim=-1, keepdim=True)).numpy()
            cache.update({r["image_id"]: f for r, f in zip(thieu[s:s + 16], ie)})
            print(f"CLIP {min(s + 16, len(thieu))}/{len(thieu)} ảnh mới", flush=True)
            if (s // 16) % 20 == 19 or s + 16 >= len(thieu):  # lưu dần, mất điện không mất hết
                CLIP_IMG.parent.mkdir(parents=True, exist_ok=True)
                np.savez(CLIP_IMG, ids=np.array(list(cache)), feats=np.stack(list(cache.values())).astype(np.float32))
        ie = torch.from_numpy(np.stack([cache[r["image_id"]] for r in rows]))
        p = (m.logit_scale.exp() * ie @ te.T).softmax(-1).numpy()
    return p, [k for k, _ in nhan]


def loc_tu_dong(rows, clip_min):
    ly = defaultdict(list)
    cam = tac_gia_cam()
    for r in rows:
        ten = {ten_chuan(r["tac_gia"]), ten_chuan(r["nhom"].split(":", 1)[-1])} - {""}
        if ten & cam:
            ly[r["image_id"]].append("tac_gia_trong_tap_danh_gia")
    ref = []
    for p in ("images_metadata.csv", "out_of_scope.csv", "external_metadata.csv", "test_v2_metadata.csv"):
        ref += [(r["image_id"], r["sha256"], r["phash"]) for r in read(ROOT / "data_meta" / p) if r.get("phash")]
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
    for name in ("train", "val", "oos_val", "de_danh", "khac_pool", "external", "test_v2_ung_vien"):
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
    p, nhan = clip_diem(rows)
    for r, pr in zip(rows, p):
        cid = r["class_id"]
        hop = np.array([k == cid or (k in AM and cid not in AM[k][1]) or (k not in AM) for k in nhan])
        # xác suất lớp đích = tổng các prompt của lớp; nhãn âm không áp cho lớp này thì bỏ khỏi mẫu số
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
        tran = 150 if cid in YEU else 50
        ok = [r for r in rows if r["class_id"] == cid and r["trang_thai"] == "ok"]
        if len(ok) <= tran:
            continue
        # Xáo trên tập qua lọc tự động (chưa bỏ ảnh duyệt tay) để thứ tự ổn định:
        # ảnh loại tay chỉ được thay bằng ảnh kế tiếp trong hàng đợi, không xáo lại cả lớp.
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


def bang(rows, out_dir, cell=210, cols=8):
    from PIL import Image, ImageDraw, ImageFont, ImageOps
    out_dir.mkdir(parents=True, exist_ok=True)
    font = ImageFont.truetype(str(ROOT / "app/assets/fonts/BeVietnamPro-Regular.ttf"), 12)
    ten = {r["class_id"]: r["ten_viet"] for r in read(ROOT / "data_meta/classes.csv")}
    by = defaultdict(list)
    for r in rows:
        by[r["class_id"]].append(r)
    for cid, rs in by.items():
        rs.sort(key=lambda r: (r["khoa"], r["image_id"]))
        for part in range(0, len(rs), 96):
            sub = rs[part:part + 96]
            nr = (len(sub) + cols - 1) // cols
            sheet = Image.new("RGB", (cols * cell, nr * (cell + 30) + 30), "white")
            d = ImageDraw.Draw(sheet)
            c = Counter(r["trang_thai"] for r in rs)
            d.text((6, 6), f"Lớp {cid} {ten[cid]}: ok {c['ok']}, loại {c['loai']}, dư {c['du']} / {len(rs)}  "
                           f"(đỏ = lọc tự động, cam = duyệt tay, xám = dư)  phần {part // 96 + 1}", fill="black", font=font)
            for k, r in enumerate(sub):
                x, y = (k % cols) * cell, 30 + (k // cols) * (cell + 30)
                with Image.open(ROOT / r["duong_dan"]) as im:
                    im = ImageOps.exif_transpose(im).convert("RGB")
                    im.thumbnail((cell - 8, cell - 8))
                    sheet.paste(im, (x + 4 + (cell - 8 - im.width) // 2, y + 4 + (cell - 8 - im.height) // 2))
                tu_dong = r["ly_do"].startswith("tu_dong")
                mau = {"ok": "#2e7d32", "du": "#888888"}.get(r["trang_thai"], "red" if tu_dong else "#ff8c00")
                d.rectangle([x + 1, y + 1, x + cell - 2, y + cell - 2], outline=mau, width=1 if r["trang_thai"] == "ok" else 5)
                d.text((x + 4, y + cell), f"{r['image_id']} {r['khoa']} {r['diem_clip']}", fill="black", font=font)
                if r["ly_do"]:
                    d.text((x + 4, y + cell + 14), r["ly_do"].replace("tu_dong: ", "")[:34], fill=mau, font=font)
            sheet.save(out_dir / f"{int(cid):02d}_{ten[cid].replace(' ', '_')}_{part // 96 + 1}.jpg", quality=85)


def main(argv=None):
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--clip_min", type=float, default=0.30)
    ap.add_argument("--khong_bang", action="store_true")
    ap.add_argument("--chi_clip", action="store_true", help="chỉ tính trước đặc trưng CLIP vào đệm rồi dừng")
    a = ap.parse_args(argv)
    rows = doc_ung_vien()
    print(f"{len(rows)} ứng viên", flush=True)
    if a.chi_clip:
        clip_diem(rows)
        return
    ly = loc_tu_dong(rows, a.clip_min)
    tay = doc_duyet(DUYET, {r["image_id"] for r in rows}) if DUYET.exists() else {}
    chot(rows, ly, tay)
    with OUT.open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=COLS, extrasaction="ignore")
        w.writeheader()
        w.writerows(rows)
    if not a.khong_bang:
        bang(rows, REVIEW)
    dem = Counter((r["class_id"], r["trang_thai"]) for r in rows)
    tom = {}
    for cid in sorted({r["class_id"] for r in rows}, key=int):
        tom[cid] = {t: dem[(cid, t)] for t in ("ok", "loai", "du")}
        print(f"{cid}\t" + "\t".join(f"{t} {dem[(cid, t)]}" for t in ("ok", "loai", "du")))
    (ROOT / "runs/v2_data/tom_tat.json").write_text(json.dumps(tom, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"tổng ok {sum(r['trang_thai'] == 'ok' for r in rows)} / {len(rows)} -> {OUT}")


if __name__ == "__main__":
    main()
