"""So sánh PyTorch với bản đã xuất trên 1 000 ảnh val_sạch (seed cố định) -> docs/export_report.md.

Tiền xử lý dựng từ model/model_config.json (đúng hợp đồng app sẽ dùng). Chỉ đọc ảnh val; KHÔNG đọc test tự chụp.
Báo: tỉ lệ trùng top-1 (chấp nhận >= 99.5%), trùng tập top-3, độ lệch logit và MSP, trùng quyết định chấp nhận/từ chối ở
ngưỡng làm việc, top-1 hai bản, kích thước, độ trễ CPU 1 luồng, cặp dễ nhầm. Không đạt -> thoát mã 1.

Backend theo đuôi tệp: .tflite (ai_edge_litert.interpreter.Interpreter), .onnx (onnxruntime.InferenceSession).
--backend torchscript: CHỈ để thử đường chạy của script (không phải bản xuất mobile; ghi vào <run>/export_verify/, không
ghi docs/export_report.md).

Chạy: python src/verify_export.py --model_file model/baseline-mnv3_fp32.tflite [--data_roots ...]
"""
import argparse
import json
import random
import statistics
import sys
import time
from pathlib import Path

import numpy as np
import torch

sys.path.insert(0, str(Path(__file__).resolve().parent))  # chạy được với python -I
from data_common import ImageRows, load_split_rows, load_val_near_dup  # noqa: E402
from infer_common import load_model, resolve_roots  # noqa: E402
from data_common import resolve_path  # noqa: E402
from make_model_config import file_sha256  # noqa: E402
from metrics_common import confusable_summary, confusion, softmax  # noqa: E402
from model_contract import CLASSES, CONFIG, LABELS, ROOT, build_preprocess, load_config, read_csv, validate  # noqa: E402

DOC = ROOT / "docs/export_report.md"
ACCEPT_TOP1 = 0.995


def compare(a, b, y, T, thr):
    """a: logits PyTorch, b: logits bản xuất, y: nhãn -> dict chỉ số."""
    d = np.abs(a - b)
    pa, pb = softmax(a / T).max(1), softmax(b / T).max(1)
    ta, tb = np.argsort(-a, 1)[:, :3], np.argsort(-b, 1)[:, :3]
    return {"n": int(len(y)), "trung_top1": float((a.argmax(1) == b.argmax(1)).mean()),
            "so_anh_lech_top1": int((a.argmax(1) != b.argmax(1)).sum()),
            "trung_tap_top3": float((np.sort(ta, 1) == np.sort(tb, 1)).all(1).mean()),
            "lech_logit_tb": float(d.mean()), "lech_logit_p99": float(np.quantile(d, 0.99)), "lech_logit_max": float(d.max()),
            "lech_msp_tb": float(np.abs(pa - pb).mean()), "lech_msp_max": float(np.abs(pa - pb).max()),
            "trung_quyet_dinh_nguong": float(((pa >= thr) == (pb >= thr)).mean()),
            "top1_pytorch": float((a.argmax(1) == y).mean()), "top1_ban_xuat": float((b.argmax(1) == y).mean())}


def pick_rows(n, seed):
    near = load_val_near_dup()
    clean = sorted((r for r in load_split_rows()["val"] if r["image_id"] not in near), key=lambda r: r["image_id"])
    return random.Random(seed).sample(clean, min(n, len(clean))), len(clean)


class TfliteBackend:
    name = "LiteRT (ai_edge_litert.interpreter.Interpreter, 1 luồng)"

    def __init__(self, path):
        from ai_edge_litert.interpreter import Interpreter
        self.it = Interpreter(model_path=str(path), num_threads=1)
        self.it.allocate_tensors()
        self.i, self.o = self.it.get_input_details()[0], self.it.get_output_details()[0]
        self.shape = tuple(int(v) for v in self.i["shape"])

    def __call__(self, x):
        self.it.set_tensor(self.i["index"], x.astype(self.i["dtype"]))
        self.it.invoke()
        return self.it.get_tensor(self.o["index"])


class OnnxBackend:
    name = "ONNX Runtime (CPUExecutionProvider, 1 luồng)"

    def __init__(self, path):
        import onnxruntime as ort
        so = ort.SessionOptions()
        so.intra_op_num_threads = 1
        so.inter_op_num_threads = 1
        self.s = ort.InferenceSession(str(path), so, providers=["CPUExecutionProvider"])
        self.inp = self.s.get_inputs()[0]
        self.shape = tuple(self.inp.shape)

    def __call__(self, x):
        return self.s.run(None, {self.inp.name: x})[0]


class TorchScriptBackend:
    name = "TorchScript (CHỈ thử đường chạy, không phải bản xuất mobile)"

    def __init__(self, model, size):
        self.m = torch.jit.trace(model, torch.zeros(1, 3, size, size))
        self.shape = (1, 3, size, size)

    @torch.inference_mode()
    def __call__(self, x):
        return self.m(torch.from_numpy(x)).numpy()


def to_layout(x, shape):
    """x NCHW -> theo layout đầu vào thực của bản xuất (kiểm tra từ shape, không giả định)."""
    if shape[1] == 3:
        return x
    if shape[-1] == 3:
        return x.transpose(0, 2, 3, 1)
    raise ValueError(f"shape đầu vào lạ: {shape}")


def latency(fn, x, warmup=10, repeat=100):
    for _ in range(warmup):
        fn(x)
    ts = []
    for _ in range(repeat):
        t = time.perf_counter()
        fn(x)
        ts.append((time.perf_counter() - t) * 1000)
    ts.sort()
    return {"tb_ms": statistics.fmean(ts), "lech_chuan_ms": statistics.stdev(ts), "trung_vi_ms": statistics.median(ts),
            "p90_ms": ts[int(0.9 * (len(ts) - 1))], "so_lan": repeat}


def main(argv=None):
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser()
    ap.add_argument("--model_file")
    ap.add_argument("--backend", default="auto", choices=["auto", "torchscript"])
    ap.add_argument("--run_dir", default=str(ROOT / "runs/baseline-mnv3"))
    ap.add_argument("--checkpoint", default="best.pt")
    ap.add_argument("--config", default=str(CONFIG))
    ap.add_argument("--data_roots")
    ap.add_argument("--n", type=int, default=1000)
    ap.add_argument("--seed", type=int, default=42)
    ap.add_argument("--report", default=str(DOC))
    args = ap.parse_args(argv)
    torch.set_num_threads(1)

    cfg = load_config(args.config)
    err = validate(cfg, read_csv(CLASSES), read_csv(LABELS))
    if err:
        raise SystemExit("hợp đồng model lỗi: " + "; ".join(err))
    pt = Path(args.run_dir) / args.checkpoint
    if file_sha256(pt) != cfg["checkpoint_sha256"]:
        raise SystemExit(f"{pt} khác checkpoint trong config")
    model, ck_cfg, ck = load_model(args.run_dir, args.checkpoint, "cpu")
    if [c[0] for c in ck["classes"]] != cfg["thu_tu_lop"]:
        raise SystemExit("thứ tự lớp trong checkpoint khác thu_tu_lop của config")
    smoke = args.backend == "torchscript"
    if smoke:
        be, mfile, size = TorchScriptBackend(model, cfg["img_size"]), None, None
    else:
        if not args.model_file:
            raise SystemExit("cần --model_file")
        mfile = Path(args.model_file)
        be = {".tflite": TfliteBackend, ".onnx": OnnxBackend}[mfile.suffix.lower()](mfile)
        size = mfile.stat().st_size
    print(f"backend: {be.name}; shape đầu vào {be.shape}", flush=True)

    rows, n_clean = pick_rows(args.n, args.seed)
    roots = resolve_roots(ck_cfg, args.data_roots)
    lab = {c: i for i, c in enumerate(cfg["thu_tu_lop"])}
    y = np.array([lab[r["class_id"]] for r in rows])
    ds = ImageRows([resolve_path(r, roots) for r in rows], y.tolist(), build_preprocess(cfg))
    a, b = np.zeros((len(rows), cfg["so_lop"]), np.float32), np.zeros((len(rows), cfg["so_lop"]), np.float32)
    t0 = time.time()
    for i in range(len(rows)):
        x = ds[i][0][None]
        with torch.inference_mode():
            a[i] = model(x).numpy()[0]
        b[i] = be(to_layout(x.numpy(), be.shape))[0]
        if (i + 1) % 100 == 0 or i + 1 == len(rows):
            print(f"so sánh {i + 1}/{len(rows)} ảnh ({time.time() - t0:.0f}s)", flush=True)
    T, thr = cfg["nhiet_do_T"], cfg["nguong_lam_viec_tam"]["gia_tri"]
    m = compare(a, b, y, T, thr)
    x0 = ds[0][0][None]
    with torch.inference_mode():
        lat_pt = latency(lambda v: model(v), x0)
    lat_ex = latency(be, to_layout(x0.numpy(), be.shape))
    classes = ck["classes"]
    K = cfg["so_lop"]
    cap_a = confusable_summary(confusion(y, a.argmax(1), K), classes)
    cap_b = confusable_summary(confusion(y, b.argmax(1), K), classes)
    dat = m["trung_top1"] >= ACCEPT_TOP1
    res = {"backend": be.name, "shape_dau_vao": [str(v) for v in be.shape], "chi_so": m, "tre_pytorch": lat_pt,
           "tre_ban_xuat": lat_ex, "kich_thuoc_byte": size, "dat": dat, "nguong_chap_nhan_top1": ACCEPT_TOP1,
           "n_val_sach": n_clean, "seed": args.seed, "phien_ban_config": cfg["version"]}
    out = Path(args.run_dir) / "export_verify"
    out.mkdir(parents=True, exist_ok=True)
    tag = "smoke_torchscript" if smoke else (mfile.stem if mfile else "")
    (out / f"{tag}.json").write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    L = ["# Kiểm tra bản xuất model", "",
         f"Sinh bởi `src/verify_export.py`. Model **{cfg['trang_thai']}** (`{cfg['nguon_run']}`, {cfg['kien_truc']}, config "
         f"{cfg['version']}). Bản xuất: `{mfile.name if mfile else '(thử đường chạy)'}`, backend: {be.name}, shape đầu vào "
         f"{be.shape}. Mẫu: {m['n']} ảnh val_sạch (trong {n_clean}), seed {args.seed}; không dùng test.", "",
         f"**Kết luận: {'ĐẠT' if dat else 'KHÔNG ĐẠT'}** (trùng top-1 {m['trung_top1']:.2%}, ngưỡng ≥ {ACCEPT_TOP1:.1%}; "
         f"lệch {m['so_anh_lech_top1']} ảnh).", "",
         "| Chỉ số | Giá trị |", "|---|---|",
         f"| Trùng top-1 | {m['trung_top1']:.4%} |", f"| Trùng tập top-3 | {m['trung_tap_top3']:.4%} |",
         f"| Lệch logit: trung bình / p99 / lớn nhất | {m['lech_logit_tb']:.6f} / {m['lech_logit_p99']:.6f} / {m['lech_logit_max']:.6f} |",
         f"| Lệch MSP sau T: trung bình / lớn nhất | {m['lech_msp_tb']:.7f} / {m['lech_msp_max']:.7f} |",
         f"| Trùng quyết định chấp nhận/từ chối ở ngưỡng {thr:.4f} | {m['trung_quyet_dinh_nguong']:.4%} |",
         f"| top-1 trên mẫu: PyTorch / bản xuất | {m['top1_pytorch']:.4f} / {m['top1_ban_xuat']:.4f} |",
         f"| Kích thước tệp | {'–' if size is None else f'{size / 1e6:.2f} MB'} |",
         f"| Trễ CPU 1 luồng, PyTorch: TB ± lệch chuẩn (trung vị, p90) | {lat_pt['tb_ms']:.1f} ± {lat_pt['lech_chuan_ms']:.1f} ms ({lat_pt['trung_vi_ms']:.1f}, {lat_pt['p90_ms']:.1f}) |",
         f"| Trễ CPU 1 luồng, bản xuất: TB ± lệch chuẩn (trung vị, p90) | {lat_ex['tb_ms']:.1f} ± {lat_ex['lech_chuan_ms']:.1f} ms ({lat_ex['trung_vi_ms']:.1f}, {lat_ex['p90_ms']:.1f}) |",
         "", "## Cặp dễ nhầm trên mẫu (nhầm trong nhóm / n của nhóm)", "", "| Nhóm | PyTorch | Bản xuất |", "|---|---|---|"]
    L += [f"| {g} | {cap_a[g]['nham_trong_nhom']}/{cap_a[g]['n']} | {cap_b[g]['nham_trong_nhom']}/{cap_b[g]['n']} |" for g in cap_a]
    L += ["", "Độ trễ đo trên CPU của máy chạy script, chưa phải điện thoại. Mẫu 1 000 ảnh nên số cặp dễ nhầm chỉ để so "
          "hai bản với nhau, không phải đánh giá mô hình."]
    text = "\n".join(L) + "\n"
    if smoke:
        (out / "smoke_torchscript.md").write_text(text, encoding="utf-8")
    else:
        Path(args.report).parent.mkdir(parents=True, exist_ok=True)
        Path(args.report).write_text(text, encoding="utf-8")
    print(text)
    if not dat:
        raise SystemExit(1)
    return res


if __name__ == "__main__":
    main()
