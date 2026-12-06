"""Xuất checkpoint trong model/model_config.json sang định dạng chạy trên điện thoại (bản FP32, chưa lượng tử hóa).

  --to litert: litert_torch.convert(model.eval(), (mẫu,)).export(tệp.tflite)  [theo README google-ai-edge/litert-torch]
               Công cụ chỉ chạy trên Linux/macOS (litert-converter không có wheel Windows) -> chạy trên Kaggle/Colab.
  --to onnx:   torch.onnx.export(model, (mẫu,), tệp.onnx, dynamo=True)        [cần onnx + onnxscript; dự phòng]
Đầu vào giữ NCHW như PyTorch; đầu ra là logits. Sau khi xuất, ghi tên tệp + sha256 + định dạng vào model_config.json.
Thư viện được nhập lúc chạy: chưa cài thì báo rõ, KHÔNG tự cài. Sau đó PHẢI chạy src/verify_export.py.

Chạy: python src/export_model.py --to litert --run_dir <thư mục có best.pt>
"""
import argparse
import importlib.metadata as md
import json
import sys
from pathlib import Path

import torch

sys.path.insert(0, str(Path(__file__).resolve().parent))  # chạy được với python -I
from infer_common import load_model  # noqa: E402
from make_model_config import file_sha256  # noqa: E402
from model_contract import CONFIG, ROOT, load_config  # noqa: E402


def version_of(pkg):
    try:
        return md.version(pkg)
    except md.PackageNotFoundError:
        return None


def export_litert(model, sample, out):
    try:
        import litert_torch
    except ImportError as e:
        raise SystemExit(f"chưa có litert_torch ({e}). Chỉ cài được trên Linux/macOS; xem docs/export_options.md.")
    litert_torch.convert(model, (sample,)).export(str(out))
    return f"litert-torch {version_of('litert-torch')}"


def export_onnx(model, sample, out):
    missing = [p for p in ("onnx", "onnxscript") if version_of(p) is None]
    if missing:
        raise SystemExit(f"chưa cài {missing}; hỏi người dùng trước khi cài (xem docs/export_options.md).")
    torch.onnx.export(model, (sample,), str(out), dynamo=True)
    return f"torch.onnx (dynamo) torch {torch.__version__}, onnx {version_of('onnx')}, onnxscript {version_of('onnxscript')}"


def main(argv=None):
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser()
    ap.add_argument("--to", required=True, choices=["litert", "onnx"])
    ap.add_argument("--run_dir", default=str(ROOT / "runs/baseline-mnv3"))
    ap.add_argument("--checkpoint", default="best.pt")
    ap.add_argument("--config", default=str(CONFIG))
    ap.add_argument("--out_dir", default=str(ROOT / "model"))
    args = ap.parse_args(argv)
    cfg = load_config(args.config)
    pt = Path(args.run_dir) / args.checkpoint
    sha = file_sha256(pt)
    if sha != cfg["checkpoint_sha256"]:
        raise SystemExit(f"{pt} (sha256 {sha[:12]}…) khác checkpoint trong config ({cfg['checkpoint_sha256'][:12]}…)")
    model, ck_cfg, _ = load_model(args.run_dir, args.checkpoint, "cpu")
    torch.manual_seed(0)
    sample = torch.randn(1, 3, cfg["img_size"], cfg["img_size"])
    ext, fn = {"litert": (".tflite", export_litert), "onnx": (".onnx", export_onnx)}[args.to]
    out = Path(args.out_dir) / f"{cfg['nguon_run']}_fp32{ext}"
    out.parent.mkdir(parents=True, exist_ok=True)
    tool = fn(model, sample, out)
    size = out.stat().st_size
    cfg.update(tep_mo_hinh=out.name, tep_sha256=file_sha256(out), tep_dinh_dang=args.to, layout_dau_vao="NCHW",
               cong_cu_xuat=tool)
    Path(args.config).write_text(json.dumps(cfg, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(f"xuất {out} ({size / 1e6:.2f} MB) bằng {tool}; đã cập nhật {args.config}")
    print("Bước tiếp: python src/verify_export.py --model_file " + str(out))
    return out


if __name__ == "__main__":
    main()
