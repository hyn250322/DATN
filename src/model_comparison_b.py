"""Phần B: sinh docs/model_comparison.md từ kết quả đã đo (không tính lại gì, không đọc test_ext).

Nguồn số liệu mỗi run:
  runs/<run>/config.json, metrics.csv, gpu_time.json (run Kaggle)     cấu hình, epoch, thời gian GPU
  runs/<run>/compare/summary.json                                    val_sạch / val, AUROC val_B vs OOS_B (Kaggle hoặc máy)
  runs/<run>/dev_ext/summary.json                                    src/eval_dev_ext.py (máy)
  runs/bench_cpu_b/bench_cpu.json                                    src/bench_cpu.py --run_dir ...
Phần "Đề xuất" lấy nguyên văn từ tệp --de_xuat (viết tay sau khi đọc số).

Chạy: python -I src/model_comparison_b.py [--de_xuat docs/_de_xuat_phan_b.md]
"""
import argparse
import csv
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ALL_RUNS = [("baseline-mnv3", "mobilenetv3_large_100.ra_in1k"), ("cmp-effl0", "tf_efficientnet_lite0.in1k"),
        ("cmp-mnv3s", "mobilenetv3_small_100.lamb_in1k"),
        ("b1-aug-manh", "mobilenetv3_large_100.ra_in1k + aug mạnh, LS 0.1, 15 epoch"),
        ("b2-aug-manh-khac", "như B1 + lớp 31 khac (de_danh)")]
B12 = ("baseline-mnv3", "b1-aug-manh", "b2-aug-manh-khac")
NGUONG = ("can_bang", "uu_tien_khong_nhan_nham", "uu_tien_khong_bo_sot")


def f4(v):
    return "—" if v is None else f"{v:.4f}"


def pct(v):
    return "—" if v is None else f"{100 * v:.1f}%"


def load(run):
    d = ROOT / "runs" / run
    j = lambda p: json.loads((d / p).read_text(encoding="utf-8")) if (d / p).exists() else None  # noqa: E731
    m = list(csv.DictReader((d / "metrics.csv").open(encoding="utf-8-sig"))) if (d / "metrics.csv").exists() else []
    pc = lambda p: {r["class_id"]: r for r in csv.DictReader((d / p).open(encoding="utf-8-sig"))}         if (d / p).exists() else None  # noqa: E731
    return {"pc_dev": pc("dev_ext/per_class.csv"), "pc_val": pc("compare/per_class.csv"), "cfg": j("config.json"), "cmp": j("compare/summary.json"), "dev": j("dev_ext/summary.json"),
            "gpu": j("gpu_time.json"), "metrics": m}


def phan_b2(R, a):
    """Mục 9: B1 (aug mạnh) và B2 (aug mạnh + lớp khac), chế độ 3 mức, đề xuất phương án chốt."""
    L = ["", "## 9. Phần B2: aug mạnh (B1) và lớp \"khac\" (B2)", "",
         "**dev_ext đã được dùng để chọn giữa 3 phương án (baseline / B1 / B2) và để chọn ngưỡng** → số dev_ext của phương "
         "án được chọn lạc quan; con số không thiên lệch chỉ có sau khi chạy test_ext một lần (Phần C).", "",
         "- B1 `b1-aug-manh`: mobilenetv3_large_100.ra_in1k, RandomResizedCrop scale (0.25, 1), lật ngang, RandAugment "
         "(num_ops 2, magnitude 9), ColorJitter 0.4/0.4/0.4/0.05 (baseline 0.2/0.2/0.2/0.02), GaussianBlur (kernel 23, "
         "sigma 0.1–2) p 0.2, RandomErasing p 0.25, label smoothing 0.1, 15 epoch, early stopping patience 4. Còn lại như "
         "baseline (seed 42, cap 800/lớp/epoch, AdamW 5e-4 wd 0.05, cosine, 224 px, batch 64, AMP).",
         "- B2 `b2-aug-manh-khac`: như B1, thêm lớp 31 \"khac\" train bằng ảnh OOS **de_danh** (data_meta/khac_train.csv, "
         "src/khac_pool.py); cap 800/epoch như mọi lớp. Quy tắc từ chối: top-1 = khac HOẶC điểm dưới ngưỡng (áp cho "
         "mục 4, 5 và chế độ 3 mức của B2). Phân loại của B2 (mục 2) tính argmax trên 31 lớp: đoán \"khac\" cho ảnh "
         "trong phạm vi = sai.", ""]
    kp = ROOT / "runs/khac_pool/summary.json"
    if kp.exists():
        k = json.loads(kp.read_text(encoding="utf-8"))
        L += ["### 9a. Tập train lớp \"khac\"", "",
              f"- de_danh: {k['de_danh']} ảnh, {k['ten_de_danh']} tên. Tên bị loại vì có thể trùng 30 lớp "
              f"({len(k['ten_bi_loai'])}): " + "; ".join(f"`{t}` ({v})" for t, v in k["ten_bi_loai"].items()) + ".",
              f"- Lấy mẫu tối đa {k['per_name']} ảnh/tên (seed {k['seed']}) → {k['pool']} ảnh, {k['ten_pool']} tên.",
              f"- Lọc trùng (sha256, pHash Hamming ≤ {k['nguong']['phash_max']}, cosine ≥ {k['nguong']['cos_min']} đặc "
              f"trưng {k['nguong']['dac_trung']}) với train/val 30 lớp, oos_val, dev_ext, test_ext: loại {k['loai_trung']} "
              f"ảnh (theo tập: {json.dumps(k['loai_theo_tap'], ensure_ascii=False)}). Đặc trưng test_ext lấy từ đệm "
              "trích trước khi chia (không mở ảnh test_ext). Danh sách loại: runs/khac_pool/loai.csv.",
              f"- Giữ **{k['giu']} ảnh** ({k['giu_gan']} thuộc tên \"gần\"), theo nguồn: "
              f"{json.dumps(k['giu_theo_nguon'], ensure_ascii=False)}.", ""]
    L += ["### 9b. AUROC trên oos_val của B2 (lạc quan)", "",
          "**de_danh cùng nguồn (cùng 5 bộ Kaggle, cùng tên) với oos_val nên AUROC trên oos_val của B2 lạc quan; dev_ext "
          "(nguồn khác) mới là thước đo chính khi so B2 với baseline/B1.**", ""]
    d2 = R["b2-aug-manh-khac"]["dev"]
    if d2 and d2.get("tu_choi_val_B_quy_tac_khac"):
        v = d2["tu_choi_val_B_quy_tac_khac"]
        L += ["| điểm | AUROC val_B_sạch vs OOS_B, có quy tắc khac | không quy tắc | AUROC dev_ext có quy tắc | không quy tắc |",
              "|---|---|---|---|---|"]
        for s in ("msp", "energy", "margin"):
            L.append(f"| {s} | {f4(v[s]['auroc'])} | {f4(v[s]['auroc_khong_quy_tac'])} | {f4(d2['tu_choi'][s]['auroc'])} | "
                     f"{f4(d2['tu_choi_khong_quy_tac_khac'][s]['auroc'])} |")
        t = d2["ti_le_top1_khac"]
        L += ["", f"Tỉ lệ top-1 = khac: OOS_B {pct(v['ti_le_top1_khac_oos_B'])} (trọng số tên), val_B_sạch "
              f"{pct(v['ti_le_top1_khac_val_B_sach'])}; dev_ext ngoài phạm vi {pct(t['dev_ngoai_pham_vi_trong_so'])} "
              f"(trọng số nhóm), dev_ext trong phạm vi {pct(t['dev_trong_pham_vi'])}.", ""]
    else:
        L += ["Chưa có kết quả B2.", ""]
    L += ["### 9c. Chế độ 3 mức trên dev_ext (msp)", "",
          "msp ≥ t_cao → chấp nhận (hiện top-1); t_thap ≤ msp < t_cao → \"có thể là\" (hiện top-3); msp < t_thap → từ chối "
          "(B2: top-1 = khac → từ chối). Chọn trên CHÍNH dev_ext: ảnh ngoài phạm vi bị chấp nhận thẳng ≤ 15% và ngoài phạm "
          "vi lọt (chấp nhận + có thể là) ≤ 50% (ràng buộc thứ hai do người dùng chọn vì chỉ tối đa (a)+(b) thì t_thap "
          "luôn về mức thấp nhất), tối đa hóa (a)+(b) cho ảnh trong phạm vi. Ngoài phạm vi: trọng số mỗi nhóm = 1 "
          "(trong ngoặc: số ảnh).", "",
          "| Run | t_cao | t_thap | (a) chấp nhận đúng | chấp nhận sai | (b) có thể là, đúng trong top-3 | có thể là, không trong top-3 "
          "| (c) từ chối | (a)+(b) | OOS chấp nhận | OOS có thể là | OOS từ chối |", "|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for r in B12:
        d = R[r]["dev"]
        if not d or not d.get("ba_muc"):
            L.append(f"| {r} | chưa có |" + " |" * 10)
            continue
        b = d["ba_muc"]
        i, o = b["trong_pham_vi"], b["ngoai_pham_vi"]
        kt = o["khong_trong_so"]
        L.append(f"| {r} | {b['t_cao']:.4f} | {b['t_thap']:.4f} | {pct(i['a_chap_nhan_dung'])} | {pct(i['chap_nhan_sai'])} | "
                 f"{pct(i['b_co_the_la_dung_top3'])} | {pct(i['co_the_la_khong_co_trong_top3'])} | {pct(i['c_tu_choi'])} | "
                 f"**{pct(i['a_cong_b'])}** | {pct(o['chap_nhan'])} ({kt['chap_nhan']}) | {pct(o['co_the_la'])} "
                 f"({kt['co_the_la']}) | {pct(o['tu_choi'])} ({kt['tu_choi']}) |")
    L += ["", "### 9d. So sánh theo cặp, ảnh B2 đoán \"khac\", tốc độ", ""]
    sc = ROOT / "runs/b2-aug-manh-khac/dev_ext/so_cap.json"
    if sc.exists():
        s = json.loads(sc.read_text(encoding="utf-8"))
        L += ["top-1 trên cùng ảnh trong phạm vi của dev_ext, " + s["cach_tinh"] + ".", "",
              "| so sánh | n | chênh top-1 (điểm %) [CI 95%] | chỉ run trước đúng | chỉ run sau đúng |", "|---|---|---|---|---|"]
        for k, v in s.items():
            if k == "cach_tinh":
                continue
            ra, rb = k.split(" - ")
            L.append(f"| {ra} − {rb} | {v['n']} | {100 * v['hieu']:+.1f} [{100 * v['ci95'][0]:+.1f}; {100 * v['ci95'][1]:+.1f}] | "
                     f"{v['chi_' + ra + '_dung']} | {v['chi_' + rb + '_dung']} |")
        L.append("")
    bk = ROOT / "runs/b2-aug-manh-khac/dev_ext/bo_khac.json"
    if bk.exists():
        b = json.loads(bk.read_text(encoding="utf-8"))
        L += [f"B2 đoán top-1 = khac cho {b['top1_khac']}/{b['n']} ảnh trong phạm vi (lớp thật: "
              f"{', '.join(sorted(b['anh_top1_khac_lop_that'], key=int))}); nếu bỏ lớp khac (argmax trên 30 lớp) thì chỉ "
              f"{b['anh_top1_khac_lop30_tot_nhat_dung']} ảnh trong số đó đúng. B2 bỏ khac: top-1 {f4(b['top1_bo_khac'])}, "
              f"top-3 {f4(b['top3_bo_khac'])} (top-3 ở mục 2 của B2 tính trên 31 lớp, khac chiếm một chỗ).", ""]
    bc = ROOT / "runs/bench_cpu_b12/bench_cpu.json"
    if bc.exists():
        b = json.loads(bc.read_text(encoding="utf-8"))
        L += ["Tốc độ CPU (src/bench_cpu.py, cùng một lần đo, 200 lần, 1 luồng, PyTorch): " + "; ".join(
            f"{Path(x['run_dir']).name} trung vị {x['median_ms']:.1f} ms (TB {x['mean_ms']:.1f} ± {x['std_ms']:.1f}, "
            f"p90 {x['p90_ms']:.1f}), {x['params'] / 1e6:.4f} M tham số" for x in b["ket_qua"])
              + ". Cùng kiến trúc; chênh lệch trung vị nhỏ hơn độ lệch chuẩn của lần đo (máy không yên tĩnh).", ""]
    L += ["### 9e. Đề xuất phương án chốt", ""]
    p = Path(a.de_xuat_b2)
    L += [p.read_text(encoding="utf-8").strip() if p.exists() else "Chưa viết."]
    return L


def main(argv=None):
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--out", default=str(ROOT / "docs/model_comparison.md"))
    ap.add_argument("--bench", default=str(ROOT / "runs/bench_cpu_b/bench_cpu.json"))
    ap.add_argument("--de_xuat", default=str(ROOT / "docs/_de_xuat_phan_b.md"))
    ap.add_argument("--de_xuat_b2", default=str(ROOT / "docs/_de_xuat_phan_b2.md"))
    a = ap.parse_args(argv)
    R = {r: load(r) for r, _ in ALL_RUNS}
    RUNS = [(r, m) for r, m in ALL_RUNS if R[r]["dev"] or r in ("baseline-mnv3", "cmp-effl0", "cmp-mnv3s")]
    bench = json.loads(Path(a.bench).read_text(encoding="utf-8")) if Path(a.bench).exists() else None
    any_dev = next(v["dev"] for v in R.values() if v["dev"])

    L = ["# So sánh mô hình (Phần B / Việc 7)", "",
         "Sinh bởi `src/model_comparison_b.py`. **Không dùng test_ext, không dùng ảnh test tự chụp; de_danh của OOS không dùng để đánh giá (chỉ dùng làm ảnh train lớp \"khac\" của B2).**",
         "Hai nhóm số: (1) val_sạch + OOS_val công khai (cùng nguồn với train); (2) **dev_ext** — ảnh công khai bên ngoài đã",
         "duyệt (Wikimedia / iNaturalist), khác nguồn với train: "
         f"{any_dev['n']['dev_trong_pham_vi']} ảnh của 30 lớp + {any_dev['n']['dev_ngoai_pham_vi']} ảnh ngoài phạm vi "
         f"({any_dev['n']['nhom_ngoai_pham_vi']} nhóm). dev_ext nhỏ → sai số lớn (1 ảnh ≈ 0,5 điểm % top-1; "
         f"1 ảnh ngoài phạm vi ≈ 2 điểm % FPR).", "",
         "Cấu hình huấn luyện chung (train.py mặc định, như baseline): 10 epoch, early stopping patience 3 theo top-1 val, "
         "seed 42, cap 800 ảnh/lớp/epoch, 224 px, batch 64, AdamW lr 5e-4 wd 0.05, cosine (eta_min 1e-6), không label "
         "smoothing, không class_weight, AMP. baseline-mnv3 chạy trước đó (Kaggle T4); cmp-effl0, cmp-mnv3s chạy bằng "
         "`kaggle kernels push` (kaggle/compare_b.ipynb, GPU T4, Private).", "",
         "## 1. Huấn luyện", "", "| Run | Mô hình timm | epoch tốt nhất / đã chạy | thời gian GPU |", "|---|---|---|---|"]
    for r, m in RUNS:
        v = R[r]
        ep = f"{v['cmp']['epoch']} / {len(v['metrics'])}" if v["cmp"] else "chưa có"
        g = v["gpu"]
        if g:
            gpus = [x for x in g.get("gpu", "").splitlines() if x.strip()]
            hw = f"{gpus[0]} ×{len(gpus)} được cấp, train.py dùng 1" if len(gpus) > 1 else (gpus[0] if gpus else "")
        gt = f"{g['giay_tu_dau_kernel'] / 60:.0f} phút (thời gian cả kernel, {hw})" if g else (
            "trước đó (không đo lại)" if r == "baseline-mnv3" else "chưa có")
        L.append(f"| {r} | {m} | {ep} | {gt} |")

    L += ["", "## 2. Phân loại", "",
          "Khoảng tin cậy 95% của top-1 dev_ext: bootstrap percentile (2000 lần lấy lại ảnh có hoàn lại, seed 42).", "",
          "| Run | val_sạch top-1 | top-3 | macro-F1 | dev_ext top-1 [CI 95%] | top-3 | macro-F1 |",
          "|---|---|---|---|---|---|---|"]
    for r, _ in RUNS:
        c, d = R[r]["cmp"], R[r]["dev"]
        vs = c["phan_loai"]["val_sach"] if c else {}
        dp = d["phan_loai"] if d else {}
        L.append(f"| {r} | {f4(vs.get('top1'))} | {f4(vs.get('top3'))} | {f4(vs.get('macro_f1'))} | "
                 f"{f4(dp.get('top1'))}" + (" [{:.3f}; {:.3f}]".format(*dp["top1_ci95_bootstrap"])
                                             if dp.get("top1_ci95_bootstrap") else "")
                 + f" | {f4(dp.get('top3'))} | {f4(dp.get('macro_f1'))} |")
    L += ["", "dev_ext theo nguồn ảnh (top-1, n):", ""]
    for r, _ in RUNS:
        d = R[r]["dev"]
        if d:
            L.append(f"- {r}: " + ", ".join(f"{k} {f4(v['top1'])} (n={v['n']})" for k, v in d["theo_nguon"].items()))

    have = [r for r, _ in RUNS if R[r]["pc_dev"] and R[r]["pc_val"]]
    L += ["", "### 2a. Độ chính xác từng lớp trên dev_ext", "",
          "Mỗi lớp chỉ 4–9 ảnh dev_ext (~6) → một ảnh đổi 11–25 điểm %; CI 95% bootstrap theo lớp rất rộng, chỉ để "
          "thấy mức bất định. \"tụt\" = top-1 val_sạch − top-1 dev_ext (điểm %). Bảng xếp theo mức tụt trung bình "
          "của các mô hình (giảm dần).", ""]
    if have:
        first = R[have[0]]["pc_dev"]
        hdr = "| lớp | n dev | " + " | ".join(f"{r}: dev_ext [CI 95%] / val_sạch / tụt" for r in have) + " | tụt TB |"
        rows = []
        for cid, x in first.items():
            cells, drops = [], []
            for r in have:
                dv, vv = R[r]["pc_dev"][cid], R[r]["pc_val"][cid]
                td, tv = float(dv["top1"]), float(vv["top1_val_sach"])
                drops.append(tv - td)
                cells.append(f"{td:.2f} [{float(dv['ci95_thap']):.2f}; {float(dv['ci95_cao']):.2f}] / {tv:.3f} / "
                             f"{100 * (tv - td):+.0f}")
            rows.append((sum(drops) / len(drops), f"| {cid} {x['ten_viet']} | {x['n']} | " + " | ".join(cells)
                         + f" | {100 * sum(drops) / len(drops):+.0f} |"))
        rows.sort(key=lambda t: -t[0])
        L += [hdr, "|---|---|" + "---|" * (len(have) + 1)] + [t[1] for t in rows]
    L += ["", "### 2b. 10 cặp nhầm nhiều nhất trên dev_ext", "",
          "(thật → dự đoán: số ảnh / số ảnh dev_ext của lớp thật). Nhiều cặp chỉ 1 ảnh nên bằng điểm; bằng điểm thì xếp "
          "theo mã lớp thật rồi mã lớp đoán — thứ tự trong nhóm bằng điểm không có ý nghĩa.", ""]
    for r, _ in RUNS:
        d = R[r]["dev"]
        if d and d.get("cap_nham_nhieu_nhat"):
            L.append(f"- **{r}**: " + "; ".join(f"{x['that']} → {x['du_doan']}: {x['so_anh']}/{x['n_lop_that']}"
                                                for x in d["cap_nham_nhieu_nhat"]))

    L += ["", "### 2c. Mít / sầu riêng theo dạng ảnh trên dev_ext", "",
          "dang_anh do người dùng gán (data_meta/dang_anh_27_28.csv, gộp vào external_metadata.csv): nguyen_qua "
          "(gồm cả quả bổ đôi còn vỏ) / mui. Rất ít ảnh mỗi ô → CI 95% bootstrap rất rộng.", "",
          "| Run | 27 mít nguyên quả | 27 mít múi | 28 sầu riêng nguyên quả | 28 sầu riêng múi |", "|---|---|---|---|---|"]
    for r, _ in RUNS:
        dd = (R[r]["dev"] or {}).get("theo_dang_anh")
        if dd:
            cell = lambda x: (f"{x['dung']}/{x['n']} = {x['top1']:.2f} [{x['ci95_bootstrap'][0]:.2f}; "  # noqa: E731
                              f"{x['ci95_bootstrap'][1]:.2f}]") if x["n"] else "—"
            L.append(f"| {r} | " + " | ".join(cell(dd[k]) for k in ("27_nguyen_qua", "27_mui", "28_nguyen_qua", "28_mui"))
                     + " |")

    L += ["", "## 3. Hiệu chỉnh (temperature scaling)", "",
          "T khớp trên **toàn bộ val_sạch** (eval_dev_ext.py); ECE 15 bin / NLL đo trên ảnh trong phạm vi của dev_ext. "
          "Cột val_B_sạch: số của compare_eval.py (T khớp trên val_A_sạch), để tham khảo.", "",
          "| Run | T (val_sạch) | ECE dev_ext trước → sau | NLL dev_ext trước → sau | ECE val_B_sạch trước → sau |",
          "|---|---|---|---|---|"]
    for r, _ in RUNS:
        c, d = R[r]["cmp"], R[r]["dev"]
        if not d:
            L.append(f"| {r} | chưa có | | | |")
            continue
        h = d["hieu_chinh_dev_ext"]
        hv = c["hieu_chinh"] if c else None
        L.append(f"| {r} | {d['T_val_sach']:.4f} | {f4(h['truoc']['ece'])} → {f4(h['sau']['ece'])} | "
                 f"{f4(h['truoc']['nll'])} → {f4(h['sau']['nll'])} | "
                 + (f"{f4(hv['val_B_sach_truoc']['ece'])} → {f4(hv['val_B_sach_sau']['ece'])} |" if hv else "— |"))

    L += ["", "## 4. Từ chối ảnh ngoài phạm vi", "",
          "dev_ext: ảnh trong phạm vi vs ảnh ngoài phạm vi của dev_ext, mỗi nhóm ngoài phạm vi tổng trọng số 1. "
          "val: val_B_sạch vs OOS_B (compare_eval.py). B2: AUROC dev_ext có quy tắc khac; cột AUROC val của B2 là "
          "KHÔNG quy tắc khac (compare_eval.py trên Kaggle) — số có quy tắc xem mục 9b.", "",
          "| Run | AUROC dev_ext msp | energy | margin | msp gần / xa | FPR@TPR95 dev_ext (msp) | AUROC val msp | energy | margin |",
          "|---|---|---|---|---|---|---|---|---|"]
    for r, _ in RUNS:
        c, d = R[r]["cmp"], R[r]["dev"]
        if not d:
            L.append(f"| {r} | chưa có | | | | | | | |")
            continue
        t = d["tu_choi"]
        tv = c["tu_choi"] if c else None
        L.append(f"| {r} | {f4(t['msp']['auroc'])} | {f4(t['energy']['auroc'])} | {f4(t['margin']['auroc'])} | "
                 f"{f4(t['msp']['auroc_gan'])} / {f4(t['msp']['auroc_xa'])} | "
                 + (pct(t['msp']['fpr_at_tpr95']) if t['msp']['fpr_at_tpr95'] is not None else
                    f"không đạt (TPR tối đa {pct(t['msp']['tpr_toi_da'])}, FPR tại đó {pct(t['msp']['fpr_tai_tpr_toi_da'])})")
                 + " | "
                 + (" | ".join(f4(tv[k]["tat_ca"]["auroc"]) for k in ("msp", "energy", "margin")) if tv else "— | — | —")
                 + " |")

    L += ["", "## 5. Ngưỡng từ chối chọn trên dev_ext", "",
          "Ba quy tắc như data_meta/thresholds.json; chọn và đo trên CÙNG dev_ext → số tại ngưỡng lạc quan. Chưa ghi vào "
          "thresholds.json (chờ duyệt). TPR = tỉ lệ ảnh trong phạm vi được chấp nhận; FPR = tỉ lệ (trọng số) ảnh ngoài "
          "phạm vi bị chấp nhận; acc = top-1 trên ảnh được chấp nhận.", ""]
    for k in ("msp", "energy", "margin"):
        L += [f"**Điểm {k}**", "", "| Run | quy tắc | ngưỡng | TPR | FPR | acc chấp nhận | n chấp nhận |", "|---|---|---|---|---|---|---|"]
        for r, _ in RUNS:
            d = R[r]["dev"]
            if not d:
                continue
            for q in NGUONG:
                x = d["nguong"][k][q]
                qq = q + (" (không đạt TPR 95%: ngưỡng thấp nhất hợp lệ)" if x.get("khong_dat") else "")
                L.append(f"| {r} | {qq} | {x['nguong']:.6g} | {pct(x['tpr'])} | {pct(x['fpr_oos'])} | "
                         f"{pct(x['acc_anh_chap_nhan'])} | {x['n_chap_nhan']} |")
        L.append("")

    L += ["## 6. Cặp dễ nhầm (quy tắc 11, chỉ số đo được)", "",
          "Tỉ lệ nhầm trong nhóm = ảnh của nhóm bị đoán sang lớp khác TRONG nhóm / tổng ảnh nhóm. Ma trận con: "
          "runs/<run>/dev_ext/confusable.md.", ""]
    groups = list(any_dev["cap_de_nham"])
    L += ["| Run | tập | " + " | ".join(groups) + " |", "|---|---|" + "---|" * len(groups)]
    for r, _ in RUNS:
        c, d = R[r]["cmp"], R[r]["dev"]
        if c:
            L.append(f"| {r} | val_sạch | " + " | ".join(
                f"{c['cap_de_nham_val_sach'][g]['nham_trong_nhom']}/{c['cap_de_nham_val_sach'][g]['n']}"
                if g in c["cap_de_nham_val_sach"] else "—" for g in groups) + " |")
        if d:
            L.append(f"| {r} | dev_ext | " + " | ".join(
                f"{d['cap_de_nham'][g]['nham_trong_nhom']}/{d['cap_de_nham'][g]['n']}" for g in groups) + " |")

    L += ["", "## 7. Kích thước và tốc độ suy luận CPU", ""]
    if bench:
        info = bench.get("may", bench.get("env", {}))
        L += [f"`src/bench_cpu.py --run_dir ...` (best.pt của từng run), {json.dumps(info, ensure_ascii=False)}. "
              "PyTorch eager, 1 luồng, đầu vào 1×3×224×224 — chưa phải LiteRT trên điện thoại.", "",
              "| Run | tham số (M) | FP32 (MB) | trễ TB ± lệch chuẩn (ms) | trung vị (ms) | p90 (ms) |", "|---|---|---|---|---|---|"]
        for b in bench["ket_qua"] if "ket_qua" in bench else bench["results"]:
            L.append(f"| {Path(b['run_dir']).name if b.get('run_dir') else b['model']} | {b['params'] / 1e6:.2f} | "
                     f"{b['fp32_mb']:.1f} | {b['mean_ms']:.1f} ± {b['std_ms']:.1f} | {b['median_ms']:.1f} | {b['p90_ms']:.1f} |")
    else:
        L.append("Chưa đo.")

    L += ["", "## 8. Đề xuất", ""]
    p = Path(a.de_xuat)
    L += [p.read_text(encoding="utf-8").strip() if p.exists() else "Chưa viết."]
    L += phan_b2(R, a)
    Path(a.out).write_text("\n".join(L) + "\n", encoding="utf-8")
    print("ghi", a.out)


if __name__ == "__main__":
    main()
