"""Vẽ hình cho docs/bao_cao_tien_do/hinh/ từ tệp kết quả đã có (không chạy model).
Chạy từ gốc repo: python -I -X utf8 <script>"""
import csv
import json
import shutil
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.patches import FancyBboxPatch  # noqa: E402
from PIL import Image  # noqa: E402

ROOT = Path.cwd()
OUT = ROOT / "docs/bao_cao_tien_do/hinh"
OUT.mkdir(parents=True, exist_ok=True)
SCRATCH = Path(sys.argv[1]) if len(sys.argv) > 1 else None

# Bảng màu tham chiếu của skill dataviz (slot 1–3 đã chạy validate_palette.js, light: PASS; contrast WARN -> có nhãn số).
S1, S2, S3 = "#257de0", "#f47230", "#00b894"
TXT, TXT2, GRID = "#191919", "#666666", "#e6e6e6"
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 11, "axes.edgecolor": GRID, "axes.labelcolor": TXT2,
                     "xtick.color": TXT2, "ytick.color": TXT2, "axes.spines.top": False, "axes.spines.right": False})


def doc_json(p):
    return json.loads((ROOT / p).read_text(encoding="utf-8"))


# ---------- H2: v1/v2/v3 trên test_v2 ----------
M = {k: doc_json(f"runs/{r}/test_v2/metrics.json") for k, r in
     (("v1", "b1-aug-manh"), ("v2", "v2-aug-manh-bo-sung"), ("v3", "v3-aug-manh-bo-sung"))}


def so(m):
    b = m["ba_muc"]
    o = b["ngoai_pham_vi"]
    return [m["phan_loai"]["top1"] * 100, b["trong_pham_vi"]["a_cong_b"] * 100, o["lot_qua"] * 100,
            o["nhan_thang"] * 100]


chi_so = ["top-1\n(cao hơn là tốt)", "(a)+(b) 3 mức\n(cao hơn là tốt)", "Ảnh lạ lọt qua\n(thấp hơn là tốt)",
          "Ảnh lạ nhận thẳng\n(thấp hơn là tốt)"]
fig, ax = plt.subplots(figsize=(10, 5.2), dpi=150)
w = 0.26
for i, (k, c) in enumerate(zip(("v1", "v2", "v3"), (S1, S2, S3))):
    v = so(M[k])
    xs = [j + (i - 1) * (w + 0.02) for j in range(4)]
    bars = ax.bar(xs, v, w, color=c, label=k, zorder=3)
    for x, y in zip(xs, v):
        ax.text(x, y + 1.2, f"{y:.1f}".replace(".", ","), ha="center", va="bottom", fontsize=9, color=TXT)
ax.set_xticks(range(4), chi_so)
ax.set_ylim(0, 100)
ax.set_ylabel("%")
ax.yaxis.grid(True, color=GRID, zorder=0)
ax.legend(frameon=False, ncol=3, loc="upper right")
ax.set_title("v1, v2, v3 trên test_v2 (402 ảnh trong phạm vi, 69 ảnh ngoài phạm vi / 19 nhóm)", color=TXT, fontsize=12,
             loc="left")
fig.text(0.01, 0.01, "Nguồn: runs/<run>/test_v2/metrics.json; docs/test_v2_result.md; docs/v3_log.md mục 6. "
         "Ảnh lạ tính theo trọng số nhóm.", fontsize=8, color=TXT2)
fig.tight_layout(rect=(0, 0.03, 1, 1))
fig.savefig(OUT / "h2_test_v2_v1_v2_v3.png")
plt.close(fig)

# ---------- H3: khoảng cách val ↔ ảnh ngoài đời (v1) ----------
v1_test_ext = doc_json("runs/b1-aug-manh/test_ext/metrics.json")["phan_loai"]["top1"]
v1_test_v2 = M["v1"]["phan_loai"]["top1"]
v1_dev = doc_json("runs/b1-aug-manh/dev_ext/summary.json")["phan_loai"]["top1"]
v1_val = 0.978  # docs/test_result.md mục 1 (val_sạch của b1-aug-manh)
ten = ["val_sạch\n(cùng nguồn train)", "dev_ext\n(dùng chọn ngưỡng)", "test_ext\n(Wikimedia/iNat)",
       "test_v2\n(Open Images/Flickr)"]
vals = [v1_val * 100, v1_dev * 100, v1_test_ext * 100, v1_test_v2 * 100]
fig, ax = plt.subplots(figsize=(8.5, 4.6), dpi=150)
ax.bar(range(4), vals, 0.5, color=S1, zorder=3)
for x, y in enumerate(vals):
    ax.text(x, y + 1.2, f"{y:.1f}".replace(".", ","), ha="center", fontsize=10, color=TXT)
ax.set_xticks(range(4), ten)
ax.set_ylim(0, 105)
ax.set_ylabel("top-1 (%)")
ax.yaxis.grid(True, color=GRID, zorder=0)
ax.set_title("Model v1 (b1-aug-manh): top-1 giảm khi ảnh khác nguồn train", color=TXT, fontsize=12, loc="left")
fig.text(0.01, 0.01, "Nguồn: docs/test_result.md mục 1; runs/b1-aug-manh/{dev_ext/summary.json, test_ext/metrics.json, "
         "test_v2/metrics.json}", fontsize=8, color=TXT2)
fig.tight_layout(rect=(0, 0.03, 1, 1))
fig.savefig(OUT / "h3_val_va_anh_ngoai.png")
plt.close(fig)

# ---------- H4: ma trận nhầm lẫn rút gọn, v3 trên test_v2 ----------
ten_lop = {r["class_id"]: r["ten_viet"] for r in csv.DictReader(open(ROOT / "data_meta/classes.csv", encoding="utf-8-sig"))}
rows = list(csv.reader(open(ROOT / "runs/v3-aug-manh-bo-sung/test_v2/confusion_matrix.csv", encoding="utf-8-sig")))
hdr = rows[0][1:]
cm = {r[0]: dict(zip(hdr, map(int, r[1:]))) for r in rows[1:]}
chon = ["3", "16", "6", "13", "14", "15", "7", "27", "28", "26", "29", "30"]
cot = chon + ["khác"]
mat = []
for a in chon:
    d = cm[a]
    mat.append([d[b] for b in chon] + [sum(v for b, v in d.items() if b not in chon)])
import numpy as np  # noqa: E402
arr = np.array(mat, dtype=float)
tile = arr / arr.sum(1, keepdims=True)
from matplotlib.colors import LinearSegmentedColormap  # noqa: E402
cmap = LinearSegmentedColormap.from_list("xanh", ["#ffffff", "#cce3fd", "#84b9f3", "#338ced", "#1b64be", "#0e3d7e"])
fig, ax = plt.subplots(figsize=(10, 8), dpi=150)
ax.imshow(tile, cmap=cmap, vmin=0, vmax=1)
for i in range(arr.shape[0]):
    for j in range(arr.shape[1]):
        n = int(arr[i, j])
        if n:
            ax.text(j, i, str(n), ha="center", va="center", fontsize=10,
                    color="#ffffff" if tile[i, j] > 0.55 else TXT)
nhan = [ten_lop[c] for c in chon]
ax.set_xticks(range(len(cot)), nhan + ["lớp khác"], rotation=45, ha="right")
ax.set_yticks(range(len(chon)), [f"{ten_lop[c]} (n={int(arr[i].sum())})" for i, c in enumerate(chon)])
ax.set_xlabel("Dự đoán (top-1)")
ax.set_ylabel("Nhãn thật")
for s in ax.spines.values():
    s.set_visible(False)
ax.set_title("Ma trận nhầm lẫn rút gọn — v3 trên test_v2 (số ảnh; màu = tỉ lệ theo hàng)", color=TXT, fontsize=12,
             loc="left")
fig.text(0.01, 0.01, "12 lớp: các cặp dễ nhầm (bầu–dưa leo, mít–sầu riêng, chôm chôm–vải, nhãn–vải) và lớp yếu. "
         "Nguồn: runs/v3-aug-manh-bo-sung/test_v2/confusion_matrix.csv", fontsize=8, color=TXT2)
fig.tight_layout(rect=(0, 0.03, 1, 1))
fig.savefig(OUT / "h4_ma_tran_nham_rut_gon_v3.png")
plt.close(fig)

# ---------- H1: sơ đồ quy trình ----------
fig, ax = plt.subplots(figsize=(15, 6.4), dpi=150)
ax.set_xlim(0, 15)
ax.set_ylim(0, 6.4)
ax.axis("off")
BW, BH, Y = 2.75, 2.3, 3.3
khoi = [
    ("1. Dữ liệu", "5 bộ Kaggle (CC0, CC BY-SA,\nApache-2.0): 51 926 ảnh\nLọc trùng sha256 + pHash ≤ 6\n"
     "→ 31 066 ảnh, 30 lớp"),
    ("2. Chia tập", "train 24 856 / val 6 210\ntheo nhóm trùng (dup_group)\nRò rỉ: 1 203 ảnh val gần\n"
     "trùng train → val_sạch 5 007"),
    ("3. Huấn luyện", "Kaggle GPU T4, PyTorch, timm\nMobileNetV3-Large, seed 42\nv1 → v2 → v3: bổ sung\n"
     "ảnh có mục tiêu"),
    ("4. Hiệu chỉnh, ngưỡng", "Temperature scaling\n(khớp trên val_sạch)\nNgưỡng 3 mức chọn trên\n"
     "dev_ext (233 ảnh)"),
    ("5. Đánh giá 1 lần", "test_ext 488 ảnh (v1)\ntest_v2 471 ảnh (v1, v2, v3)\nTác giả không trùng tập\n"
     "khác; khóa SHA-256"),
]
for i, (t, nd) in enumerate(khoi):
    x = 0.2 + i * 2.95
    ax.add_patch(FancyBboxPatch((x, Y), BW, BH, boxstyle="round,pad=0.02,rounding_size=0.12", fc="#f2f7ee",
                                ec="#0f5132", lw=1.2))
    ax.text(x + 0.14, Y + BH - 0.2, t, fontsize=11, fontweight="bold", color="#0f5132", va="top")
    ax.text(x + 0.14, Y + BH - 0.68, nd, fontsize=8.8, color=TXT, va="top", linespacing=1.4)
    if i < 4:
        ax.annotate("", xy=(x + 2.95, Y + BH / 2), xytext=(x + BW, Y + BH / 2),
                    arrowprops=dict(arrowstyle="-|>", color="#0f5132", lw=1.5))
xa = 6.15
ax.add_patch(FancyBboxPatch((xa, 0.3), 14.75 - xa, 2.3, boxstyle="round,pad=0.02,rounding_size=0.12", fc="#c6f15c",
                            ec="#0f5132", lw=1.2))
ax.text(xa + 0.14, 2.4, "6. Ứng dụng NutriLens (Flutter, Android, ngoại tuyến)", fontsize=11, fontweight="bold",
        color="#0f5132", va="top")
ax.text(xa + 0.14, 1.95, "Xuất LiteRT FP32 (17 MB), trùng top-1 100% với PyTorch; tiền xử lý đọc từ model_config.json\n"
        "Nhận diện 3 mức · Thẻ dinh dưỡng 21 chất · Tra cứu · So sánh · Xếp hạng\n"
        "Lịch sử (SQLite) · Rau quả hôm nay so với 400 g/ngày (WHO) · Không có quyền INTERNET",
        fontsize=8.9, color=TXT, va="top", linespacing=1.5)
x5 = 0.2 + 4 * 2.95 + BW / 2
ax.annotate("", xy=(x5, 2.65), xytext=(x5, Y - 0.05), arrowprops=dict(arrowstyle="-|>", color="#0f5132", lw=1.5))
ax.add_patch(FancyBboxPatch((0.2, 0.3), 5.6, 2.3, boxstyle="round,pad=0.02,rounding_size=0.12", fc="#ffffff",
                            ec="#0f5132", lw=1.2, ls="--"))
ax.text(0.34, 2.4, "Dữ liệu dinh dưỡng", fontsize=11, fontweight="bold", color="#0f5132", va="top")
ax.text(0.34, 1.95, "Công cụ \"Giá trị dinh dưỡng thực phẩm\" của Viện Dinh dưỡng\n(sao chép tay, không cào web)\n"
        "30 loại × 21 chất → 551 ô có số\n2 ô thay bằng số USDA (ghi nguồn, đánh dấu *)", fontsize=8.9, color=TXT,
        va="top", linespacing=1.5)
ax.annotate("", xy=(xa, 1.45), xytext=(5.8, 1.45), arrowprops=dict(arrowstyle="-|>", color="#0f5132", lw=1.5))
ax.text(0.2, 6.25, "Quy trình dữ liệu → huấn luyện → đánh giá → ứng dụng", fontsize=13, fontweight="bold", color=TXT,
        va="top")
ax.text(0.2, 0.05, "Nguồn số: docs/dedupe_report.md, docs/split_report.md, docs/val_leak_audit.md, "
        "docs/external_data_report.md, docs/test_v2_result.md, docs/nutrition_check.md", fontsize=8, color=TXT2)
fig.savefig(OUT / "h1_quy_trinh.png", bbox_inches="tight", pad_inches=0.15)
plt.close(fig)

# ---------- H5: ví dụ ảnh lỗi test_ext theo nhóm nguyên nhân (ảnh đã mở xem 2026-12-08) ----------
meta = {r["image_id"]: r for r in csv.DictReader(open(ROOT / "data_meta/external_metadata.csv", encoding="utf-8-sig"))}
loi = {r["image_id"]: r for r in csv.DictReader(open(ROOT / "docs/phan_tich_loi_test_ext.csv", encoding="utf-8-sig"))}
vd = ["EXT-07-0027", "EXT-14-0014", "EXT-28-0013", "EXT-OOS-0071", "EXT-03-0007", "EXT-12-0003"]
fig, axs = plt.subplots(2, 3, figsize=(13, 9.6), dpi=130)
for ax, iid in zip(axs.flat, vd):
    m, l = meta[iid], loi[iid]
    im = Image.open(ROOT / m["duong_dan"]).convert("RGB")
    im.thumbnail((700, 700))
    ax.imshow(im)
    ax.axis("off")
    ax.set_title(f"{l['nhom_nguyen_nhan']}\nthật: {l['lop_that']} → đoán: {l['du_doan']}", fontsize=10.5, color=TXT,
                 loc="left")
    tg = m["tac_gia"] if len(m["tac_gia"]) <= 34 else m["tac_gia"][:33] + "…"
    ax.text(0, -0.04, f"{iid} · {l['ghi_chu'][:48]}\nẢnh: {tg}, {m['giay_phep']}, Wikimedia Commons",
            transform=ax.transAxes, fontsize=8, color=TXT2, va="top")
fig.suptitle("Ví dụ ảnh test_ext v1 đoán sai, theo nhóm nguyên nhân (đã xem tay 62 ảnh lỗi)", fontsize=13,
             color=TXT, x=0.01, ha="left")
fig.text(0.01, 0.005, "Nguồn: docs/phan_tich_loi_test_ext.csv (nhóm nguyên nhân), data_meta/external_metadata.csv "
         "(tác giả, giấy phép, url_trang). Ảnh mở xem 2026-12-08, sau khi đã chạy test_ext một lần.", fontsize=8,
         color=TXT2)
fig.tight_layout(rect=(0, 0.02, 1, 0.96))
fig.savefig(OUT / "h5_vi_du_loi_test_ext.png")
plt.close(fig)

# ---------- H6–H10: ảnh chụp màn hình app có sẵn ----------
def thu_nho(src, dst, cao=1400):
    im = Image.open(src).convert("RGB")
    if im.height > cao:
        im = im.resize((round(im.width * cao / im.height), cao), Image.LANCZOS)
    im.save(dst, optimize=True)


if SCRATCH:
    thu_nho(SCRATCH / "home.png", OUT / "h6_app_trang_chu.png")
    thu_nho(SCRATCH / "rank.png", OUT / "h7_app_xep_hang.png")
    thu_nho(SCRATCH / "sheet.png", OUT / "h8_app_chon_chat.png")
thu_nho(ROOT / "docs/figures/nutrilens/gioi_thieu.png", OUT / "h9_app_gioi_thieu.png")
thu_nho(ROOT / "docs/figures/nutrilens/splash_2_logo.png", OUT / "h10_app_logo.png")
for p in sorted(OUT.glob("*.png")):
    print(p.name, Image.open(p).size, p.stat().st_size)
