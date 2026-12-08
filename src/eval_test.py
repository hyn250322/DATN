"""ĐÁNH GIÁ CUỐI trên tập TEST tự chụp (split_own = test). Script DUY NHẤT được đọc ảnh test.

Quy tắc 5 CLAUDE.md: chỉ chạy MỘT lần cho mỗi bản mô hình chốt, không tune gì sau đó.
- Bắt buộc --confirm-final; thiếu cờ thì thoát trước khi đọc bất cứ ảnh nào.
- Mỗi checkpoint (theo sha256) chỉ chạy được một lần: ghi data_meta/test_runs.csv (trạng thái bat_dau trước khi đọc
  ảnh, xong khi kết thúc). Đã có dòng cùng sha256 -> từ chối. Muốn chạy lại phải tự xóa dòng đó (hành động có chủ ý).
- Ngưỡng từ chối phải chọn tường minh: --threshold_name (trong thresholds.json). Nhiệt độ T lấy từ cùng file.
Đầu ra: <run_dir>/test/ (metrics.json, per_class.csv, predictions.csv, test_report.md).

Chạy: python -I src/eval_test.py --run_dir runs/<run> --threshold_name can_bang --confirm-final

--tap test_ext (Phần C, người dùng yêu cầu 2026-12-08): ảnh ngoài công khai split_ext = test_ext (external_split.csv).
  Một lần cho mỗi (checkpoint sha256, tập): log ghi TRƯỚC khi đọc ảnh. T, t_cao, t_thap lấy nguyên từ thresholds.json.
  Logits lưu ngay sau suy luận -> <run_dir>/test_ext/logits.npz, rồi mới phân tích (src/phan_tich_test.py) và ghi
  docs/test_result.md. --tu_logits: CHỈ tính lại báo cáo từ logits.npz đã lưu, không đọc ảnh nào.
  python -I src/eval_test.py --run_dir runs/b1-aug-manh --tap test_ext --confirm-final

--tap test_v2 (v2, người dùng yêu cầu 2026-12-08): ảnh Flickr CC đã khóa trong docs/test_v2_lock.md (src/test_v2_lock.py).
  Trước khi mở ảnh: kiểm SHA-256 danh sách + từng tệp khớp khóa, và docs/freeze_v2.md phải tồn tại (chỉ chạy sau khi
  freeze v2). Một lần cho mỗi (checkpoint sha256, tập), log data_meta/test_runs.csv. Ngưỡng của mỗi model lấy từ freeze
  tương ứng: --thresholds data_meta/thresholds.json (v1) hoặc data_meta/thresholds_v2.json (v2).
  python -I src/eval_test.py --run_dir runs/<run> --tap test_v2 --thresholds <tệp ngưỡng> --report <md> --confirm-final
"""
import argparse
import csv
import datetime
import hashlib
import json
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np
import torch

sys.path.insert(0, str(Path(__file__).resolve().parent))  # chạy được với python -I
import own_data  # noqa: E402
from calibrate import auroc, ece, oos_weights  # noqa: E402
from data_common import ROOT, ImageRows, build_transforms  # noqa: E402
from infer_common import load_model, pick_device  # noqa: E402
from metrics_common import cls_metrics, confusable_md, confusable_summary, confusion, scores, softmax  # noqa: E402

TEST_RUNS = ROOT / "data_meta/test_runs.csv"
RUN_FIELDS = ["thoi_gian", "run", "checkpoint", "checkpoint_sha256", "nguong", "n_trong", "n_oos", "trang_thai", "tap"]


def file_sha256(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def read_runs(path):
    if not Path(path).exists():
        return []
    with Path(path).open(encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


def write_runs(path, rows):
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    with Path(path).open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=RUN_FIELDS, restval="")
        w.writeheader()
        w.writerows(rows)


@torch.no_grad()
def own_logits(model, cfg, rows, device, batch_size=32):
    dc = cfg["data_config"]
    ds = ImageRows([own_data.own_abs(r["duong_dan"]) for r in rows], [0] * len(rows),
                   build_transforms(cfg["img_size"], dc["mean"], dc["std"], train=False))
    dl = torch.utils.data.DataLoader(ds, batch_size=batch_size, shuffle=False, num_workers=0)
    out = np.zeros((len(rows), 0), dtype=np.float32)
    parts = []
    for k, (x, _, _) in enumerate(dl, 1):
        parts.append(model(x.to(device)).float().cpu().numpy())
        print(f"suy luận {k}/{len(dl)} batch", flush=True)
    return np.concatenate(parts) if parts else out


def main(argv=None):
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser()
    ap.add_argument("--run_dir", required=True)
    ap.add_argument("--checkpoint", default="best.pt")
    ap.add_argument("--thresholds", default=str(ROOT / "data_meta/thresholds.json"))
    ap.add_argument("--threshold_name", help="khóa trong thresholds.json['nguong'] đã CHỐT (bắt buộc với --tap own_test)")
    ap.add_argument("--tap", default="own_test", choices=["own_test", "test_ext", "test_v2"])
    ap.add_argument("--tu_logits", action="store_true", help="test_ext: chỉ tính lại báo cáo từ logits.npz đã lưu")
    ap.add_argument("--report", default=str(ROOT / "docs/test_result.md"))
    ap.add_argument("--meta", default=None, help="mặc định data_meta/own_metadata.csv")
    ap.add_argument("--test_runs", default=str(TEST_RUNS))
    ap.add_argument("--freeze", default="docs/freeze.md", help="tệp freeze của model (v2: docs/freeze_v2.md), ghi vào báo cáo")
    ap.add_argument("--ghi_chu", default=None, help="dòng ghi chú in đậm đầu báo cáo (vd. test_ext đã nhiễm, chỉ tham khảo)")
    ap.add_argument("--device", default="cpu")
    ap.add_argument("--confirm-final", dest="confirm_final", action="store_true",
                    help="xác nhận đây là lần chạy test DUY NHẤT cho bản mô hình đã chốt")
    args = ap.parse_args(argv)
    if args.tap in ("test_ext", "test_v2"):
        return run_test_ext(args)
    if not args.threshold_name:
        ap.error("--tap own_test cần --threshold_name")
    if not args.confirm_final:
        raise SystemExit("từ chối: cần --confirm-final (tập test chỉ chạy một lần cho mô hình chốt). Không đọc ảnh nào.")

    run_dir = Path(args.run_dir)
    ck_path = run_dir / args.checkpoint
    sha = file_sha256(ck_path)
    log = read_runs(args.test_runs)
    prev = [r for r in log if r["checkpoint_sha256"] == sha and (r.get("tap") or "own_test") == "own_test"]
    if prev:
        raise SystemExit(f"từ chối: checkpoint này đã chạy test ({prev[0]['thoi_gian']}, {prev[0]['trang_thai']}). "
                         f"Quy tắc 5: chỉ chạy một lần. Xem {args.test_runs}.")
    th = json.loads(Path(args.thresholds).read_text(encoding="utf-8"))
    if args.threshold_name not in th["nguong"] or th["nguong"][args.threshold_name]["gia_tri"] is None:
        raise SystemExit(f"không có ngưỡng '{args.threshold_name}' trong {args.thresholds}")
    t_rej, T = float(th["nguong"][args.threshold_name]["gia_tri"]), float(th["temperature"])

    own_data.unlock_test(confirm_final=True)
    try:
        rows = own_data.load_own(("test",), args.meta)
        if not rows:
            raise SystemExit("không có ảnh test tự chụp (split_own = test, trang_thai = ok)")
        rin = [r for r in rows if r["class_id"] != "oos"]
        rout = [r for r in rows if r["class_id"] == "oos"]
        entry = {"thoi_gian": datetime.datetime.now().isoformat(timespec="seconds"), "run": run_dir.name,
                 "checkpoint": args.checkpoint, "checkpoint_sha256": sha, "nguong": f"{args.threshold_name}={t_rej}",
                 "n_trong": len(rin), "n_oos": len(rout), "trang_thai": "bat_dau", "tap": "own_test"}
        write_runs(args.test_runs, log + [entry])  # ghi TRƯỚC khi đọc ảnh

        device = pick_device(args.device)
        model, cfg, ck = load_model(run_dir, args.checkpoint, device)
        classes = ck["classes"]
        K = len(classes)
        lab = {c[0]: i for i, c in enumerate(classes)}
        li = own_logits(model, cfg, rin, device)
        lo = own_logits(model, cfg, rout, device)
    finally:
        own_data.lock_test()

    y = np.array([lab[r["class_id"]] for r in rin])
    m = cls_metrics(li, y, K)
    pred = li.argmax(1)
    cm = confusion(y, pred, K)
    p = softmax(li / T)
    conf, corr = p.max(1), (pred == y).astype(float)
    m["ece_sau_hieu_chinh"] = ece(conf, corr)[0]
    m["ece_truoc"] = ece(softmax(li).max(1), corr)[0]
    s_in = scores(li, T)["msp"]
    s_out = scores(lo, T)["msp"] if len(lo) else np.array([])
    w_out = oos_weights([r["mo_ta_oos"] or r["phien_chup"] for r in rout]) if len(rout) else np.array([])
    acc = s_in >= t_rej
    m["tu_choi"] = {"nguong": args.threshold_name, "gia_tri": t_rej, "T": T, "tpr": float(acc.mean()),
                    "fpr_oos": float((w_out * (s_out >= t_rej)).sum() / w_out.sum()) if len(s_out) else None,
                    "acc_anh_chap_nhan": float(corr[acc].mean()) if acc.any() else None,
                    "auroc_msp": auroc(s_in, s_out, w_out) if len(s_out) else None,
                    "n_trong": len(rin), "n_oos": len(rout)}
    by_dang = defaultdict(lambda: [0, 0])
    for r, ok in zip(rin, pred == y):
        if r["dang_anh"]:
            by_dang[(classes[lab[r["class_id"]]][1], r["dang_anh"])][0] += 1
            by_dang[(classes[lab[r["class_id"]]][1], r["dang_anh"])][1] += int(ok)
    m["theo_dang_anh"] = {f"{a}|{b}": {"n": n, "dung": c, "top1": c / n} for (a, b), (n, c) in sorted(by_dang.items())}
    m["cap_de_nham"] = confusable_summary(cm, classes)

    out = run_dir / "test"
    out.mkdir(parents=True, exist_ok=True)
    (out / "metrics.json").write_text(json.dumps(m, ensure_ascii=False, indent=1), encoding="utf-8")
    with (out / "per_class.csv").open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(["class_id", "ten_viet", "n", "dung", "do_chinh_xac"])
        for i, (cid, nm, _) in enumerate(classes):
            n = int(cm[i].sum())
            w.writerow([cid, nm, n, int(cm[i, i]), f"{cm[i, i] / n:.4f}" if n else ""])
    with (out / "predictions.csv").open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(["image_id", "class_id", "phien_chup", "dang_anh", "du_doan", "msp", "chap_nhan"])
        for r, k, s in zip(rin, pred, s_in):
            w.writerow([r["image_id"], r["class_id"], r["phien_chup"], r["dang_anh"], classes[k][0], f"{s:.5f}", int(s >= t_rej)])
        for r, k, s in zip(rout, lo.argmax(1) if len(lo) else [], s_out):
            w.writerow([r["image_id"], "oos", r["phien_chup"], r["mo_ta_oos"], classes[k][0], f"{s:.5f}", int(s >= t_rej)])
    R = [f"# Kết quả TEST tự chụp — {run_dir.name}", "", f"Chạy {entry['thoi_gian']}, checkpoint sha256 {sha[:12]}…, "
         f"ngưỡng {args.threshold_name} = {t_rej:.4f}, T = {T:.4f}. Lần chạy duy nhất (quy tắc 5).", "",
         f"- n trong phạm vi {m['n']}, top-1 {m['top1']:.4f}, top-3 {m['top3']:.4f}, macro-F1 {m['macro_f1']:.4f}",
         f"- ECE trước / sau hiệu chỉnh: {m['ece_truoc']:.4f} / {m['ece_sau_hieu_chinh']:.4f}",
         f"- Từ chối: TPR {m['tu_choi']['tpr']:.4f}, FPR OOS {m['tu_choi']['fpr_oos']}, AUROC {m['tu_choi']['auroc_msp']}, "
         f"acc ảnh chấp nhận {m['tu_choi']['acc_anh_chap_nhan']}", "", "## Theo dạng ảnh", ""]
    R += [f"- {k}: {v['dung']}/{v['n']} = {v['top1']:.4f}" for k, v in m["theo_dang_anh"].items()] or ["(không có)"]
    R += [""] + confusable_md(cm, classes, "Cặp dễ nhầm (test tự chụp)")
    (out / "test_report.md").write_text("\n".join(R) + "\n", encoding="utf-8")
    entry["trang_thai"] = "xong"
    write_runs(args.test_runs, log + [entry])
    print("\n".join(R))
    return m


EXT_SPLIT = ROOT / "data_meta/external_split.csv"
EXT_META = ROOT / "data_meta/external_metadata.csv"
ROW_KEYS = ("image_id", "class_id", "tu_khoa", "nguon", "muc_gan", "dang_anh")


def test_ext_rows():
    with EXT_SPLIT.open(encoding="utf-8-sig") as f:
        sp = {r["image_id"]: r["split_ext"] for r in csv.DictReader(f)}
    with EXT_META.open(encoding="utf-8-sig") as f:
        rows = [{**r, "bo_nguon": "EXT"} for r in csv.DictReader(f) if sp.get(r["image_id"]) == "test_ext"]
    assert rows and all(sp[r["image_id"]] == "test_ext" and r["trang_thai"] != "loai" for r in rows)
    return sorted(rows, key=lambda r: r["image_id"])


TV2_ROOTS = {"TV2": {"prefix": "data/raw/test_v2", "root": "data/raw/test_v2"}}


def test_v2_rows():
    """Chỉ trả dòng khi danh sách + từng tệp khớp docs/test_v2_lock.md và đã có docs/freeze_v2.md."""
    import test_v2_lock
    if not (ROOT / "docs/freeze_v2.md").exists():
        raise SystemExit("từ chối: chưa có docs/freeze_v2.md (test_v2 chỉ chạy sau khi freeze v2). Không đọc ảnh nào.")
    rows = test_v2_lock.kiem()
    return [{**r, "tu_khoa": r["khoa"], "bo_nguon": "TV2"} for r in sorted(rows, key=lambda r: r["image_id"])]


@torch.no_grad()
def ext_logits(model, cfg, rows, device, batch_size=32):
    from data_common import resolve_path
    from eval_dev_ext import EXT_ROOTS
    dc = cfg["data_config"]
    ds = ImageRows([resolve_path(r, {**EXT_ROOTS, **TV2_ROOTS}) for r in rows], [0] * len(rows),
                   build_transforms(cfg["img_size"], dc["mean"], dc["std"], train=False))
    dl = torch.utils.data.DataLoader(ds, batch_size=batch_size, shuffle=False, num_workers=0)
    parts = []
    for k, (x, _, _) in enumerate(dl, 1):
        parts.append(model(x.to(device)).float().cpu().numpy())
        print(f"suy luận {k}/{len(dl)} batch", flush=True)
    return np.concatenate(parts)


def run_test_ext(args):
    import phan_tich_test as pt
    from eval_dev_ext import dev_rows
    run_dir = Path(args.run_dir)
    tap = args.tap
    out = run_dir / tap
    ck_path = run_dir / args.checkpoint
    sha = file_sha256(ck_path)
    th = json.loads(Path(args.thresholds).read_text(encoding="utf-8"))
    T, t_cao, t_thap = float(th["temperature"]), float(th["che_do_3_muc"]["t_cao"]), float(th["che_do_3_muc"]["t_thap"])
    log = read_runs(args.test_runs)
    prev = [r for r in log if r["checkpoint_sha256"] == sha and r.get("tap") == tap]
    if args.tu_logits:
        if not prev or not (out / "logits.npz").exists():
            raise SystemExit(f"chưa có lần chạy {tap} / logits.npz cho checkpoint này")
        entry = prev[0]
        z = np.load(out / "logits.npz", allow_pickle=False)
        assert str(z["checkpoint_sha256"]) == sha
        with (out / "rows.csv").open(encoding="utf-8-sig") as f:
            rows = list(csv.DictReader(f))
        assert [r["image_id"] for r in rows] == [str(i) for i in z["ids"]]
        lo = z["logits"]
    else:
        if not args.confirm_final:
            raise SystemExit(f"từ chối: cần --confirm-final ({tap} chỉ chạy một lần cho mô hình chốt). Không đọc ảnh nào.")
        if prev:
            raise SystemExit(f"từ chối: checkpoint này đã chạy {tap} ({prev[0]['thoi_gian']}, {prev[0]['trang_thai']}). "
                             f"Dùng --tu_logits để tính lại từ logits đã lưu.")
        src_rows = test_ext_rows() if tap == "test_ext" else test_v2_rows()
        rows = [{k: r.get(k, "") for k in ROW_KEYS} | {"bo_nguon": r["bo_nguon"], "duong_dan": r["duong_dan"]}
                for r in src_rows]
        entry = {"thoi_gian": datetime.datetime.now().isoformat(timespec="seconds"), "run": run_dir.name,
                 "checkpoint": args.checkpoint, "checkpoint_sha256": sha,
                 "nguong": f"T={T};t_cao={t_cao};t_thap={t_thap}", "n_trong": sum(r["class_id"] != "oos" for r in rows),
                 "n_oos": sum(r["class_id"] == "oos" for r in rows), "trang_thai": "bat_dau", "tap": tap}
        write_runs(args.test_runs, log + [entry])  # ghi TRƯỚC khi đọc ảnh
        device = pick_device(args.device)
        model, cfg, _ = load_model(run_dir, args.checkpoint, device)
        lo = ext_logits(model, cfg, rows, device)
        out.mkdir(parents=True, exist_ok=True)
        np.savez_compressed(out / "logits.npz", ids=np.array([r["image_id"] for r in rows]), logits=lo,
                            checkpoint_sha256=np.array(sha))
        with (out / "rows.csv").open("w", encoding="utf-8-sig", newline="") as f:
            w = csv.DictWriter(f, fieldnames=list(ROW_KEYS), extrasaction="ignore")
            w.writeheader()
            w.writerows(rows)
        entry["trang_thai"] = "da_luu_logits"
        write_runs(args.test_runs, log + [entry])
        print(f"đã lưu {out / 'logits.npz'} ({lo.shape})", flush=True)
    ck = torch.load(ck_path, map_location="cpu", weights_only=False)
    classes = ck["classes"]
    res = pt.phan_tich(rows, lo, classes, T, t_cao, t_thap, out, tap)
    # cùng mã, cùng ngưỡng trên dev_ext (đệm logits) và val_sạch (đệm logits) để so sánh
    dr = dev_rows()
    zd = np.load(run_dir / "cache/dev_ext.npz", allow_pickle=False)
    assert list(zd["ids"]) == [r["image_id"] for r in dr]
    dres = pt.phan_tich(dr, zd["logits"], classes, T, t_cao, t_thap, out / "so_sanh_dev_ext", "dev_ext")
    vres = pt.so_sanh_val_sach(run_dir, classes, T, t_cao, t_thap)
    (out / "so_sanh.json").write_text(json.dumps({"dev_ext": dres, "val_sach": vres}, ensure_ascii=False, indent=1),
                                      encoding="utf-8")
    cm_md = (out / "confusable.md").read_text(encoding="utf-8").splitlines()
    meta = {"run": run_dir.name, "thoi_gian": entry["thoi_gian"], "sha": sha, "logits_sha": file_sha256(out / "logits.npz"),
            "tap": tap, "tep_nguong": Path(args.thresholds).resolve().relative_to(ROOT).as_posix(),
            "freeze": args.freeze, "ghi_chu": args.ghi_chu}
    Path(args.report).write_text("\n".join(pt.bao_cao_md(res, dres, vres, meta, cm_md)) + "\n", encoding="utf-8")
    if not args.tu_logits:
        entry["trang_thai"] = "xong"
        write_runs(args.test_runs, log + [entry])
    print(json.dumps({"top1": res["phan_loai"]["top1"], "top1_ci95": res["phan_loai"]["top1_ci95"],
                      "auroc_msp": res["tu_choi"]["msp"]["auroc"], "ba_muc": res["ba_muc"]}, ensure_ascii=False))
    print("ghi", args.report)
    return res


if __name__ == "__main__":
    main()
