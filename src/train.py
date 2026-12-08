"""Huấn luyện mô hình cơ sở (Việc 7): timm mobilenetv3_large_100 pretrained ImageNet, chỉ dữ liệu công khai.

- Dữ liệu: data_meta/images_metadata.csv, trang_thai = ok, split = train/val. Không dùng test.
- Mỗi epoch lấy lại ngẫu nhiên tối đa train_cap_per_class ảnh/lớp (seed*1000+epoch); không class_weight.
- AdamW + cosine (theo epoch), early stopping theo val top-1, seed cố định.
- AMP + pin_memory khi có CUDA. Lưu last.pt mỗi epoch (dùng --resume) và best.pt.
- runs/<run_name>/: config.json, env.json, metrics.csv, log.txt, last.pt, best.pt, done.json (khi kết thúc).
- --model / --label_smoothing ghi đè config (so sánh mô hình, Việc 7); --resume từ chối nếu khác lần đã lưu.

Chạy thử:  python -I src/train.py --max_samples 200 --img_size 128 --epochs 1 --num_workers 2 --run_name smoke
Kaggle:    python src/train.py --data_roots data_meta/data_roots_kaggle.json --runs_dir /kaggle/working/runs --run_name baseline
"""
import argparse
import csv
import json
import platform
import random
import subprocess
import sys
import time
from pathlib import Path

import numpy as np
import torch

sys.path.insert(0, str(Path(__file__).resolve().parent))  # chạy được với python -I
from data_common import (KHAC, ROOT, ImageRows, build_transforms, epoch_indices, load_classes, load_extra_rows,
                         load_khac_rows, load_roots,
                         load_split_rows, resolve_path, subsample)

CONFIG = ROOT / "data_meta/train_config.json"


def parse_args(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--config", default=str(CONFIG))
    ap.add_argument("--device", default="auto", help="auto | cpu | cuda")
    ap.add_argument("--max_samples", type=int, default=None, help="chạy thử: số ảnh train (val = 1/4)")
    ap.add_argument("--epochs", type=int)
    ap.add_argument("--img_size", type=int)
    ap.add_argument("--batch_size", type=int)
    ap.add_argument("--num_workers", type=int)
    ap.add_argument("--model", help="tên mô hình timm (ghi đè config), vd. tf_efficientnet_lite0.in1k")
    ap.add_argument("--label_smoothing", type=float, help="ghi đè config (0 hoặc 0.1)")
    ap.add_argument("--aug", choices=["co_ban", "manh"], help="ghi đè config: co_ban (mặc định) | manh (Phần B1)")
    ap.add_argument("--patience", type=int, help="ghi đè early_stopping_patience")
    ap.add_argument("--khac_csv", help="Phần B2: thêm lớp 31 'khac' từ danh sách OOS (vd. data_meta/khac_train.csv)")
    ap.add_argument("--extra_csv", help="v2: thêm ảnh train bổ sung (data_meta/v2_train_extra.csv, bo_nguon V2)")
    ap.add_argument("--run_name", required=True)
    ap.add_argument("--runs_dir", default=str(ROOT / "runs"))
    ap.add_argument("--data_roots", help="ghi đè data_roots trong config")
    ap.add_argument("--resume", action="store_true", help="tiếp tục từ runs/<run_name>/last.pt")
    ap.add_argument("--no_pretrained", action="store_true", help="không tải trọng số (kiểm thử)")
    return ap.parse_args(argv)


def env_info(device):
    try:
        commit = subprocess.run(["git", "rev-parse", "--short", "HEAD"], capture_output=True, text=True,
                                cwd=ROOT, timeout=10).stdout.strip() or None
    except Exception:
        commit = None
    import timm
    import torchvision
    info = {"python": platform.python_version(), "platform": platform.platform(), "torch": torch.__version__,
            "torchvision": torchvision.__version__, "timm": timm.__version__, "numpy": np.__version__,
            "git_commit": commit, "device": str(device), "cuda_available": torch.cuda.is_available(),
            "torch_threads": torch.get_num_threads()}
    if device.type == "cuda":
        info["cuda_device"] = torch.cuda.get_device_name(0)
        info["cuda_version"] = torch.version.cuda
    return info


def set_seed(seed):
    random.seed(seed)
    np.random.seed(seed)
    torch.manual_seed(seed)
    torch.cuda.manual_seed_all(seed)


@torch.no_grad()
def evaluate(model, loader, device, amp, lossf):
    model.eval()
    n = loss_sum = c1 = c3 = 0
    for x, y, _ in loader:
        x, y = x.to(device, non_blocking=True), y.to(device, non_blocking=True)
        with torch.autocast(device_type=device.type, dtype=torch.float16, enabled=amp):
            out = model(x)
        loss_sum += lossf(out.float(), y).item() * len(y)
        top3 = out.topk(min(3, out.shape[1]), dim=1).indices
        c1 += (top3[:, 0] == y).sum().item()
        c3 += (top3 == y[:, None]).any(1).sum().item()
        n += len(y)
    return {"val_loss": loss_sum / n, "val_top1": c1 / n, "val_top3": c3 / n}


def main(argv=None):
    sys.stdout.reconfigure(encoding="utf-8")
    args = parse_args(argv)
    cfg = json.loads(Path(args.config).read_text(encoding="utf-8"))
    for k in ("epochs", "img_size", "batch_size", "data_roots", "model", "label_smoothing"):
        if getattr(args, k) is not None:
            cfg[k] = getattr(args, k)
    cfg.setdefault("aug", "co_ban")
    cfg.setdefault("khac_csv", None)
    cfg.setdefault("extra_csv", None)
    if args.extra_csv is not None:
        cfg["extra_csv"] = args.extra_csv
    if args.aug is not None:
        cfg["aug"] = args.aug
    if args.patience is not None:
        cfg["early_stopping_patience"] = args.patience
    if args.khac_csv is not None:
        cfg["khac_csv"] = args.khac_csv
    if args.no_pretrained:
        cfg["pretrained"] = False
    device = torch.device("cuda" if args.device == "auto" and torch.cuda.is_available()
                          else ("cpu" if args.device == "auto" else args.device))
    amp = device.type == "cuda"
    nw = args.num_workers if args.num_workers is not None else cfg["num_workers_cuda" if amp else "num_workers_cpu"]
    cfg.update(device=str(device), amp=amp, num_workers=nw, max_samples=args.max_samples, run_name=args.run_name)

    run_dir = Path(args.runs_dir) / args.run_name
    run_dir.mkdir(parents=True, exist_ok=True)
    logf = (run_dir / "log.txt").open("a", encoding="utf-8")

    def log(msg):
        line = f"{time.strftime('%Y-%m-%d %H:%M:%S')} {msg}"
        print(line, flush=True)
        logf.write(line + "\n")
        logf.flush()

    set_seed(cfg["seed"])
    import timm
    classes = load_classes()
    if cfg["khac_csv"]:
        classes = classes + [KHAC]
    cid_to_label = {c[0]: i for i, c in enumerate(classes)}
    roots_path = Path(cfg["data_roots"])
    roots = load_roots(roots_path if roots_path.is_absolute() else ROOT / roots_path)
    sp = load_split_rows()
    tr_all = (sp["train"] + (load_khac_rows(cfg["khac_csv"]) if cfg["khac_csv"] else [])
              + (load_extra_rows(cfg["extra_csv"]) if cfg["extra_csv"] else []))
    tr_rows = subsample(tr_all, args.max_samples, cfg["seed"])
    va_rows = subsample(sp["val"], None if args.max_samples is None else max(1, args.max_samples // 4), cfg["seed"])
    tr_paths = [resolve_path(r, roots) for r in tr_rows]
    va_paths = [resolve_path(r, roots) for r in va_rows]
    tr_y = [cid_to_label[r["class_id"]] for r in tr_rows]
    va_y = [cid_to_label[r["class_id"]] for r in va_rows]

    model = timm.create_model(cfg["model"], pretrained=cfg["pretrained"], num_classes=len(classes))
    dcfg = timm.data.resolve_model_data_config(model)
    cfg["data_config"] = {k: list(v) if isinstance(v, tuple) else v for k, v in dcfg.items()}
    model.to(device)
    tf_tr = build_transforms(cfg["img_size"], dcfg["mean"], dcfg["std"], train=True, aug=cfg["aug"])
    tf_va = build_transforms(cfg["img_size"], dcfg["mean"], dcfg["std"], train=False)
    ds_tr = ImageRows(tr_paths, tr_y, tf_tr)
    dl_kw = dict(batch_size=cfg["batch_size"], num_workers=nw, pin_memory=amp, persistent_workers=False)
    dl_va = torch.utils.data.DataLoader(ImageRows(va_paths, va_y, tf_va), shuffle=False, **dl_kw)

    opt = torch.optim.AdamW(model.parameters(), lr=cfg["lr"], weight_decay=cfg["weight_decay"])
    sched = torch.optim.lr_scheduler.CosineAnnealingLR(opt, T_max=cfg["epochs"], eta_min=cfg["cosine_eta_min"])
    scaler = torch.amp.GradScaler("cuda", enabled=amp)
    lossf = torch.nn.CrossEntropyLoss(label_smoothing=cfg["label_smoothing"])  # không class_weight (dùng cap)

    start, best, bad, history = 0, -1.0, 0, []
    last_pt = run_dir / "last.pt"
    if args.resume:
        if not last_pt.exists():
            raise FileNotFoundError(f"--resume nhưng không có {last_pt}")
        ck = torch.load(last_pt, map_location=device, weights_only=False)
        model.load_state_dict(ck["model"])
        opt.load_state_dict(ck["optimizer"])
        sched.load_state_dict(ck["scheduler"])
        scaler.load_state_dict(ck["scaler"])
        start, best, bad, history = ck["epoch"] + 1, ck["best_top1"], ck["bad_epochs"], ck["history"]
        for k in ("model", "label_smoothing", "seed", "img_size", "aug", "khac_csv", "extra_csv"):
            if ck["config"].get(k, {"aug": "co_ban"}.get(k)) != cfg[k]:
                raise SystemExit(f"--resume: {k} = {cfg[k]} khác lần chạy đã lưu ({ck['config'][k]})")
        if ck["config"]["epochs"] != cfg["epochs"]:
            log(f"CẢNH BÁO: epochs {cfg['epochs']} khác lần chạy đã lưu ({ck['config']['epochs']}); "
                "lịch cosine giữ theo trạng thái đã lưu")
        log(f"resume: tiếp tục ở epoch {start + 1}/{cfg['epochs']} (best top-1 {best:.4f})")
    else:
        (run_dir / "config.json").write_text(json.dumps(cfg, ensure_ascii=False, indent=1), encoding="utf-8")
        (run_dir / "env.json").write_text(json.dumps(env_info(device), ensure_ascii=False, indent=1),
                                          encoding="utf-8")
    log(f"model={cfg['model']} params={sum(p.numel() for p in model.parameters())} ls={cfg['label_smoothing']} "
        f"device={device} amp={amp} workers={nw} train={len(tr_rows)} val={len(va_rows)} "
        f"cap={cfg['train_cap_per_class']} img={cfg['img_size']} bs={cfg['batch_size']} aug={cfg['aug']} "
        f"patience={cfg['early_stopping_patience']} lop={len(classes)} khac={sum(r['class_id'] == KHAC[0] for r in tr_rows)} "
        f"bo_sung_v2={sum(r['bo_nguon'] == 'V2' for r in tr_rows)}")

    for epoch in range(start, cfg["epochs"]):
        t0 = time.time()
        idx = epoch_indices(tr_y, cfg["train_cap_per_class"], cfg["seed"], epoch)
        dl_tr = torch.utils.data.DataLoader(torch.utils.data.Subset(ds_tr, idx), shuffle=False, **dl_kw)
        model.train()
        n = loss_sum = correct = 0
        for step, (x, y, _) in enumerate(dl_tr, 1):
            x, y = x.to(device, non_blocking=True), y.to(device, non_blocking=True)
            opt.zero_grad(set_to_none=True)
            with torch.autocast(device_type=device.type, dtype=torch.float16, enabled=amp):
                out = model(x)
                loss = lossf(out, y)
            scaler.scale(loss).backward()
            scaler.step(opt)
            scaler.update()
            loss_sum += loss.item() * len(y)
            correct += (out.argmax(1) == y).sum().item()
            n += len(y)
            if step % cfg["log_every"] == 0 or step == len(dl_tr):
                log(f"epoch {epoch + 1} bước {step}/{len(dl_tr)} loss {loss_sum / n:.4f} "
                    f"acc {correct / n:.4f} ({time.time() - t0:.0f}s)")
        t_train = time.time() - t0
        m = evaluate(model, dl_va, device, amp, lossf)
        lr = opt.param_groups[0]["lr"]
        sched.step()
        rec = {"epoch": epoch + 1, "n_train": n, "train_loss": loss_sum / n, "train_top1": correct / n, **m,
               "lr": lr, "time_train_s": round(t_train, 1), "time_epoch_s": round(time.time() - t0, 1)}
        history.append(rec)
        improved = m["val_top1"] > best
        if improved:
            best, bad = m["val_top1"], 0
            torch.save({"model": model.state_dict(), "epoch": epoch, "val_top1": best, "config": cfg,
                        "classes": classes}, run_dir / "best.pt")
        else:
            bad += 1
        torch.save({"model": model.state_dict(), "optimizer": opt.state_dict(), "scheduler": sched.state_dict(),
                    "scaler": scaler.state_dict(), "epoch": epoch, "best_top1": best, "bad_epochs": bad,
                    "history": history, "config": cfg}, last_pt)
        with (run_dir / "metrics.csv").open("w", encoding="utf-8-sig", newline="") as f:
            w = csv.DictWriter(f, fieldnames=list(history[0]))
            w.writeheader()
            w.writerows(history)
        log(f"epoch {epoch + 1}/{cfg['epochs']} xong: " + ", ".join(
            f"{k} {v:.4f}" if isinstance(v, float) else f"{k} {v}" for k, v in rec.items() if k != "epoch")
            + (" [best]" if improved else f" (không cải thiện {bad}/{cfg['early_stopping_patience']})"))
        if bad >= cfg["early_stopping_patience"]:
            log(f"early stopping ở epoch {epoch + 1}")
            break
    log(f"kết thúc. best val top-1 {best:.4f}")
    (run_dir / "done.json").write_text(json.dumps({"best_val_top1": best, "epochs_run": len(history),
                                                   "model": cfg["model"], "label_smoothing": cfg["label_smoothing"]},
                                                  ensure_ascii=False), encoding="utf-8")
    logf.close()
    return run_dir


if __name__ == "__main__":
    main()
