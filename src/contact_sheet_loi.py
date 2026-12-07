"""Contact sheet ảnh test_ext bị đoán sai (phân tích lỗi SAU kiểm thử, model v1 đã chốt; không chạy lại model).

Đọc runs/<run>/test_ext/predictions.csv + logits.npz (đã lưu ở lần chạy test duy nhất) -> runs/<run>/test_ext/loi/:
  - loi_<class_id>_<ten>.png: mọi ảnh trong phạm vi của lớp đó bị sai top-1;
  - dac_biet_nhan_sai.png: ảnh ngoài phạm vi bị nhận thẳng + ảnh trong phạm vi bị nhận sai (mức "nhận");
  - danh_sach.csv: một dòng mỗi ô.
Mỗi ô: image_id, nhãn thật -> dự đoán, top-3 kèm % (softmax(logits / T), T từ thresholds.json), mức 3 mức, nguồn.
Ảnh test_ext chỉ dùng để xem lỗi; KHÔNG dùng cho train hay chọn ngưỡng (docs/freeze.md mục "Sau kiểm thử").
Chạy: python -I src/contact_sheet_loi.py
"""
import csv
import json
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageOps

sys.path.insert(0, str(Path(__file__).resolve().parent))
from data_common import resolve_path  # noqa: E402
from eval_dev_ext import EXT_ROOTS  # noqa: E402
from eval_test import test_ext_rows  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
FONT = ROOT / "app/assets/fonts/BeVietnamPro-Regular.ttf"
FONT_DAM = ROOT / "app/assets/fonts/BeVietnamPro-Bold.ttf"
MUC = {"nhan": "nhận", "co_the_la": "có thể là", "tu_choi": "từ chối"}
O, CAP, COT = 300, 150, 4  # cạnh ảnh, chiều cao chú thích, số cột


def softmax_t(lg, T):
    z = np.asarray(lg, np.float64) / T
    e = np.exp(z - z.max())
    return e / e.sum()


def ve_sheet(title, cells, out):
    f, fd = ImageFont.truetype(str(FONT), 15), ImageFont.truetype(str(FONT_DAM), 16)
    ft = ImageFont.truetype(str(FONT_DAM), 22)
    rows = (len(cells) + COT - 1) // COT
    W, H0 = COT * (O + 10) + 10, 50
    img = Image.new("RGB", (W, H0 + rows * (O + CAP + 10) + 10), "white")
    d = ImageDraw.Draw(img)
    d.text((10, 12), title, font=ft, fill="black")
    for k, c in enumerate(cells):
        x, y = 10 + (k % COT) * (O + 10), H0 + (k // COT) * (O + CAP + 10)
        with Image.open(c["path"]) as im:
            t = ImageOps.exif_transpose(im).convert("RGB")
        t.thumbnail((O, O))
        img.paste(t, (x + (O - t.width) // 2, y + (O - t.height) // 2))
        d.rectangle([x, y, x + O - 1, y + O - 1], outline="#bbbbbb")
        mau = {"nhan": "#b00020", "co_the_la": "#8a6d00", "tu_choi": "#1b5e20"}[c["muc"]]
        top = []  # xuống dòng theo bề rộng ô
        for item in c["top3"]:
            s = item if not top else top[-1] + ", " + item
            if top and d.textlength(s, font=f) <= O:
                top[-1] = s
            else:
                top.append(("top-3: " if not top else "") + item)
        lines = [(c["image_id"] + f"  ·  {c['nguon']}", fd, "black"),
                 (f"{c['that']} -> {c['du_doan']}", f, "black"),
                 *[(t, f, "#333333") for t in top],
                 (f"mức: {MUC[c['muc']]}" + ("" if c["dung_trong_top3"] is None else
                                              ("  ·  đúng trong top-3" if c["dung_trong_top3"] else
                                               "  ·  KHÔNG trong top-3")), f, mau)]
        for i, (s, fo, col) in enumerate(lines):
            d.text((x, y + O + 4 + i * 24), s, font=fo, fill=col)
    img.save(out, optimize=True)


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    cfg = json.loads((ROOT / "model/model_config.json").read_text(encoding="utf-8"))
    T = json.loads((ROOT / "data_meta/thresholds.json").read_text(encoding="utf-8"))["temperature"]
    base = ROOT / "runs" / cfg["nguon_run"] / "test_ext"
    out_dir = base / "loi"
    out_dir.mkdir(exist_ok=True)
    with (ROOT / "model/labels.csv").open(encoding="utf-8-sig") as f:
        ten = {r["class_id"]: r["ten_viet"] for r in csv.DictReader(f)}
    with (base / "predictions.csv").open(encoding="utf-8-sig") as f:
        pred = {r["image_id"]: r for r in csv.DictReader(f)}
    z = np.load(base / "logits.npz")
    lg = {str(i): v for i, v in zip(z["ids"], z["logits"])}
    path = {r["image_id"]: Path(resolve_path(r, EXT_ROOTS)) for r in test_ext_rows()}
    order = cfg["thu_tu_lop"]
    theo_lop, dac_biet, ds = defaultdict(list), [], []
    for iid, r in sorted(pred.items()):
        p = softmax_t(lg[iid], T)
        top = np.argsort(-p, kind="stable")[:3]
        oos = r["class_id"] == "oos"
        cell = {"image_id": iid, "path": path[iid], "nguon": r["nguon"], "muc": r["muc"],
                "that": f"ngoài phạm vi ({r['tu_khoa'].removeprefix('oos_')})" if oos else f"{r['class_id']} {ten[r['class_id']]}",
                "du_doan": f"{r['du_doan']} {ten[r['du_doan']]}",
                "top3": [f"{ten[order[k]]} {p[k] * 100:.1f}%" for k in top],
                "dung_trong_top3": None if oos else r["class_id"] in [order[k] for k in top]}
        assert order[top[0]] == r["du_doan"], iid
        sai = not oos and r["du_doan"] != r["class_id"]
        if sai:
            theo_lop[r["class_id"]].append(cell)
        if r["muc"] == "nhan" and (oos or sai):
            dac_biet.append(cell)
        if sai or (oos and r["muc"] == "nhan"):
            ds.append({"image_id": iid, "that": cell["that"], "du_doan": cell["du_doan"], "top3": " | ".join(cell["top3"]),
                       "muc": r["muc"], "dung_trong_top3": cell["dung_trong_top3"], "nguon": r["nguon"],
                       "sheet": "dac_biet_nhan_sai.png" if r["muc"] == "nhan" else f"loi_{r['class_id']}.png"})
    tep = []
    for cid in sorted(theo_lop, key=int):
        name = f"loi_{cid}_{ten[cid].replace(' ', '_')}.png"
        ve_sheet(f"Lớp {cid} {ten[cid]}: {len(theo_lop[cid])} ảnh sai top-1 (test_ext, model v1)", theo_lop[cid],
                 out_dir / name)
        tep.append((name, len(theo_lop[cid])))
        for x in ds:
            if x["sheet"] == f"loi_{cid}.png":
                x["sheet"] = name
    n_oos = sum(1 for c in dac_biet if c["dung_trong_top3"] is None)
    ve_sheet(f"Nhận thẳng nhưng sai: {n_oos} ảnh ngoài phạm vi + {len(dac_biet) - n_oos} ảnh trong phạm vi", dac_biet,
             out_dir / "dac_biet_nhan_sai.png")
    tep.append(("dac_biet_nhan_sai.png", len(dac_biet)))
    with (out_dir / "danh_sach.csv").open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(ds[0]))
        w.writeheader()
        w.writerows(ds)
    for name, n in tep:
        print(f"{name}\t{n}")
    print(f"tổng ảnh sai top-1 trong phạm vi: {sum(len(v) for v in theo_lop.values())}; -> {out_dir}")


if __name__ == "__main__":
    main()
