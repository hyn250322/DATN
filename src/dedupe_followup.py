"""Bước sau dedupe (Việc 3, theo quyết định của người dùng 2026-10-20). Không xóa file.

1. Ảnh trong nhóm "cùng sha256 khác lớp" -> trang_thai = label_conflict (tất cả ảnh của nhóm).
2. Kiểm tra cà chua S6: ảnh bị đánh dấu trùng thống kê theo bộ của ảnh đại diện;
   contact sheet 20 cặp (ảnh bị loại | ảnh đại diện) -> docs/samples/check_tomato_S6.jpg. Không đổi trạng thái.
Ghi mục 8, 9 vào cuối docs/dedupe_report.md (thay thế nếu đã có -> chạy lại được).
Phải chạy lại sau mỗi lần chạy src/dedupe.py (dedupe.py ghi đè metadata và báo cáo).

Chạy: python -I src/dedupe_followup.py
"""
import csv
import random
import sys
from collections import Counter, defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))  # chạy được với python -I
from contact_sheet import make_sheet
from dedupe import META, REPORT
from inventory import ROOT

MARK = "## 8. Nhãn mâu thuẫn (label_conflict)"


def read_meta():
    with META.open(encoding="utf-8-sig") as f:
        rd = csv.DictReader(f)
        return list(rd), rd.fieldnames


def write_meta(rows, fields):
    with META.open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        w.writerows(rows)


def ham(a, b):
    return bin(int(a, 16) ^ int(b, 16)).count("1")


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    rows, fields = read_meta()
    by_sha = defaultdict(list)
    for r in rows:
        by_sha[r["sha256"]].append(r)
    conflict = [v for v in by_sha.values() if len({r["class_id"] for r in v}) > 1]
    changed = Counter(r["trang_thai"] for v in conflict for r in v if r["trang_thai"] != "label_conflict")
    for v in conflict:
        for r in v:
            r["trang_thai"] = "label_conflict"
    write_meta(rows, fields)
    n_conf = sum(len(v) for v in conflict)
    members = defaultdict(list)
    for r in rows:
        if r["dup_group"]:
            members[r["dup_group"]].append(r["trang_thai"])
    # nhóm có ảnh label_conflict và không còn ảnh ok (ảnh đại diện cũ bị chuyển sang label_conflict)
    lost_rep = {g for g, st in members.items() if "label_conflict" in st and "ok" not in st}
    print(f"label_conflict: {len(conflict)} nhóm sha256, {n_conf} ảnh (đổi ở lần chạy này: {dict(changed)})")

    # kiểm tra cà chua S6
    groups = defaultdict(list)
    for r in rows:
        if r["dup_group"]:
            groups[r["dup_group"]].append(r)
    rep = {g: next((r for r in m if r["trang_thai"] == "ok"), None) for g, m in groups.items()}
    tom = [r for r in rows if r["class_id"] == "1" and r["bo_nguon"] == "S6"]
    removed = [r for r in tom if r["trang_thai"] == "duplicate_removed"]
    rep_bo = Counter(rep[r["dup_group"]]["bo_nguon"] if rep[r["dup_group"]] else "(không có)" for r in removed)
    tom_groups = Counter(r["dup_group"] for r in removed)
    d_rep = [ham(r["phash"], rep[r["dup_group"]]["phash"]) for r in removed if rep[r["dup_group"]]]
    sha_same = sum(1 for r in removed if rep[r["dup_group"]] and r["sha256"] == rep[r["dup_group"]]["sha256"])
    pick = random.Random(42).sample(removed, min(20, len(removed)))
    cells, pair_lines = [], []
    for k, r in enumerate(pick, 1):
        p = rep[r["dup_group"]]
        cells += [ROOT / r["duong_dan"], ROOT / p["duong_dan"]]
        t, o = (2 * k - 2) // 20 + 1, (2 * k - 2) % 20 + 1  # mỗi tấm 20 ô, đánh số lại từ 1
        pair_lines.append(f"| {k} | {t}/{o} | {r['image_id']} | {t}/{o + 1} | {p['image_id']} ({p['bo_nguon']}) | "
                          f"{ham(r['phash'], p['phash'])} | {len(groups[r['dup_group']])} |")
    sheets = []
    out = ROOT / "docs/samples"
    for s in range(0, len(cells), 20):  # 20 cặp = 40 ảnh -> 2 tấm 5x4
        name = f"check_tomato_S6_{s // 20 + 1}.jpg"
        make_sheet(cells[s:s + 20], out / name)
        sheets.append(name)
    print(f"cà chua S6: {len(tom)} ảnh, bị loại {len(removed)}; theo bộ ảnh đại diện {dict(rep_bo)}; sheets {sheets}")

    hist = Counter(min(d // 4 * 4, 24) for d in d_rep)
    L = [MARK, "",
         f"Theo quyết định người dùng: mọi ảnh trong {len(conflict)} nhóm cùng sha256 khác lớp (mục 4) "
         f"-> trang_thai = label_conflict: {n_conf} ảnh. Không xóa file.", "",
         f"Hệ quả: {len(lost_rep)} dup_group mất ảnh đại diện (ảnh ok cũ nay là label_conflict) và không còn ảnh "
         "nào ok — không chọn lại đại diện (chờ người dùng quyết nếu cần): " + ", ".join(sorted(lost_rep)) + ".", "",
         "## 9. Kiểm tra cà chua S6", "",
         f"S6 cà chua: {len(tom)} ảnh; duplicate_removed {len(removed)}; ok "
         f"{sum(r['trang_thai'] == 'ok' for r in tom)}. Không đổi trạng thái ở bước này.", "",
         "| Bộ của ảnh đại diện | Số ảnh S6 bị loại |", "|---|---|",
         *[f"| {b} | {n} |" for b, n in rep_bo.most_common()], "",
         f"Số dup_group chứa các ảnh bị loại: {len(tom_groups)}; 5 nhóm lớn nhất (số ảnh S6 bị loại): "
         + ", ".join(f"{g}: {n} (cỡ nhóm {len(groups[g])})" for g, n in tom_groups.most_common(5)) + ".", "",
         f"Cùng sha256 với đại diện: {sha_same}. Khoảng cách pHash tới ảnh đại diện (khoảng: số ảnh): "
         + ", ".join(f"{k}–{k + 3 if k < 24 else '64'}: {v}" for k, v in sorted(hist.items())) + ".", "",
         f"Contact sheet 20 cặp (seed=42): " + ", ".join(f"docs/samples/{s}" for s in sheets)
         + ". Ô lẻ = ảnh bị loại, ô chẵn ngay sau = ảnh đại diện.", "",
         "Nhận xét bằng mắt (2026-10-20, 20 cặp seed=42): 18/20 cặp là các khung hình của cùng một quả cà chua "
         "(hoặc vài quả rất giống nhau) chụp xoay nhiều góc trên nền trắng, kiểu Fruits-360 — nằm trong 4 nhóm lớn "
         "D04975–D04978; vài cặp (vd. tấm 1 ô 3/4) không phân biệt được là cùng quả ở góc khác hay hai quả khác. "
         "2/20 cặp (đại diện ở S12) là cùng một ảnh. Kết luận: phần lớn ảnh cà chua S6 là khung hình xoay của "
         "rất ít quả; S6 đóng góp ít ảnh độc lập cho lớp này.", "",
         "| Cặp | Tấm/ô | Ảnh bị loại | Tấm/ô | Ảnh đại diện (bộ) | Hamming tới đại diện | Cỡ nhóm |", "|---|---|---|---|---|---|---|",
         *pair_lines, ""]
    text = REPORT.read_text(encoding="utf-8")
    if MARK in text:
        text = text[:text.index(MARK)]
    REPORT.write_text(text.rstrip("\n") + "\n\n" + "\n".join(L) + "\n", encoding="utf-8")
    print(f"ghi {REPORT.relative_to(ROOT)} mục 8, 9")


if __name__ == "__main__":
    main()
