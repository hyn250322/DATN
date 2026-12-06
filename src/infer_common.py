"""Trích đặc trưng + logits từ checkpoint (dùng chung cho val_leak_audit.py và calibrate.py).

Đặc trưng = đầu ra lớp trước phân loại: timm `forward_head(forward_features(x), pre_logits=True)` (1280 chiều với
mobilenetv3_large_100); logits = classifier(đặc trưng) (đã kiểm tra khớp với model(x)). Biến đổi ảnh = biến đổi val
(không tăng cường). Kết quả lưu đệm ở <run_dir>/cache/<ten>.npz để các script sau dùng lại.
"""
import json
import time
from pathlib import Path

import numpy as np
import torch

from data_common import ROOT, ImageRows, build_transforms, load_roots, resolve_path


def pick_device(name="auto"):
    if name == "auto":
        return torch.device("cuda" if torch.cuda.is_available() else "cpu")
    return torch.device(name)


def load_model(run_dir, checkpoint="best.pt", device="cpu"):
    import timm
    ck = torch.load(Path(run_dir) / checkpoint, map_location=device, weights_only=False)
    cfg = ck["config"]
    model = timm.create_model(cfg["model"], pretrained=False, num_classes=len(ck["classes"]))
    model.load_state_dict(ck["model"])
    model.to(device).eval()
    return model, cfg, ck


def resolve_roots(cfg, override=None):
    p = Path(override or cfg["data_roots"])
    return load_roots(p if p.is_absolute() else ROOT / p)


@torch.no_grad()
def extract(model, cfg, rows, roots, device, batch_size=128, num_workers=2, log_every=20, tag=""):
    """-> (feats float32 [N, D], logits float32 [N, K]) theo đúng thứ tự rows."""
    amp = device.type == "cuda"
    dc = cfg["data_config"]
    ds = ImageRows([resolve_path(r, roots) for r in rows], [0] * len(rows),
                   build_transforms(cfg["img_size"], dc["mean"], dc["std"], train=False))
    dl = torch.utils.data.DataLoader(ds, batch_size=batch_size, shuffle=False, num_workers=num_workers, pin_memory=amp)
    feats = logits = None
    t0 = time.time()
    for k, (x, _, idx) in enumerate(dl, 1):
        with torch.autocast(device_type=device.type, dtype=torch.float16, enabled=amp):
            f = model.forward_head(model.forward_features(x.to(device, non_blocking=True)), pre_logits=True)
            lo = model.get_classifier()(f)
        f, lo = f.float().cpu().numpy(), lo.float().cpu().numpy()
        if feats is None:
            feats = np.zeros((len(rows), f.shape[1]), dtype=np.float32)
            logits = np.zeros((len(rows), lo.shape[1]), dtype=np.float32)
        feats[idx.numpy()], logits[idx.numpy()] = f, lo
        if k % log_every == 0 or k == len(dl):
            print(f"[{tag}] trích {k}/{len(dl)} batch ({time.time() - t0:.0f}s)", flush=True)
    return feats, logits


def cached_extract(run_dir, name, rows, model, cfg, roots, device, **kw):
    """Đọc đệm <run_dir>/cache/<name>.npz nếu khớp đúng danh sách image_id; nếu không thì trích và lưu."""
    cache = Path(run_dir) / "cache" / f"{name}.npz"
    ids = np.array([r["image_id"] for r in rows])
    if cache.exists():
        z = np.load(cache, allow_pickle=False)
        if z["ids"].shape == ids.shape and (z["ids"] == ids).all():
            print(f"[{name}] dùng đệm {cache}", flush=True)
            return z["feats"].astype(np.float32), z["logits"]
    feats, logits = extract(model, cfg, rows, roots, device, tag=name, **kw)
    cache.parent.mkdir(parents=True, exist_ok=True)
    np.savez(cache, ids=ids, feats=feats.astype(np.float16), logits=logits)
    (cache.with_suffix(".json")).write_text(json.dumps({"n": len(rows), "dim": int(feats.shape[1])}), encoding="utf-8")
    return feats, logits
