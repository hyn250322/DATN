"""Việc 4: chia train/val CHỈ cho dữ liệu công khai -> cột split trong images_metadata.csv,
data_meta/class_weights.csv, docs/split_report.md. Không tạo test (test = ảnh tự chụp, chưa đụng tới).

- Bỏ split gốc của các bộ; chỉ dùng ảnh trang_thai = ok của 30 lớp.
- Đơn vị chia = dup_group (nếu có) / group_id (nếu có) / chính ảnh; cả đơn vị vào cùng một tập.
- Stratify theo class_id: trong mỗi lớp xáo đơn vị (seed) rồi lấy vào val tới khi đạt
  max(round(val_ratio * n), min_val_per_class). Lớp không đạt được min_val thì báo lại.
- class_weight = N_train / (K * n_train_lop) (nghịch đảo tần suất, chuẩn hóa để trung bình theo ảnh = 1).
- train_cap_per_class: chỉ báo cáo, chưa áp dụng.
Tham số: data_meta/data_config.json.

Chạy: python -I src/split_data.py
"""
import csv
import json
import random
import sys
from collections import Counter, defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))  # chạy được với python -I
from dedupe import META, near_pairs
from inventory import ROOT, load_classes

CONFIG = ROOT / "data_meta/data_config.json"
WEIGHTS = ROOT / "data_meta/class_weights.csv"
OOS = ROOT / "data_meta/out_of_scope.csv"
REPORT = ROOT / "docs/split_report.md"


def unit_of(r):
    return r["dup_group"] or (f"G:{r['group_id']}" if r["group_id"] else f"I:{r['image_id']}")


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    cfg = json.loads(CONFIG.read_text(encoding="utf-8"))
    classes = load_classes()
    with META.open(encoding="utf-8-sig") as f:
        rd = csv.DictReader(f)
        rows, fields = list(rd), list(rd.fieldnames)
    if "split" not in fields:
        fields.append("split")
    for r in rows:
        r["split"] = ""

    rng = random.Random(cfg["seed"])
    plan = {}
    for cid in sorted(classes, key=int):
        units = defaultdict(list)
        for r in rows:
            if r["class_id"] == cid and r["trang_thai"] == "ok":
                units[unit_of(r)].append(r)
        keys = sorted(units)
        rng.shuffle(keys)
        n = sum(len(v) for v in units.values())
        target = max(round(cfg["val_ratio"] * n), cfg["min_val_per_class"])
        n_val = 0
        for k in keys:
            sp = "val" if n_val < target else "train"
            n_val += len(units[k]) if sp == "val" else 0
            for r in units[k]:
                r["split"] = sp
        plan[cid] = {"n": n, "target": target, "ratio_target": round(cfg["val_ratio"] * n), "units": len(keys)}

    with META.open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        w.writerows(rows)

    # kiểm tra rò rỉ
    grp_split = defaultdict(set)
    for r in rows:
        if r["split"]:
            grp_split[unit_of(r)].add(r["split"])
    leak_groups = [g for g, s in grp_split.items() if len(s) > 1]
    dg_split = defaultdict(set)  # theo dup_group trên MỌI ảnh có split
    for r in rows:
        if r["split"] and r["dup_group"]:
            dg_split[r["dup_group"]].add(r["split"])
    leak_dg = [g for g, s in dg_split.items() if len(s) > 1]
    used = [r for r in rows if r["split"]]
    sha_split = defaultdict(set)
    for r in used:
        sha_split[r["sha256"]].add(r["split"])
    leak_sha = sum(1 for s in sha_split.values() if len(s) > 1)
    leak_phash = 0  # kiểm tra lại trực tiếp: cặp train–val cùng lớp có Hamming <= 6
    for cid in classes:
        sub = [r for r in used if r["class_id"] == cid]
        for a, b, _ in near_pairs([int(r["phash"], 16) for r in sub], 6):
            leak_phash += sub[a]["split"] != sub[b]["split"]
    print(f"dup_group/đơn vị ở cả train và val: {len(leak_groups)}; dup_group: {len(leak_dg)}; "
          f"sha256 ở cả hai: {leak_sha}; cặp pHash<=6 train–val cùng lớp: {leak_phash}")

    cnt = defaultdict(Counter)
    src = defaultdict(Counter)
    for r in used:
        cnt[r["class_id"]][r["split"]] += 1
        src[r["split"]][r["bo_nguon"]] += 1
    n_train = sum(c["train"] for c in cnt.values())
    K = len(classes)
    with WEIGHTS.open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(["class_id", "ten_viet", "n_train", "n_val", "tan_suat_train", "class_weight"])
        for cid in sorted(classes, key=int):
            nt = cnt[cid]["train"]
            w.writerow([cid, classes[cid], nt, cnt[cid]["val"], f"{nt / n_train:.5f}", f"{n_train / (K * nt):.4f}"])
    write_report(cfg, classes, cnt, src, plan, leak_dg, leak_groups, leak_sha, leak_phash, n_train)
    print(f"ghi {META.relative_to(ROOT)} (cột split), {WEIGHTS.relative_to(ROOT)}, {REPORT.relative_to(ROOT)}")


def write_report(cfg, classes, cnt, src, plan, leak_dg, leak_groups, leak_sha, leak_phash, n_train):
    K = len(classes)
    cap = cfg["train_cap_per_class"]
    L = ["# Báo cáo chia tập (Việc 4) — chỉ dữ liệu công khai", "",
         "Sinh bởi `python -I src/split_data.py`; tham số ở data_meta/data_config.json "
         f"(seed={cfg['seed']}, val_ratio={cfg['val_ratio']}, min_val_per_class={cfg['min_val_per_class']}). "
         "Bỏ split gốc của các bộ; chỉ ảnh trang_thai = ok; chia theo đơn vị dup_group / group_id / ảnh, "
         "stratify theo class_id. **Không có tập test** từ dữ liệu công khai (test = ảnh tự chụp, chưa đụng tới).", "",
         "Lưu ý: dedupe giữ đúng 1 ảnh ok mỗi dup_group, nên mỗi đơn vị chia hiện chỉ có 1 ảnh; "
         "group_id của ảnh công khai đang trống.", ""]

    L += ["## 1. Số ảnh theo lớp × tập", "",
          "| class_id | Tên | train | val | Tổng | % val | Ghi chú | class_weight | train bị cắt nếu cap=" + str(cap) + " |",
          "|---|---|---|---|---|---|---|---|---|"]
    low, raised = [], []
    for cid in sorted(classes, key=int):
        c = cnt[cid]
        tot = c["train"] + c["val"]
        note = ""
        if plan[cid]["target"] > plan[cid]["ratio_target"]:
            note = f"val nâng từ {plan[cid]['ratio_target']} lên {plan[cid]['target']} để đạt tối thiểu"
            raised.append(cid)
        if c["val"] < cfg["min_val_per_class"]:
            low.append(cid)
            note = (note + "; " if note else "") + "**val < tối thiểu**"
        L.append(f"| {cid} | {classes[cid]} | {c['train']} | {c['val']} | {tot} | {c['val'] / tot:.1%} | {note} | "
                 f"{n_train / (K * c['train']):.3f} | {max(0, c['train'] - cap)} |")
    tt, tv = sum(c["train"] for c in cnt.values()), sum(c["val"] for c in cnt.values())
    L += [f"| | **Tổng** | {tt} | {tv} | {tt + tv} | {tv / (tt + tv):.1%} | | | "
          f"{sum(max(0, c['train'] - cap) for c in cnt.values())} |", "",
          f"class_weight ghi ở data_meta/class_weights.csv (N_train / (K · n_lớp), K={K}). "
          f"Cap {cap} ảnh train/lớp: CHƯA áp dụng.", ""]

    L += ["## 2. Tỉ lệ nguồn trong train và val", "", "| Bộ | train | % train | val | % val |", "|---|---|---|---|---|"]
    for bo in sorted(set(src["train"]) | set(src["val"]), key=lambda b: int(b[1:])):
        L.append(f"| {bo} | {src['train'][bo]} | {src['train'][bo] / tt:.1%} | {src['val'][bo]} | {src['val'][bo] / tv:.1%} |")
    L.append("")

    L += ["## 3. Lớp có val < " + str(cfg["min_val_per_class"]), ""]
    L.append(", ".join(f"{c} {classes[c]} ({cnt[c]['val']})" for c in low) if low else "Không có.")
    if raised:
        L.append("")
        L.append("Lớp phải nâng số ảnh val so với tỉ lệ 20% (không hạ ngưỡng): "
                 + ", ".join(f"{c} {classes[c]} ({plan[c]['ratio_target']} → {plan[c]['target']})" for c in raised) + ".")
    L.append("")

    L += ["## 4. Kiểm tra rò rỉ train–val", "",
          f"- dup_group xuất hiện ở cả train và val (xét mọi ảnh có split): **{len(leak_dg)}**",
          f"- đơn vị chia (dup_group/group_id/ảnh) ở cả hai tập: **{len(leak_groups)}**",
          f"- sha256 xuất hiện ở cả hai tập: **{leak_sha}**",
          f"- cặp ảnh cùng lớp, một train một val, pHash Hamming ≤ 6 (kiểm tra lại trực tiếp): **{leak_phash}**",
          "", "Kết luận: " + ("không phát hiện rò rỉ theo các tiêu chí trên." if not (leak_dg or leak_groups or leak_sha or leak_phash)
                              else "CÓ rò rỉ — xem số liệu trên."),
          "Giới hạn: chỉ phát hiện trùng/gần trùng theo pHash ≤ 6; ảnh cùng vật thể/cùng cảnh nhưng khác góc "
          "(vd. S4 chụp liên tiếp ở một chợ) có thể vẫn chia ở hai tập.", ""]

    if OOS.exists():
        with OOS.open(encoding="utf-8-sig") as f:
            oos = list(csv.DictReader(f))
        st = Counter(r["trang_thai"] for r in oos)
        sp = Counter(r["split_oos"] for r in oos if r["split_oos"])
        names = defaultdict(lambda: {"val": 0, "dd": 0, "goc": set(), "bo": set()})
        for r in oos:
            if r["split_oos"]:
                e = names[r["ten_chuan"]]
                e["val" if r["split_oos"] == "oos_val" else "dd"] += 1
                e["goc"].add(r["ten_goc"])
                e["bo"].add(r["bo_nguon"])
        L += ["## 5. Tập ngoài phạm vi (data_meta/out_of_scope.csv, src/out_of_scope.py)", "",
              f"Tổng {len(oos)} ảnh: " + ", ".join(f"{k} {v}" for k, v in st.most_common()) + ". "
              f"oos_val {sp['oos_val']}, de_danh {sp['de_danh']}, {len(names)} tên chuẩn hóa. "
              "oos_val dùng chọn ngưỡng từ chối; tách hẳn khỏi tập test ngoài phạm vi sẽ tự chụp.", "",
              "| Tên chuẩn hóa | Tên gốc | Bộ | oos_val | de_danh |", "|---|---|---|---|---|"]
        for nm in sorted(names):
            e = names[nm]
            L.append(f"| {nm} | {', '.join(sorted(e['goc']))} | {', '.join(sorted(e['bo'], key=lambda b: int(b[1:])))} | "
                     f"{e['val']} | {e['dd']} |")
        L.append("")
    REPORT.write_text("\n".join(L) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
