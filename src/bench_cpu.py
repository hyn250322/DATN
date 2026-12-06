"""Đo trên CPU máy này: số tham số, kích thước file FP32 (state_dict), độ trễ suy luận 1 ảnh, 1 luồng.

- Mỗi mô hình: timm.create_model(<tên>, pretrained=False, num_classes=30) — trọng số không ảnh hưởng độ trễ/kích thước;
  nếu có --run_dir thì nạp best.pt của run (đúng kiến trúc + trọng số đã huấn luyện).
- torch.set_num_threads(1), eval + inference_mode, đầu vào 1×3×224×224 ngẫu nhiên (seed 0); khởi động --warmup lần
  rồi đo --repeat lần (time.perf_counter). Báo trung bình, độ lệch chuẩn, trung vị, p90 (ms).
- Kích thước FP32 = số byte của torch.save(state_dict) (chưa nén, chưa lượng tử hóa). Đây là PyTorch eager trên CPU,
  KHÔNG phải LiteRT/ONNX trên điện thoại (Việc 9 đo lại).
Đầu ra: runs/bench_cpu/bench_cpu.json + .csv

Chạy: python -I src/bench_cpu.py                       (4 ứng viên mặc định, kiến trúc)
      python -I src/bench_cpu.py --run_dir runs/cmp-mnv3l runs/cmp-effl0 ...
"""
import argparse
import csv
import io
import json
import platform
import statistics
import sys
import time
from pathlib import Path

import torch

sys.path.insert(0, str(Path(__file__).resolve().parent))  # chạy được với python -I
from data_common import ROOT  # noqa: E402

CANDIDATES = ["mobilenetv3_large_100.ra_in1k", "tf_efficientnet_lite0.in1k", "mobilenetv3_small_100.lamb_in1k"]


def build(name=None, run_dir=None, num_classes=30):
    import timm
    if run_dir:
        ck = torch.load(Path(run_dir) / "best.pt", map_location="cpu", weights_only=False)
        m = timm.create_model(ck["config"]["model"], pretrained=False, num_classes=len(ck["classes"]))
        m.load_state_dict(ck["model"])
        return m, ck["config"]["model"], ck["config"].get("img_size", 224)
    return timm.create_model(name, pretrained=False, num_classes=num_classes), name, 224


def bench(model, img_size=224, warmup=10, repeat=100):
    torch.manual_seed(0)
    x = torch.randn(1, 3, img_size, img_size)
    model.eval()
    ts = []
    with torch.inference_mode():
        for _ in range(warmup):
            model(x)
        for _ in range(repeat):
            t = time.perf_counter()
            model(x)
            ts.append((time.perf_counter() - t) * 1000)
    ts.sort()
    return {"mean_ms": statistics.fmean(ts), "std_ms": statistics.stdev(ts) if len(ts) > 1 else 0.0,
            "median_ms": statistics.median(ts), "p90_ms": ts[int(0.9 * (len(ts) - 1))], "repeat": repeat,
            "warmup": warmup}


def fp32_bytes(model):
    buf = io.BytesIO()
    torch.save({k: v.float() if v.is_floating_point() else v for k, v in model.state_dict().items()}, buf)
    return buf.getbuffer().nbytes


def main(argv=None):
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser()
    ap.add_argument("--models", nargs="*", default=CANDIDATES)
    ap.add_argument("--run_dir", nargs="*", help="đo các run đã huấn luyện (thay cho --models)")
    ap.add_argument("--warmup", type=int, default=10)
    ap.add_argument("--repeat", type=int, default=100)
    ap.add_argument("--threads", type=int, default=1)
    ap.add_argument("--out", default=str(ROOT / "runs/bench_cpu"))
    args = ap.parse_args(argv)
    torch.set_num_threads(args.threads)
    env = {"python": platform.python_version(), "torch": torch.__version__, "platform": platform.platform(),
           "processor": platform.processor(), "threads": torch.get_num_threads(),
           "thoi_gian": time.strftime("%Y-%m-%d %H:%M:%S")}
    import timm
    env["timm"] = timm.__version__
    jobs = [(None, r) for r in args.run_dir] if args.run_dir else [(m, None) for m in args.models]
    res = []
    for k, (name, rd) in enumerate(jobs, 1):
        model, mname, size = build(name, rd)
        t0 = time.time()
        b = bench(model, size, args.warmup, args.repeat)
        rec = {"model": mname, "run_dir": rd or "", "img_size": size,
               "params": int(sum(p.numel() for p in model.parameters())), "fp32_mb": fp32_bytes(model) / 1e6, **b}
        res.append(rec)
        print(f"[{k}/{len(jobs)}] {mname}: {rec['params'] / 1e6:.2f} M tham số, {rec['fp32_mb']:.1f} MB FP32, "
              f"{b['mean_ms']:.1f} ± {b['std_ms']:.1f} ms (trung vị {b['median_ms']:.1f}, p90 {b['p90_ms']:.1f}) "
              f"[{time.time() - t0:.0f}s]", flush=True)
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    (out / "bench_cpu.json").write_text(json.dumps({"env": env, "ket_qua": res}, ensure_ascii=False, indent=1),
                                        encoding="utf-8")
    with (out / "bench_cpu.csv").open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(res[0]))
        w.writeheader()
        w.writerows(res)
    print(json.dumps(env, ensure_ascii=False))
    print(f"ghi {out}")
    return res


if __name__ == "__main__":
    main()
