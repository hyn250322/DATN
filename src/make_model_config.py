"""Sinh model/model_config.json + model/labels.csv từ checkpoint, thresholds.json, classes.csv (không chép tay số nào).

T và ngưỡng lấy nguyên độ chính xác từ thresholds.json (ngưỡng được chọn với đúng T đó; làm tròn sẽ lệch quyết định ở
sát 1.0). Các trường do export_model.py ghi (tep_mo_hinh, ...) và layout được giữ lại khi chạy lại nếu cùng checkpoint.

Chạy: python -I src/make_model_config.py [--run_dir runs/b1-aug-manh] [--threshold can_bang] [--version ...]
Model chốt (2026-12-07): --run_dir runs/b1-aug-manh --version 1.0.0 --trang_thai "CHỐT ..." (xem docs/freeze.md).
"""
import argparse
import csv
import hashlib
import json
import sys
from pathlib import Path

import torch

sys.path.insert(0, str(Path(__file__).resolve().parent))  # chạy được với python -I
from model_contract import CLASSES, CONFIG, LABELS, ROOT, read_csv, validate  # noqa: E402

THRESH = ROOT / "data_meta/thresholds.json"
GIU_LAI = ("layout_dau_vao", "tep_mo_hinh", "tep_sha256", "tep_dinh_dang", "cong_cu_xuat")


def file_sha256(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def build(run_dir, threshold, version, trang_thai, ghi_chu, thresh=THRESH):
    pt = Path(run_dir) / "best.pt"
    ck = torch.load(pt, map_location="cpu", weights_only=False)
    c, dc = ck["config"], ck["config"]["data_config"]
    thresh = Path(thresh)
    th = json.loads(thresh.read_text(encoding="utf-8"))
    nguon = thresh.resolve().relative_to(ROOT).as_posix()
    img = int(c["img_size"])
    return {
        "version": version,
        "trang_thai": trang_thai,
        "ghi_chu": ghi_chu,
        "nguon_run": Path(run_dir).name,
        "kien_truc": c["model"],
        "checkpoint_epoch": ck["epoch"] + 1,
        "checkpoint_sha256": file_sha256(pt),
        "img_size": img,
        "resize_canh_ngan": int(round(img / dc["crop_pct"])),
        "crop": dc["crop_mode"],
        "noi_suy": dc["interpolation"],
        "thang_dau_vao": [0.0, 1.0],
        "mean": [float(v) for v in dc["mean"]],
        "std": [float(v) for v in dc["std"]],
        "thu_tu_kenh": "RGB",
        "layout_dau_vao": "NCHW",
        "xoay_theo_exif": True,
        "dau_ra": "logits",
        "so_lop": len(ck["classes"]),
        "thu_tu_lop": [x[0] for x in ck["classes"]],
        "nhiet_do_T": float(th["temperature"]),
        "diem_tu_choi": "msp",
        "cach_tinh_diem": "softmax(logits / nhiet_do_T), lấy giá trị lớn nhất; từ chối nếu < nguong_lam_viec_tam.gia_tri",
        "nguong_lam_viec_tam": {"ten": threshold, "gia_tri": float(th["nguong"][threshold]["gia_tri"]),
                                "nguon": nguon, "pham_vi_do": th.get("_nguon", "val + OOS_val công khai")},
        **({"che_do_3_muc": {"t_cao": float(th["che_do_3_muc"]["t_cao"]), "t_thap": float(th["che_do_3_muc"]["t_thap"]),
                              "quy_tac_hien_thi": th["che_do_3_muc"]["quy_tac_hien_thi"],
                              "nguon": nguon}} if "che_do_3_muc" in th else {}),
    }, ck["classes"]


def main(argv=None):
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser()
    ap.add_argument("--run_dir", default=str(ROOT / "runs/baseline-mnv3"))
    ap.add_argument("--threshold", default="can_bang")
    ap.add_argument("--version", default="0.1.0-tam")
    ap.add_argument("--trang_thai", default="TẠM, chưa chốt")
    ap.add_argument("--ghi_chu", default="Model TẠM để dựng ứng dụng; sẽ thay bằng model cuối. Mọi thông số tiền xử lý "
                    "trong app phải đọc từ file này.")
    ap.add_argument("--thresholds", default=str(THRESH), help="v2: data_meta/thresholds_v2.json")
    ap.add_argument("--out_dir", default=str(CONFIG.parent), help="v2: model_v2 (không ghi đè model/ của v1)")
    args = ap.parse_args(argv)
    config, labels_p = Path(args.out_dir) / CONFIG.name, Path(args.out_dir) / LABELS.name
    cfg, ck_classes = build(args.run_dir, args.threshold, args.version, args.trang_thai, args.ghi_chu, args.thresholds)
    classes = read_csv(CLASSES)
    # Thứ tự lớp (class_id) phải khớp; tên chỉ để hiển thị, lấy theo classes.csv (có thể đã đổi sau khi huấn luyện).
    ids = sorted(r["class_id"] for r in classes)
    if sorted(x[0] for x in ck_classes) != ids:
        raise SystemExit("class_id trong checkpoint khác classes.csv")
    names = {r["class_id"]: r["ten_viet"] for r in classes}
    for cid, old in ((x[0], x[1]) for x in ck_classes if names[x[0]] != x[1]):
        print(f"tên hiển thị lớp {cid}: checkpoint '{old}' -> classes.csv '{names[cid]}'")
    if config.exists():
        old = json.loads(config.read_text(encoding="utf-8"))
        if old.get("checkpoint_sha256") == cfg["checkpoint_sha256"]:
            cfg.update({k: old[k] for k in GIU_LAI if k in old})
    labels = [{"class_id": r["class_id"], "ten_viet": r["ten_viet"]}
              for r in sorted(classes, key=lambda r: int(r["class_id"]))]
    err = validate(cfg, classes, labels)
    if err:
        raise SystemExit("config không hợp lệ: " + "; ".join(err))
    config.parent.mkdir(parents=True, exist_ok=True)
    config.write_text(json.dumps(cfg, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    with labels_p.open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["class_id", "ten_viet"])
        w.writeheader()
        w.writerows(labels)
    print(json.dumps({k: v for k, v in cfg.items() if k != "thu_tu_lop"}, ensure_ascii=False, indent=1))
    print(f"thu_tu_lop: {cfg['thu_tu_lop']}")
    print(f"ghi {config}, {labels_p}")


if __name__ == "__main__":
    main()
