"""Hiệu chỉnh độ tin cậy (temperature scaling) + đánh giá từ chối ảnh ngoài phạm vi. Không dùng test, không dùng
de_danh của OOS. Không xóa ảnh.

Chia cố định (seed, ghi ra data_meta/calib_split.csv):
  - val -> val_A / val_B theo nhóm (dup_group, nếu trống thì từng ảnh), stratify theo lớp, mỗi lớp ~1/2.
  - oos_val -> OOS_A / OOS_B: trong mỗi tên chuẩn hóa chia đôi ngẫu nhiên.
Dùng:
  - val_A: khớp nhiệt độ T (cực tiểu NLL).
  - val_B + OOS_B: ECE/NLL trước–sau, AUROC, FPR@TPR, accuracy–coverage, chọn ngưỡng đề xuất.
  - val_A + OOS_A: CHỈ kiểm tra chéo ngưỡng đã chọn trên B (không dùng để chọn).
Điểm từ chối = xác suất cực đại sau hiệu chỉnh (MSP). OOS có trọng số để mỗi tên chuẩn hóa đóng góp ngang nhau.
TPR = tỉ lệ ảnh trong phạm vi được chấp nhận (dù đoán đúng hay sai); FPR = tỉ lệ (có trọng số) ảnh OOS được chấp nhận.

Kaggle: python src/calibrate.py --run_dir /kaggle/working/runs/baseline-mnv3 --data_roots <ROOTS>
Thử:    python -I src/calibrate.py --run_dir runs/baseline-mnv3 --data_roots data_meta/data_roots.json --max_samples 300
"""
import argparse
import csv
import json
import random
import sys
import warnings
from collections import defaultdict
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))  # chạy được với python -I
from data_common import OOS, ROOT, load_split_rows, subsample
from infer_common import cached_extract, load_model, pick_device, resolve_roots

SPLIT_CSV = ROOT / "data_meta/calib_split.csv"
THRESH = ROOT / "data_meta/thresholds.json"
AUDIT_CSV = ROOT / "data_meta/val_audit.csv"
DOC = ROOT / "docs/calibration_report.md"
warnings.filterwarnings("ignore", module="sklearn")


def softmax(z):
    z = z - z.max(1, keepdims=True)
    e = np.exp(z)
    return e / e.sum(1, keepdims=True)


def nll(logits, y, T=1.0):
    p = softmax(logits / T)
    return float(-np.log(np.clip(p[np.arange(len(y)), y], 1e-12, None)).mean())


def fit_temperature(logits, y):
    from scipy.optimize import minimize_scalar
    r = minimize_scalar(lambda lt: nll(logits, y, float(np.exp(lt))), bounds=(np.log(0.05), np.log(20)),
                        method="bounded")
    return float(np.exp(r.x))


def ece(conf, correct, bins=15):
    edges = np.linspace(0, 1, bins + 1)
    out, rows = 0.0, []
    for lo, hi in zip(edges[:-1], edges[1:]):
        m = (conf > lo) & (conf <= hi)
        if m.any():
            gap = abs(correct[m].mean() - conf[m].mean())
            out += m.mean() * gap
            rows.append((lo, hi, int(m.sum()), float(conf[m].mean()), float(correct[m].mean())))
        else:
            rows.append((lo, hi, 0, None, None))
    return float(out), rows


def split_val(rows, seed):
    """val -> {image_id: 'A'|'B'} theo nhóm, stratify theo lớp."""
    units = defaultdict(lambda: defaultdict(list))
    for r in rows:
        units[r["class_id"]][r["dup_group"] or r["image_id"]].append(r["image_id"])
    rng = random.Random(seed)
    out = {}
    for cid in sorted(units, key=int):
        keys = sorted(units[cid])
        rng.shuffle(keys)
        n = sum(len(units[cid][k]) for k in keys)
        a = 0
        for k in keys:
            part = "A" if a < n / 2 else "B"
            a += len(units[cid][k]) if part == "A" else 0
            for i in units[cid][k]:
                out[i] = part
    return out


def split_oos(rows, seed):
    by = defaultdict(list)
    for r in rows:
        by[r["ten_chuan"]].append(r["image_id"])
    rng = random.Random(seed)
    out = {}
    for name in sorted(by):
        ids = sorted(by[name])
        rng.shuffle(ids)
        for k, i in enumerate(ids):
            out[i] = "A" if k < len(ids) / 2 else "B"
    return out


def oos_weights(names):
    """Trọng số mỗi ảnh OOS = 1 / số ảnh cùng tên (mỗi tên tổng trọng số 1)."""
    cnt = defaultdict(int)
    for n in names:
        cnt[n] += 1
    return np.array([1.0 / cnt[n] for n in names])


def rej_metrics(s_in, correct_in, s_out, w_out, t):
    acc = s_in >= t
    return {"nguong": float(t), "tpr": float(acc.mean()),
            "fpr_oos": float((w_out * (s_out >= t)).sum() / w_out.sum()) if len(s_out) else None,
            "acc_anh_chap_nhan": float(correct_in[acc].mean()) if acc.any() else None,
            "n_chap_nhan": int(acc.sum())}


def auroc(s_in, s_out, w_out):
    from sklearn.metrics import roc_auc_score
    if len(s_out) == 0 or len(s_in) == 0:
        return None
    y = np.r_[np.ones(len(s_in)), np.zeros(len(s_out))]
    w = np.r_[np.ones(len(s_in)), w_out * len(s_in) / w_out.sum()]
    return float(roc_auc_score(y, np.r_[s_in, s_out], sample_weight=w))


def at_tpr(s_in, tpr):
    """Ngưỡng để đúng tỉ lệ tpr ảnh trong phạm vi được chấp nhận."""
    return float(np.quantile(s_in, 1 - tpr))


def fmt(v, p=4):
    return "–" if v is None else (f"{v:.{p}f}" if isinstance(v, float) else str(v))


def main(argv=None):
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser()
    ap.add_argument("--run_dir", required=True)
    ap.add_argument("--checkpoint", default="best.pt")
    ap.add_argument("--data_roots")
    ap.add_argument("--device", default="auto")
    ap.add_argument("--batch_size", type=int, default=128)
    ap.add_argument("--num_workers", type=int, default=2)
    ap.add_argument("--max_samples", type=int, help="chạy thử: số ảnh val (OOS cũng lấy ngần ấy)")
    ap.add_argument("--seed", type=int, default=42)
    ap.add_argument("--bins", type=int, default=15)
    ap.add_argument("--fpr_target", type=float, default=0.01, help="ngưỡng 'ưu tiên không nhận nhầm': FPR OOS ≤ giá trị này")
    ap.add_argument("--tpr_target", type=float, default=0.95, help="ngưỡng 'ưu tiên không bỏ sót': TPR = giá trị này")
    ap.add_argument("--near_dup_cos", type=float, default=0.95,
                    help="tách thêm val_B theo cos_max tới train (val_audit.csv): gần trùng nếu >= giá trị này")
    args = ap.parse_args(argv)

    run_dir = Path(args.run_dir)
    out = run_dir / "calib"
    out.mkdir(parents=True, exist_ok=True)
    full = args.max_samples is None
    sfx = "" if full else f"_n{args.max_samples}"
    device = pick_device(args.device)
    model, cfg, ck = load_model(run_dir, args.checkpoint, device)
    classes = ck["classes"]
    lab = {c[0]: i for i, c in enumerate(classes)}
    roots = resolve_roots(cfg, args.data_roots)

    va_all = load_split_rows()["val"]
    with OOS.open(encoding="utf-8-sig") as f:
        oos_all = [r for r in csv.DictReader(f) if r["split_oos"] == "oos_val"]  # KHÔNG dùng de_danh
    vsplit, osplit = split_val(va_all, args.seed), split_oos(oos_all, args.seed)
    if full:
        with SPLIT_CSV.open("w", encoding="utf-8-sig", newline="") as f:
            w = csv.writer(f)
            w.writerow(["image_id", "tap", "phan"])
            w.writerows([[i, "val", "val_" + p] for i, p in vsplit.items()])
            w.writerows([[i, "oos_val", "OOS_" + p] for i, p in osplit.items()])
    va = subsample(va_all, args.max_samples, args.seed)
    oos = subsample(oos_all, args.max_samples, args.seed)
    kw = dict(batch_size=args.batch_size, num_workers=args.num_workers)
    _, lv = cached_extract(run_dir, "val" + ("" if full else f"_c{args.max_samples}"), va, model, cfg, roots, device, **kw)
    _, lo = cached_extract(run_dir, "oos_val" + sfx, oos, model, cfg, roots, device, **kw)
    yv = np.array([lab[r["class_id"]] for r in va])
    pv = np.array([vsplit[r["image_id"]] for r in va])
    po = np.array([osplit[r["image_id"]] for r in oos])
    gan = np.array([r["muc_gan"] == "gan" for r in oos])
    oname = [r["ten_chuan"] for r in oos]
    audit, audit_cos = {}, {}
    if AUDIT_CSV.exists():
        with AUDIT_CSV.open(encoding="utf-8-sig") as f:
            for r in csv.DictReader(f):
                audit[r["image_id"]], audit_cos[r["image_id"]] = r["phan"], float(r["cos_max"])
    vphan = np.array([audit.get(r["image_id"], "") for r in va])
    vcos = np.array([audit_cos.get(r["image_id"], np.nan) for r in va])

    A, B = pv == "A", pv == "B"
    T = fit_temperature(lv[A], yv[A])
    res = {"T": T}
    calib_rows = []
    for name, m in (("val_A", A), ("val_B", B)):
        for tag, t in (("trước", 1.0), ("sau", T)):
            p = softmax(lv[m] / t)
            conf, corr = p.max(1), (p.argmax(1) == yv[m]).astype(float)
            e, bins = ece(conf, corr, args.bins)
            calib_rows.append((name, tag, int(m.sum()), e, nll(lv[m], yv[m], t), float(conf.mean()), float(corr.mean())))
            res[f"{name}_{tag}"] = {"ece": e, "nll": nll(lv[m], yv[m], t)}
            if name == "val_B":
                res[f"bins_{tag}"] = bins

    # điểm MSP sau hiệu chỉnh
    sv = softmax(lv / T).max(1)
    cv = (lv.argmax(1) == yv)
    so = softmax(lo / T).max(1)

    def block(in_mask, out_mask):
        s_in, c_in = sv[in_mask], cv[in_mask].astype(float)
        names_o = [oname[k] for k in np.flatnonzero(out_mask)]
        s_out = so[out_mask]
        w_out = oos_weights(names_o) if len(names_o) else np.array([])
        d = {"n_in": int(in_mask.sum()), "n_out": int(out_mask.sum()), "n_ten_oos": len(set(names_o)),
             "auroc": auroc(s_in, s_out, w_out)}
        for tpr in (0.90, 0.95):
            d[f"tpr{int(tpr * 100)}"] = rej_metrics(s_in, c_in, s_out, w_out, at_tpr(s_in, tpr)) if len(s_in) else None
        return d, (s_in, c_in, s_out, w_out)

    oB = po == "B"
    groups = {"val_B vs OOS_B (tất cả)": (B, oB), "val_B vs OOS_B gần": (B, oB & gan), "val_B vs OOS_B xa": (B, oB & ~gan)}
    if audit:
        groups["val_B_kho vs OOS_B"] = (B & (vphan == "val_kho"), oB)
        groups["val_B_de vs OOS_B"] = (B & (vphan == "val_de"), oB)
        # gần trùng với train (cos >= --near_dup_cos; kiểm tra bằng mắt 20/20 cặp là cùng cảnh) / không
        groups[f"val_B cos<{args.near_dup_cos} vs OOS_B"] = (B & (vcos < args.near_dup_cos), oB)
        groups[f"val_B cos≥{args.near_dup_cos} vs OOS_B"] = (B & (vcos >= args.near_dup_cos), oB)
    rej = {k: block(*v)[0] for k, v in groups.items()}
    _, (s_in, c_in, s_out, w_out) = block(B, oB)

    # đường cong accuracy–coverage (val_B) và chọn ngưỡng
    order = np.argsort(-s_in)
    cov = np.arange(1, len(order) + 1) / len(order)
    accc = np.cumsum(c_in[order]) / np.arange(1, len(order) + 1)
    cand = np.unique(np.r_[s_in, s_out])
    best_j, t_bal = -1, None
    for t in cand:
        tpr = (s_in >= t).mean()
        fpr = (w_out * (s_out >= t)).sum() / w_out.sum() if len(s_out) else 0.0
        if tpr - fpr > best_j:
            best_j, t_bal = tpr - fpr, float(t)
    t_fpr = None
    for t in np.sort(cand):  # ngưỡng nhỏ nhất có FPR ≤ mục tiêu -> giữ TPR cao nhất
        if len(s_out) and (w_out * (s_out >= t)).sum() / w_out.sum() <= args.fpr_target:
            t_fpr = float(t)
            break
    t_tpr = at_tpr(s_in, args.tpr_target)
    props = {"can_bang": (t_bal, "cực đại TPR − FPR_OOS (Youden J) trên val_B + OOS_B"),
             "uu_tien_khong_nhan_nham": (t_fpr, f"ngưỡng nhỏ nhất có FPR_OOS (trọng số theo tên) ≤ {args.fpr_target:.0%} trên OOS_B"),
             "uu_tien_khong_bo_sot": (t_tpr, f"TPR = {args.tpr_target:.0%} ảnh val_B được chấp nhận")}
    A_in, oA = A, po == "A"
    th = {"_trang_thai": "ĐỀ XUẤT, CHƯA CHỐT", "_mac_dinh_tam_thoi": "can_bang",
          "_ghi_chu": "quyết định 2026-10-27: dùng 'can_bang' làm mặc định tạm; chốt sau khi có ảnh dev tự chụp. Mọi số "
                      "dưới đây đo TRÊN val + OOS_val công khai",
          "_diem": "xác suất cực đại sau temperature scaling (MSP)",
          "_nguon": f"run {run_dir.name}, chọn trên val_B + OOS_B (seed {args.seed}); kiểm tra chéo trên val_A + OOS_A",
          "temperature": T, "nguong": {}}
    for k, (t, why) in props.items():
        if t is None:
            th["nguong"][k] = {"gia_tri": None, "cach_chon": why, "ghi_chu": "không đạt được"}
            continue
        mB = rej_metrics(s_in, c_in, s_out, w_out, t)
        ia = sv[A_in]
        na = [oname[i] for i in np.flatnonzero(oA)]
        mA = rej_metrics(ia, cv[A_in].astype(float), so[oA], oos_weights(na), t) if len(na) else None
        g = {}
        for gname, gm in (("gan", oB & gan), ("xa", oB & ~gan)):
            nn = [oname[i] for i in np.flatnonzero(gm)]
            g[gname] = float((oos_weights(nn) * (so[gm] >= t)).sum() / len(set(nn))) if nn else None
        th["nguong"][k] = {"gia_tri": t, "cach_chon": why, "tren_val_B_OOS_B": mB, "fpr_oos_gan": g["gan"],
                           "fpr_oos_xa": g["xa"], "kiem_tra_cheo_val_A_OOS_A": mA}

    # hình
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    fig, ax = plt.subplots(1, 3, figsize=(15, 4.3))
    for tag, st in (("trước", "o--"), ("sau", "o-")):
        bb = [b for b in res[f"bins_{tag}"] if b[2]]
        ax[0].plot([b[3] for b in bb], [b[4] for b in bb], st, label=f"{tag} (ECE {res['val_B_' + tag]['ece']:.4f})")
    ax[0].plot([0, 1], [0, 1], color="gray", lw=0.8)
    ax[0].set_title(f"Reliability diagram (val_B, {args.bins} bin, T={T:.3f})")
    ax[0].set_xlabel("độ tin cậy trung bình")
    ax[0].set_ylabel("độ chính xác")
    ax[0].legend()
    ax[1].plot(cov, accc)
    ax[1].set_title("Accuracy–coverage (val_B, sau hiệu chỉnh)")
    ax[1].set_xlabel("coverage (tỉ lệ ảnh được chấp nhận)")
    ax[1].set_ylabel("độ chính xác trên ảnh được chấp nhận")
    ax[1].set_ylim(max(0.0, float(accc.min()) - 0.01), 1.001)
    ts = np.linspace(0, 1, 201)
    tprs = [(s_in >= t).mean() for t in ts]
    for gname, gm in (("OOS tất cả", oB), ("OOS gần", oB & gan), ("OOS xa", oB & ~gan)):
        nn = [oname[i] for i in np.flatnonzero(gm)]
        if nn:
            ww = oos_weights(nn)
            ax[2].plot([(ww * (so[gm] >= t)).sum() / ww.sum() for t in ts], tprs, label=gname)
    ax[2].plot([0, 1], [0, 1], color="gray", lw=0.8)
    ax[2].set_title("ROC từ chối (val_B vs OOS_B, trọng số theo tên)")
    ax[2].set_xlabel("FPR (OOS được chấp nhận)")
    ax[2].set_ylabel("TPR (ảnh trong phạm vi được chấp nhận)")
    ax[2].legend()
    fig.tight_layout()
    fig.savefig(out / f"calibration{sfx}.png", dpi=130)
    plt.close(fig)
    with (out / f"accuracy_coverage{sfx}.csv").open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(["coverage", "accuracy", "nguong_msp"])
        for k in range(0, len(order), max(1, len(order) // 200)):
            w.writerow([f"{cov[k]:.4f}", f"{accc[k]:.4f}", f"{s_in[order[k]]:.5f}"])

    L = ["# Hiệu chỉnh độ tin cậy và từ chối ảnh ngoài phạm vi", "",
         f"Run `{run_dir.name}`, checkpoint epoch {ck['epoch'] + 1}. Seed {args.seed}. "
         + ("" if full else f"**CHẠY THỬ --max_samples {args.max_samples}: không dùng để kết luận.** "),
         "Không dùng test; không dùng de_danh của OOS. Ngưỡng dưới đây là ĐỀ XUẤT, chưa chốt; mặc định tạm thời = "
         "`can_bang` (chốt sau khi có ảnh dev tự chụp). **Mọi số từ chối đo trên val + OOS_val công khai.**", "",
         "## 1. Chia dữ liệu", "",
         f"- val ({len(va)} ảnh) → val_A {int(A.sum())} (khớp T) / val_B {int(B.sum())} (đánh giá + chọn ngưỡng); chia theo "
         "nhóm dup_group, stratify theo lớp.",
         f"- oos_val ({len(oos)} ảnh, {len(set(oname))} tên) → OOS_A {int(oA.sum())} / OOS_B {int(oB.sum())}; chia đôi trong "
         "từng tên chuẩn hóa. OOS_A chỉ dùng kiểm tra chéo ngưỡng.",
         f"- Danh sách chia: `data_meta/calib_split.csv`" + ("" if full else " (chỉ ghi khi chạy đủ)") + ".",
         "- OOS có trọng số: mỗi tên chuẩn hóa đóng góp ngang nhau (trọng số ảnh = 1 / số ảnh của tên đó).", "",
         "## 2. Temperature scaling", "",
         f"T = **{T:.4f}** (cực tiểu NLL trên val_A; T > 1 nghĩa là mô hình quá tự tin trước hiệu chỉnh).", "",
         f"| Tập | | n | ECE ({args.bins} bin) | NLL | độ tin cậy TB | độ chính xác |", "|---|---|---|---|---|---|---|"]
    L += [f"| {a} | {b} | {c} | {d:.4f} | {e:.4f} | {f_:.4f} | {g:.4f} |" for a, b, c, d, e, f_, g in calib_rows]
    L += ["", "val_A là tập dùng để khớp T nên số 'sau' trên val_A lạc quan; xem val_B.", "",
          f"Hình (reliability, accuracy–coverage, ROC): `calib/calibration{sfx}.png`.", "",
          "## 3. Từ chối bằng MSP sau hiệu chỉnh", "",
          "TPR = tỉ lệ ảnh trong phạm vi được chấp nhận; FPR = tỉ lệ OOS (trọng số theo tên) được chấp nhận; "
          "acc = độ chính xác trên ảnh trong phạm vi được chấp nhận.", "",
          "| So sánh | n trong | n OOS (tên) | AUROC | @TPR 90%: ngưỡng / FPR / acc | @TPR 95%: ngưỡng / FPR / acc |",
          "|---|---|---|---|---|---|"]
    for k, d in rej.items():
        cells = []
        for key in ("tpr90", "tpr95"):
            m = d[key]
            cells.append("–" if m is None else f"{fmt(m['nguong'])} / {fmt(m['fpr_oos'])} / {fmt(m['acc_anh_chap_nhan'])}")
        L.append(f"| {k} | {d['n_in']} | {d['n_out']} ({d['n_ten_oos']}) | {fmt(d['auroc'])} | {cells[0]} | {cells[1]} |")
    if not audit:
        L.append("\n(Chưa có data_meta/val_audit.csv → chưa tách val_kho / val_de. Chạy val_leak_audit.py trước.)")
    L += ["", "## 4. Accuracy–coverage (val_B)", "", "| coverage | độ chính xác | ngưỡng MSP |", "|---|---|---|"]
    for c in (1.0, 0.98, 0.95, 0.9, 0.8, 0.7):
        k = max(0, int(np.ceil(c * len(order))) - 1)
        L.append(f"| {c:.0%} | {accc[k]:.4f} | {s_in[order[k]]:.4f} |")
    L += ["", f"Đầy đủ: `calib/accuracy_coverage{sfx}.csv`.", "",
          "## 5. Ngưỡng đề xuất (data_meta/thresholds.json — CHƯA CHỐT)", "",
          "| Tên | Cách chọn | Ngưỡng MSP | TPR val_B | FPR OOS_B | FPR gần | FPR xa | acc chấp nhận | Kiểm tra chéo A: TPR / FPR / acc |",
          "|---|---|---|---|---|---|---|---|---|"]
    for k, d in th["nguong"].items():
        if d["gia_tri"] is None:
            L.append(f"| {k} | {d['cach_chon']} | không đạt | | | | | | |")
            continue
        b, a = d["tren_val_B_OOS_B"], d["kiem_tra_cheo_val_A_OOS_A"]
        L.append(f"| {k} | {d['cach_chon']} | {d['gia_tri']:.4f} | {fmt(b['tpr'])} | {fmt(b['fpr_oos'])} | "
                 f"{fmt(d['fpr_oos_gan'])} | {fmt(d['fpr_oos_xa'])} | {fmt(b['acc_anh_chap_nhan'])} | "
                 + ("–" if a is None else f"{fmt(a['tpr'])} / {fmt(a['fpr_oos'])} / {fmt(a['acc_anh_chap_nhan'])}") + " |")
    vals = {k: d["gia_tri"] for k, d in th["nguong"].items()}
    if None not in vals.values():
        ok = vals["uu_tien_khong_bo_sot"] <= vals["can_bang"] <= vals["uu_tien_khong_nhan_nham"]
        L += ["", "Thứ tự ngưỡng (không bỏ sót ≤ cân bằng ≤ không nhận nhầm): "
              + ("đúng." if ok else "**KHÔNG đúng** — xem lại mục tiêu --fpr_target / --tpr_target.")]
    L += ["", "## 6. Giới hạn", "",
          "- val và oos_val đều từ dữ liệu công khai cùng nguồn với train → số liệu từ chối/hiệu chỉnh trên ảnh tự chụp "
          "có thể khác nhiều; ngưỡng cần xác nhận lại trên ảnh ngoài phạm vi tự chụp (tập test, chưa dùng).",
          "- OOS_B gồm cùng các tên với OOS_A (chia trong từng tên) → chưa đo khả năng từ chối loại OOS chưa từng gặp.",
          "- Ngưỡng chọn và đánh giá trên cùng val_B + OOS_B → số tại ngưỡng hơi lạc quan; cột kiểm tra chéo trên "
          "val_A + OOS_A cho thấy mức chênh."]
    text = "\n".join(L) + "\n"
    (out / f"calibration_report{sfx}.md").write_text(text, encoding="utf-8")
    (out / f"thresholds{sfx}.json").write_text(json.dumps(th, ensure_ascii=False, indent=1), encoding="utf-8")
    (out / f"rejection{sfx}.json").write_text(json.dumps({"calib": {k: v for k, v in res.items() if not k.startswith('bins')},
                                                          "rejection": rej}, ensure_ascii=False, indent=1), encoding="utf-8")
    if full:
        DOC.parent.mkdir(parents=True, exist_ok=True)  # gói Kaggle không có docs/
        DOC.write_text(text, encoding="utf-8")
        THRESH.write_text(json.dumps(th, ensure_ascii=False, indent=1), encoding="utf-8")
    print(text)
    print(f"ghi {out}" + (f", {DOC}, {THRESH}, {SPLIT_CSV}" if full else ""))


if __name__ == "__main__":
    main()
