"""Hợp đồng model: model/model_config.json + model/labels.csv là NƠI DUY NHẤT chứa thông số mà app và script xuất cần.

- validate(cfg, classes, labels) -> danh sách lỗi (rỗng = hợp lệ). Không ném lỗi để test và script cùng dùng.
- build_preprocess(cfg): biến đổi ảnh dựng từ config (không hard-code), test đối chiếu với build_transforms lúc train.
- Chỉ số đầu ra i của model ứng với class_id = cfg["thu_tu_lop"][i] (KHÔNG suy từ thứ tự dòng của CSV).
"""
import csv
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CONFIG = ROOT / "model/model_config.json"
LABELS = ROOT / "model/labels.csv"
CLASSES = ROOT / "data_meta/classes.csv"
REQUIRED = {"version": str, "trang_thai": str, "nguon_run": str, "kien_truc": str, "checkpoint_sha256": str,
            "img_size": int, "resize_canh_ngan": int, "crop": str, "noi_suy": str, "thang_dau_vao": list, "mean": list,
            "std": list, "thu_tu_kenh": str, "layout_dau_vao": str, "xoay_theo_exif": bool, "dau_ra": str,
            "so_lop": int, "thu_tu_lop": list, "nhiet_do_T": float, "diem_tu_choi": str, "nguong_lam_viec_tam": dict,
            "ghi_chu": str}


def read_csv(path):
    with Path(path).open(encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


def load_config(path=CONFIG):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def validate(cfg, classes, labels):
    """cfg: dict; classes, labels: list dòng CSV (class_id, ten_viet, ...)."""
    err = []
    for k, t in REQUIRED.items():
        if k not in cfg:
            err.append(f"thiếu khóa {k}")
        elif not isinstance(cfg[k], t) or (t is int and isinstance(cfg[k], bool)):
            err.append(f"{k}: kiểu {type(cfg[k]).__name__}, cần {t.__name__}")
    if err:
        return err
    if cfg["img_size"] <= 0 or cfg["resize_canh_ngan"] < cfg["img_size"]:
        err.append("cần 0 < img_size <= resize_canh_ngan")
    for k in ("mean", "std"):
        if len(cfg[k]) != 3 or not all(isinstance(v, float) and 0 < v < 1 for v in cfg[k]):
            err.append(f"{k}: cần 3 số thực trong (0, 1)")
    if cfg["thang_dau_vao"] != [0.0, 1.0]:
        err.append("thang_dau_vao: cần [0.0, 1.0] (chia 255 trước khi chuẩn hóa)")
    if cfg["thu_tu_kenh"] != "RGB":
        err.append("thu_tu_kenh: cần RGB")
    if cfg["layout_dau_vao"] not in ("NCHW", "NHWC"):
        err.append("layout_dau_vao: cần NCHW hoặc NHWC")
    if cfg["dau_ra"] != "logits":
        err.append("dau_ra: cần logits (app tự chia T rồi softmax)")
    if cfg["nhiet_do_T"] <= 0:
        err.append("nhiet_do_T phải > 0")
    if cfg["diem_tu_choi"] != "msp":
        err.append("diem_tu_choi: hiện chỉ hỗ trợ msp")
    t = cfg["nguong_lam_viec_tam"].get("gia_tri")
    if not isinstance(t, float) or not 0 < t < 1:
        err.append("nguong_lam_viec_tam.gia_tri: cần số thực trong (0, 1)")
    ids = cfg["thu_tu_lop"]
    if not all(isinstance(i, str) for i in ids):
        err.append("thu_tu_lop: class_id phải là chuỗi")
    if len(ids) != cfg["so_lop"] or len(set(ids)) != len(ids):
        err.append(f"thu_tu_lop: {len(ids)} phần tử / {len(set(ids))} khác nhau, so_lop = {cfg['so_lop']}")
    cc = {r["class_id"]: r["ten_viet"] for r in classes}
    ll = {r["class_id"]: r["ten_viet"] for r in labels}
    if set(ids) != set(cc):
        err.append(f"thu_tu_lop khác classes.csv: {sorted(set(ids) ^ set(cc))}")
    if len(labels) != len(ll) or ll != cc:
        err.append("labels.csv không khớp classes.csv (class_id, ten_viet)")
    if labels and list(labels[0]) != ["class_id", "ten_viet"]:
        err.append(f"labels.csv: cột {list(labels[0])}, cần class_id, ten_viet")
    return err


def build_preprocess(cfg):
    """PIL RGB -> tensor CHW đã chuẩn hóa, đúng theo config."""
    from torchvision import transforms as T
    inter = {"bicubic": T.InterpolationMode.BICUBIC}[cfg["noi_suy"]]
    if cfg["crop"] != "center":
        raise ValueError(f"crop {cfg['crop']} chưa hỗ trợ")
    return T.Compose([T.Resize(cfg["resize_canh_ngan"], interpolation=inter), T.CenterCrop(cfg["img_size"]),
                      T.ToTensor(), T.Normalize(cfg["mean"], cfg["std"])])
