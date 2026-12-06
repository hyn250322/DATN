"""Gộp kết quả so sánh mô hình -> docs/model_comparison.md (phần bảng sinh tự động; nhận xét/đề xuất viết tay ở
docs/model_comparison_notes.md và được chèn nguyên văn nếu có).

Nguồn: runs/<run>/compare/summary.json (compare_eval.py), runs/<run>/metrics.csv (train.py), runs/bench_cpu/bench_cpu.json
(bench_cpu.py, ghép theo tên mô hình timm). Run chưa có summary.json -> ghi "chưa chạy", không điền số.

Chạy: python -I src/model_comparison.py
"""
import argparse
import csv
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))  # chạy được với python -I
from data_common import ROOT  # noqa: E402

# (tên run, mô tả) — cùng cấu hình: 10 epoch, seed 42, cap 800/lớp/epoch, 224 px, AdamW lr 5e-4
RUNS = [("baseline-mnv3", "mobilenetv3_large_100, LS 0 (baseline, đã có)"),
        ("cmp-mnv3l-ls01", "mobilenetv3_large_100, LS 0.1"),
        ("cmp-effl0", "tf_efficientnet_lite0, LS 0"),
        ("cmp-mnv3s", "mobilenetv3_small_100, LS 0")]
DOC = ROOT / "docs/model_comparison.md"
NOTES = ROOT / "docs/model_comparison_notes.md"


def f4(v):
    return "–" if v is None else f"{v:.4f}"


def main(argv=None):
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser()
    ap.add_argument("--runs_dir", default=str(ROOT / "runs"))
    ap.add_argument("--bench", default=str(ROOT / "runs/bench_cpu/bench_cpu.json"))
    ap.add_argument("--out", default=str(DOC))
    args = ap.parse_args(argv)
    rd = Path(args.runs_dir)
    bench, benv = {}, None
    if Path(args.bench).exists():
        b = json.loads(Path(args.bench).read_text(encoding="utf-8"))
        bench, benv = {r["model"]: r for r in b["ket_qua"]}, b["env"]
    S = {}
    for run, _ in RUNS:
        p = rd / run / "compare/summary.json"
        if p.exists():
            S[run] = json.loads(p.read_text(encoding="utf-8"))
    ep = {}
    for run, _ in RUNS:
        p = rd / run / "metrics.csv"
        if p.exists():
            with p.open(encoding="utf-8-sig") as f:
                ep[run] = list(csv.DictReader(f))

    L = ["# So sánh mô hình (Việc 7)", "",
         "Sinh bởi `src/model_comparison.py`. Không dùng test tự chụp; không dùng de_danh của OOS. Số chính: **val_sạch** "
         "(bỏ ảnh val có cos ≥ 0.95 tới train theo `data_meta/val_audit.csv`, cố định cho mọi mô hình). Mọi số từ chối "
         "đo **trên val + OOS_val công khai**, chưa phải ảnh tự chụp.", "",
         "Cấu hình chung: 10 epoch (early stopping patience 3 theo top-1 val đầy đủ, như baseline), seed 42, cap 800 "
         "ảnh/lớp/epoch, 224 px, AdamW lr 5e-4 wd 0.05, cosine, không class_weight. Chọn epoch tốt nhất theo val đầy đủ "
         "(giữ giống baseline đã chạy) — val_sạch chỉ dùng để báo cáo.", "",
         "## 1. Bảng chính", "",
         "| Run | Mô hình | epoch tốt nhất / đã chạy | top-1 sạch | top-3 sạch | macro-F1 sạch | top-1 đầy đủ | top-1 sạch không S4/S12 | macro-F1 sạch không S4/S12 |",
         "|---|---|---|---|---|---|---|---|---|"]
    for run, desc in RUNS:
        s = S.get(run)
        if not s:
            L.append(f"| {run} | {desc} | chưa chạy | | | | | | |")
            continue
        pc = s["phan_loai"]
        L.append(f"| {run} | {desc} | {s['epoch']} / {len(ep.get(run, []))} | {f4(pc['val_sach']['top1'])} | "
                 f"{f4(pc['val_sach']['top3'])} | {f4(pc['val_sach']['macro_f1'])} | {f4(pc['val_day_du']['top1'])} | "
                 f"{f4(pc['val_sach_khong_S4_S12']['top1'])} | {f4(pc['val_sach_khong_S4_S12']['macro_f1'])} |")
    n = next(iter(S.values()))["n"] if S else None
    if n:
        L += ["", f"n: val {n['val']}, val_sạch {n['val_sach']}, val_sạch không S4/S12 "
              f"{next(iter(S.values()))['phan_loai']['val_sach_khong_S4_S12']['n']}; từ chối: val_B_sạch {n['val_B_sach']} "
              f"vs OOS_B {n['oos_B']} ảnh ({n['oos_B_ten']} tên)."]

    L += ["", "## 2. Kích thước và độ trễ CPU (máy này, 1 luồng)", ""]
    if benv:
        L += [f"`src/bench_cpu.py`, {benv['thoi_gian']}: {benv['processor']}, {benv['platform']}, torch {benv['torch']}, "
              f"timm {benv['timm']}, {benv['threads']} luồng; đầu vào 1×3×224×224, khởi động 10 lần, đo 100 lần. PyTorch eager — "
              "chưa phải LiteRT/ONNX trên điện thoại.", ""]
    L += ["| Mô hình | tham số (M) | FP32 (MB) | trễ TB ± lệch chuẩn (ms) | trung vị (ms) | p90 (ms) |", "|---|---|---|---|---|---|"]
    for name, r in bench.items():
        L.append(f"| {name} | {r['params'] / 1e6:.2f} | {r['fp32_mb']:.1f} | {r['mean_ms']:.1f} ± {r['std_ms']:.1f} | "
                 f"{r['median_ms']:.1f} | {r['p90_ms']:.1f} |")
    if not bench:
        L.append("| chưa đo | | | | | |")

    L += ["", "## 3. Hiệu chỉnh và từ chối", "",
          "T khớp trên val_A_sạch; ECE 15 bin trên val_B_sạch. Từ chối: val_B_sạch vs OOS_B, OOS trọng số theo tên; "
          "msp/margin dùng softmax(logits/T), energy = logsumexp(logits).", "",
          "| Run | T | ECE trước → sau | NLL trước → sau | AUROC msp | AUROC energy | AUROC margin | điểm tốt nhất | FPR@TPR95 (điểm tốt nhất): tất cả / gần / xa |",
          "|---|---|---|---|---|---|---|---|---|"]
    for run, _ in RUNS:
        s = S.get(run)
        if not s:
            L.append(f"| {run} | chưa chạy | | | | | | | |")
            continue
        h, r, b = s["hieu_chinh"], s["tu_choi"], s["diem_tot_nhat"]
        L.append(f"| {run} | {h['T']:.4f} | {f4(h['val_B_sach_truoc']['ece'])} → {f4(h['val_B_sach_sau']['ece'])} | "
                 f"{f4(h['val_B_sach_truoc']['nll'])} → {f4(h['val_B_sach_sau']['nll'])} | "
                 f"{f4(r['msp']['tat_ca']['auroc'])} | {f4(r['energy']['tat_ca']['auroc'])} | {f4(r['margin']['tat_ca']['auroc'])} | "
                 f"{b} | {f4(r[b]['tat_ca']['fpr_at_tpr95'])} / {f4(r[b]['gan']['fpr_at_tpr95'])} / {f4(r[b]['xa']['fpr_at_tpr95'])} |")

    L += ["", "## 4. Cặp dễ nhầm (val_sạch; quy tắc 11)", "",
          "Tỉ lệ nhầm trong nhóm = ảnh của nhóm bị đoán sang lớp khác TRONG nhóm / tổng ảnh nhóm. Chỉ số đo được."]
    groups = sorted({g for s in S.values() for g in s["cap_de_nham_val_sach"]})
    if groups:
        L += ["", "| Run | " + " | ".join(groups) + " |", "|---|" + "---|" * len(groups)]
        for run, _ in RUNS:
            s = S.get(run)
            if s:
                c = s["cap_de_nham_val_sach"]
                L.append(f"| {run} | " + " | ".join(f"{c[g]['nham_trong_nhom']}/{c[g]['n']}" if g in c else "–" for g in groups) + " |")
    L += ["", "## 5. Theo bộ nguồn (val_sạch, top-1)", "", "| Run | " + " | ".join(["S4", "S6", "S7", "S9", "S12"]) + " |",
          "|---|---|---|---|---|---|"]
    for run, _ in RUNS:
        s = S.get(run)
        if s:
            L.append(f"| {run} | " + " | ".join(f"{f4(s['theo_bo_val_sach'][b]['top1'])} (n={s['theo_bo_val_sach'][b]['n']})"
                                                  for b in ("S4", "S6", "S7", "S9", "S12")) + " |")
    L += ["", "## 6. Nhận xét và đề xuất", ""]
    L += [NOTES.read_text(encoding="utf-8").strip()] if NOTES.exists() else ["(chưa viết — chờ đủ kết quả)"]
    Path(args.out).write_text("\n".join(L) + "\n", encoding="utf-8")
    print("\n".join(L))
    print(f"ghi {args.out}")


if __name__ == "__main__":
    main()
