"""So tiền xử lý Dart (app/tool/dump_tensors.dart) với Python trên ảnh val_sạch: tensor, top-1, quyết định từ chối.

Chạy best.pt (PyTorch) trên cả hai tensor nên đo được ảnh hưởng của tiền xử lý mà chưa cần .tflite. Không dùng test.
Ra docs/app_preprocess_report.md và runs/<run>/app_preprocess/.
"""
import argparse
import json
import subprocess
import sys
import time
from pathlib import Path

import numpy as np
import torch
from PIL import Image, ImageOps

sys.path.insert(0, str(Path(__file__).resolve().parent))
from data_common import resolve_path  # noqa: E402
from infer_common import load_model, resolve_roots  # noqa: E402
from metrics_common import confusable_summary, confusion  # noqa: E402
from model_contract import ROOT, build_preprocess, load_config  # noqa: E402
from verify_export import pick_rows  # noqa: E402


def main(argv=None):
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--n", type=int, default=300)
    ap.add_argument("--seed", type=int, default=42)
    ap.add_argument("--data_roots", default="data_meta/data_roots.json")
    args = ap.parse_args(argv)
    torch.set_num_threads(2)
    cfg = load_config()
    run_dir = ROOT / "runs" / cfg["nguon_run"]
    out = run_dir / "app_preprocess"
    out.mkdir(parents=True, exist_ok=True)

    model, ck_cfg, ck = load_model(run_dir, "best.pt", "cpu")
    rows, n_clean = pick_rows(args.n, args.seed)
    roots = resolve_roots(ck_cfg, args.data_roots)
    paths = [Path(resolve_path(r, roots)).resolve() for r in rows]
    missing = [p for p in paths if not p.exists()]
    if missing:
        raise SystemExit(f"thiếu {len(missing)} ảnh, ví dụ {missing[0]}")
    lst = out / "list.txt"
    lst.write_text("\n".join(str(p) for p in paths) + "\n", encoding="utf-8")
    bin_path = out / "dart.bin"
    t0 = time.time()
    subprocess.run(f'dart run tool/dump_tensors.dart "{lst}" "{bin_path}"', cwd=ROOT / "app", check=True, shell=True)
    dart_s = time.time() - t0
    print(f"Dart xong {dart_s:.0f}s", flush=True)

    s = cfg["img_size"]
    dart = np.memmap(bin_path, dtype="<f4", mode="r").reshape(len(paths), 3, s, s)
    tf = build_preprocess(cfg)
    lab = {c: i for i, c in enumerate(cfg["thu_tu_lop"])}
    y = np.array([lab[r["class_id"]] for r in rows])
    T, thr = cfg["nhiet_do_T"], cfg["nguong_lam_viec_tam"]["gia_tri"]
    py_top, da_top, py_msp, da_msp, mae, mx, exif = [], [], [], [], [], [], 0
    t0 = time.time()
    for i, p in enumerate(paths):
        with Image.open(p) as im:
            exif += im.getexif().get(0x0112, 1) != 1
            f = ImageOps.exif_transpose(im)
            f = f.convert("RGBA").convert("RGB") if f.mode in ("P", "LA") else f.convert("RGB")
        a = tf(f)
        b = torch.from_numpy(np.array(dart[i]))
        d = (a - b).abs()
        mae.append(float(d.mean()))
        mx.append(float(d.max()))
        with torch.inference_mode():
            pa, pb = (model(a[None])[0] / T).softmax(0), (model(b[None])[0] / T).softmax(0)
        py_top.append(int(pa.argmax()))
        da_top.append(int(pb.argmax()))
        py_msp.append(float(pa.max()))
        da_msp.append(float(pb.max()))
        if (i + 1) % 50 == 0 or i + 1 == len(paths):
            print(f"so {i + 1}/{len(paths)} ảnh ({time.time() - t0:.0f}s)", flush=True)
    py_top, da_top, py_msp, da_msp = map(np.array, (py_top, da_top, py_msp, da_msp))
    mae, mx = np.array(mae), np.array(mx)
    pa_ok, pb_ok = py_msp >= thr, da_msp >= thr
    res = {
        "n": len(paths), "n_val_sach": n_clean, "seed": args.seed, "anh_co_exif_xoay": int(exif),
        "trung_top1": float((py_top == da_top).mean()), "lech_top1_so_anh": int((py_top != da_top).sum()),
        "top1_python": float((py_top == y).mean()), "top1_dart": float((da_top == y).mean()),
        "trung_quyet_dinh": float((pa_ok == pb_ok).mean()), "lech_quyet_dinh_so_anh": int((pa_ok != pb_ok).sum()),
        "chap_nhan_python": float(pa_ok.mean()), "chap_nhan_dart": float(pb_ok.mean()),
        "lech_msp_tb": float(np.abs(py_msp - da_msp).mean()), "lech_msp_max": float(np.abs(py_msp - da_msp).max()),
        "lech_tensor_tb": float(mae.mean()), "lech_tensor_max_theo_anh_trung_vi": float(np.median(mx)),
        "lech_tensor_max": float(mx.max()), "dart_giay_tren_may_nay": round(dart_s, 1),
    }
    (out / "result.json").write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    k = len(cfg["thu_tu_lop"])
    cm_py, cm_da = confusion(y, py_top, k), confusion(y, da_top, k)
    pairs_py, pairs_da = confusable_summary(cm_py, ck["classes"]), confusable_summary(cm_da, ck["classes"])
    md = ["# So tiền xử lý Dart với Python", "",
          f"Sinh bởi `src/check_app_preprocess.py`. {res['n']} ảnh val_sạch (trong {n_clean}), seed {args.seed}; không dùng test. "
          "Cả hai tensor chạy qua cùng `best.pt` (PyTorch) nên bảng này chỉ đo ảnh hưởng của giải mã và tiền xử lý. "
          "Dart chạy trên máy tính, chưa đo trên điện thoại.", "",
          "| Chỉ số | Giá trị |", "|---|---|",
          f"| Trùng top-1 Dart/Python | {res['trung_top1']:.2%} (lệch {res['lech_top1_so_anh']} ảnh) |",
          f"| top-1 đúng: Python / Dart | {res['top1_python']:.4f} / {res['top1_dart']:.4f} |",
          f"| Trùng quyết định ở ngưỡng {thr:.4f} | {res['trung_quyet_dinh']:.2%} (lệch {res['lech_quyet_dinh_so_anh']} ảnh) |",
          f"| Tỉ lệ chấp nhận: Python / Dart | {res['chap_nhan_python']:.4f} / {res['chap_nhan_dart']:.4f} |",
          f"| Lệch MSP: trung bình / lớn nhất | {res['lech_msp_tb']:.6f} / {res['lech_msp_max']:.6f} |",
          f"| Lệch tensor sau chuẩn hóa: trung bình / trung vị của max theo ảnh / lớn nhất | {res['lech_tensor_tb']:.6f} / {res['lech_tensor_max_theo_anh_trung_vi']:.4f} / {res['lech_tensor_max']:.4f} |",
          f"| Ảnh có EXIF xoay trong mẫu | {res['anh_co_exif_xoay']} |",
          "", "Cặp dễ nhầm trên mẫu (chỉ để so hai đường tiền xử lý, không phải đánh giá mô hình):",
          "", "| Nhóm | Python (nhầm trong nhóm / n) | Dart |", "|---|---|---|"]
    md += [f"| {g} | {v['nham_trong_nhom']}/{v['n']} | {pairs_da[g]['nham_trong_nhom']}/{pairs_da[g]['n']} |" for g, v in pairs_py.items()]
    md.append("")
    (ROOT / "docs/app_preprocess_report.md").write_text("\n".join(md), encoding="utf-8")
    print("\n".join(md))


if __name__ == "__main__":
    main()
