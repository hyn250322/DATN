"""v2: trích đặc trưng model nền (runs/baseline-mnv3, biến đổi val) cho mọi ảnh OOS de_danh (trang_thai = ok) ->
đệm runs/baseline-mnv3/cache/de_danh.npz. Chỉ dùng để dò trùng (cosine >= 0.95) khi lọc ảnh train bổ sung v2.
Chạy: python -I src/v2_feat_de_danh.py
"""
import csv
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from data_common import ROOT, load_roots  # noqa: E402
from infer_common import cached_extract, load_model, pick_device  # noqa: E402


def de_danh_rows():
    with (ROOT / "data_meta/out_of_scope.csv").open(encoding="utf-8-sig") as f:
        return sorted((r for r in csv.DictReader(f) if r["split_oos"] == "de_danh" and r["trang_thai"] == "ok"),
                      key=lambda r: r["image_id"])


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    import torch
    torch.set_num_threads(1)  # máy nóng / tự tắt khi CPU 100% (2026-12-08): giới hạn luồng
    run = ROOT / "runs/baseline-mnv3"
    dev = pick_device("cpu")
    model, cfg, _ = load_model(run, device=dev)
    rows = de_danh_rows()
    print(len(rows), "ảnh de_danh", flush=True)
    f, _ = cached_extract(run, "de_danh", rows, model, cfg, load_roots(ROOT / "data_meta/data_roots.json"), dev,
                          batch_size=32, num_workers=0, log_every=50)
    print(f.shape)


if __name__ == "__main__":
    main()
