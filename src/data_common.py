"""Phần dùng chung cho train.py / eval_val.py / check_paths.py.

- Đọc images_metadata.csv (trang_thai = ok, split = train/val) và classes.csv.
- Ánh xạ đường dẫn: data_meta/data_roots*.json, mỗi bộ nguồn {"prefix": ..., "root": ...}; ảnh có duong_dan bắt đầu
  bằng prefix được đổi thành root + phần còn lại. root tương đối thì tính từ thư mục gốc dự án.
- Cap theo epoch: mỗi lớp lấy ngẫu nhiên tối đa `cap` ảnh, seed = seed * 1000 + epoch (khác nhau mỗi epoch).
- ImageRows từ chối ảnh test tự chụp (own_data.assert_not_test).
- val_sạch (quyết định sau Việc 8): bỏ ảnh val có cos_max cùng lớp tới train >= 0.95 theo data_meta/val_audit.csv
  (đặc trưng của baseline-mnv3). Danh sách CỐ ĐỊNH, dùng chung cho mọi mô hình so sánh.
"""
import csv
import json
import random
from collections import defaultdict
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
META = ROOT / "data_meta/images_metadata.csv"
CLASSES = ROOT / "data_meta/classes.csv"
OOS = ROOT / "data_meta/out_of_scope.csv"


def load_classes():
    """-> list (class_id, ten_viet, cap_de_nham) theo class_id tăng dần; nhãn mô hình = vị trí trong list."""
    with CLASSES.open(encoding="utf-8-sig") as f:
        rows = sorted(csv.DictReader(f), key=lambda r: int(r["class_id"]))
    return [(r["class_id"], r["ten_viet"], r["cap_de_nham"]) for r in rows]


def load_split_rows(meta=META):
    """-> {"train": [...], "val": [...]} các dòng metadata trang_thai = ok."""
    out = {"train": [], "val": []}
    with Path(meta).open(encoding="utf-8-sig") as f:
        for r in csv.DictReader(f):
            if r["trang_thai"] == "ok" and r.get("split") in out:
                out[r["split"]].append(r)
    return out


VAL_AUDIT = ROOT / "data_meta/val_audit.csv"
NEAR_DUP_COS = 0.95


def load_val_near_dup(thr=NEAR_DUP_COS, audit=VAL_AUDIT):
    """-> tập image_id val gần trùng train (cos_max >= thr). Thiếu val_audit.csv thì báo lỗi (không đoán)."""
    p = Path(audit)
    if not p.exists():
        raise FileNotFoundError(f"thiếu {p}: chạy src/val_leak_audit.py trên baseline trước")
    with p.open(encoding="utf-8-sig") as f:
        return {r["image_id"] for r in csv.DictReader(f) if float(r["cos_max"]) >= thr}


def load_roots(path):
    cfg = json.loads(Path(path).read_text(encoding="utf-8"))
    return {k: v for k, v in cfg.items() if not k.startswith("_")}


def resolve_path(row, roots):
    """Đổi duong_dan trong metadata sang đường dẫn thật theo bộ nguồn."""
    m = roots[row["bo_nguon"]]
    p = row["duong_dan"]
    if not p.startswith(m["prefix"]):
        raise ValueError(f"{row['image_id']}: duong_dan không bắt đầu bằng prefix {m['prefix']!r}")
    root = Path(m["root"])
    if not root.is_absolute():
        root = ROOT / root
    return root / p[len(m["prefix"]):].lstrip("/")


def epoch_indices(labels, cap, seed, epoch):
    """Chỉ số ảnh dùng cho một epoch: mỗi lớp tối đa `cap` ảnh, lấy lại ngẫu nhiên mỗi epoch."""
    by = defaultdict(list)
    for i, y in enumerate(labels):
        by[y].append(i)
    rng = random.Random(seed * 1000 + epoch)
    out = []
    for y in sorted(by):
        idx = by[y]
        out += idx if cap is None or len(idx) <= cap else rng.sample(idx, cap)
    rng.shuffle(out)
    return out


def subsample(rows, n, seed):
    """Tập con ngẫu nhiên n dòng (chạy thử). n=None -> giữ nguyên."""
    if n is None or n >= len(rows):
        return rows
    return random.Random(seed).sample(rows, n)


KHAC = ("khac", "khác", "")  # Phần B2: lớp 31 (ngoài phạm vi), nhãn = vị trí cuối


def load_khac_rows(path):
    """Dòng train lớp 'khac': ảnh OOS de_danh trong danh sách path (khac_pool.py), lấy duong_dan từ out_of_scope.csv."""
    p = Path(path)
    p = p if p.is_absolute() else ROOT / p
    with p.open(encoding="utf-8-sig") as f:
        ids = {r["image_id"] for r in csv.DictReader(f)}
    with OOS.open(encoding="utf-8-sig") as f:
        rows = [{**r, "class_id": KHAC[0]} for r in csv.DictReader(f) if r["image_id"] in ids]
    assert len(rows) == len(ids), "khac_csv có image_id không có trong out_of_scope.csv"
    assert all(r["split_oos"] == "de_danh" and r["trang_thai"] == "ok" for r in rows), "lớp khac chỉ dùng de_danh"
    return sorted(rows, key=lambda r: r["image_id"])


EXTRA_BO = {"data/raw/v2_extra/": "V2", "data/raw/v3_extra/": "V3"}


def load_extra_rows(path):
    """Ảnh TRAIN bổ sung (trang_thai = ok). v2: data_meta/v2_train_extra.csv; v3: data_meta/v3_train_tong.csv (bổ sung v2
    trừ 4 ảnh nhiễu + bổ sung v3). bo_nguon theo tiền tố duong_dan: data/raw/v2_extra -> V2, data/raw/v3_extra -> V3."""
    p = Path(path)
    p = p if p.is_absolute() else ROOT / p
    with p.open(encoding="utf-8-sig") as f:
        rows = [{**r, "bo_nguon": next(v for k, v in EXTRA_BO.items() if r["duong_dan"].startswith(k))}
                for r in csv.DictReader(f) if r["trang_thai"] == "ok"]
    assert rows, f"{p}: không có dòng trang_thai = ok"
    assert all(r["class_id"].isdigit() and 1 <= int(r["class_id"]) <= 30 for r in rows)
    return sorted(rows, key=lambda r: r["image_id"])


def build_transforms(img_size, mean, std, train, aug="co_ban"):
    """aug=co_ban: như baseline. aug=manh (Phần B1): RandomResizedCrop scale (0.25, 1), ColorJitter 0.4/0.4/0.4/0.05,
    RandAugment(num_ops=2, magnitude=9), GaussianBlur (kernel 23, sigma 0.1–2) p=0.2, RandomErasing p=0.25."""
    from torchvision import transforms as T
    if train and aug == "manh":
        return T.Compose([
            T.RandomResizedCrop(img_size, scale=(0.25, 1.0), interpolation=T.InterpolationMode.BICUBIC),
            T.RandomHorizontalFlip(),
            T.RandAugment(num_ops=2, magnitude=9),
            T.ColorJitter(brightness=0.4, contrast=0.4, saturation=0.4, hue=0.05),
            T.RandomApply([T.GaussianBlur(kernel_size=23, sigma=(0.1, 2.0))], p=0.2),
            T.ToTensor(), T.Normalize(mean, std),
            T.RandomErasing(p=0.25)])
    if train:
        return T.Compose([
            T.RandomResizedCrop(img_size, scale=(0.6, 1.0), interpolation=T.InterpolationMode.BICUBIC),
            T.RandomHorizontalFlip(),
            T.ColorJitter(brightness=0.2, contrast=0.2, saturation=0.2, hue=0.02),
            T.ToTensor(), T.Normalize(mean, std)])
    return T.Compose([
        T.Resize(int(round(img_size / 0.875)), interpolation=T.InterpolationMode.BICUBIC),
        T.CenterCrop(img_size), T.ToTensor(), T.Normalize(mean, std)])


class ImageRows:
    """Dataset torch tối giản: (tensor, nhãn, chỉ số dòng)."""

    def __init__(self, paths, labels, transform):
        from own_data import assert_not_test
        assert_not_test(paths)  # khóa test tự chụp: mọi script đọc ảnh qua đây
        self.paths, self.labels, self.transform = paths, labels, transform

    def __len__(self):
        return len(self.paths)

    def __getitem__(self, i):
        with Image.open(self.paths[i]) as im:
            im = im.convert("RGBA").convert("RGB") if im.mode in ("P", "LA") else im.convert("RGB")
        return self.transform(im), self.labels[i], i
