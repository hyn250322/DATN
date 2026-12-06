"""Chia ảnh tự chụp thành dev / test THEO PHIÊN CHỤP (phien_chup), không theo ảnh.

- Đơn vị = phien_chup (toàn cục: một phiên có thể chứa nhiều lớp và cả ảnh ngoài phạm vi -> cả phiên cùng một phía).
- Mặc định ~25% số phiên của mỗi lớp vào dev (stratify theo class_id, 'oos' là một lớp), seed 42, tham lam:
  duyệt phiên mới theo thứ tự ngẫu nhiên, cho vào dev nếu còn lớp nào trong phiên chưa đủ chỉ tiêu dev và không lớp
  nào vượt chỉ tiêu; còn lại vào test. Chỉ tiêu dev của lớp có n phiên = round(ratio·n), tối thiểu 1 khi n ≥ 2;
  lớp chỉ có 1 phiên -> phiên đó vào test (cảnh báo).
- Chạy lại: phiên đã có split_own GIỮ NGUYÊN (dev có thể đã dùng để chỉnh ngưỡng; đổi phía sẽ rò rỉ); chỉ phiên mới được
  chia. --resplit chia lại tất cả, bị từ chối nếu data_meta/test_runs.csv đã có lần chạy test.
- Chỉ ảnh trang_thai = ok được chia; dòng khác split_own để trống.
- Kiểm tra bằng code (check_split): không phiên nào có ảnh ở cả dev và test; giá trị chỉ dev/test/rỗng.
- Chỉ đọc METADATA; không mở ảnh.

Chạy: python -I src/split_own.py [--dev_ratio 0.25] [--seed 42]
"""
import argparse
import csv
import random
import sys
from collections import Counter, defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))  # chạy được với python -I
from own_data import ROOT, read_own_meta, write_own_meta  # noqa: E402

TEST_RUNS = ROOT / "data_meta/test_runs.csv"
REPORT = ROOT / "docs/own_split_report.md"


def check_split(rows):
    """Ném ValueError nếu một phiên nằm ở cả dev và test, hoặc giá trị split_own lạ."""
    sides = defaultdict(set)
    for r in rows:
        s = r.get("split_own", "")
        if s not in ("dev", "test", ""):
            raise ValueError(f"{r['image_id']}: split_own '{s}' không hợp lệ")
        if s:
            sides[r["phien_chup"]].add(s)
    both = sorted(p for p, s in sides.items() if len(s) > 1)
    if both:
        raise ValueError(f"phiên ở cả dev và test: {both}")
    return True


def assign(rows, dev_ratio=0.25, seed=42, resplit=False, warn=print):
    """Ghi r['split_own'] cho mọi dòng. -> (n_phien_moi, chỉ tiêu theo lớp)."""
    ok = [r for r in rows if r["trang_thai"] == "ok" and r.get("phien_chup")]
    for r in rows:
        if r["trang_thai"] != "ok":
            r["split_own"] = ""
        elif resplit:
            r["split_own"] = ""
    sess_cls = defaultdict(set)
    fixed = {}
    for r in ok:
        sess_cls[r["phien_chup"]].add(r["class_id"])
        if r.get("split_own"):
            if fixed.setdefault(r["phien_chup"], r["split_own"]) != r["split_own"]:
                raise ValueError(f"phiên {r['phien_chup']} đã có ở cả dev và test — sửa tay trước khi chạy")
    cls_sess = defaultdict(set)
    for s, cs in sess_cls.items():
        for c in cs:
            cls_sess[c].add(s)
    target = {}
    for c, ss in cls_sess.items():
        n = len(ss)
        target[c] = 0 if n < 2 else max(1, round(dev_ratio * n))
        if n < 2:
            warn(f"lớp {c}: chỉ {n} phiên -> không có phiên dev cho lớp này")
    dev_cnt = Counter()
    for s, side in fixed.items():
        if side == "dev":
            for c in sess_cls[s]:
                dev_cnt[c] += 1
    new = sorted(s for s in sess_cls if s not in fixed)
    random.Random(seed).shuffle(new)
    side_of = dict(fixed)
    for s in new:
        cs = sess_cls[s]
        need = any(dev_cnt[c] < target[c] for c in cs)
        over = any(dev_cnt[c] + 1 > target[c] for c in cs)
        if need and not over:
            side_of[s] = "dev"
            for c in cs:
                dev_cnt[c] += 1
        else:
            side_of[s] = "test"
    for r in ok:
        r["split_own"] = side_of[r["phien_chup"]]
    return len(new), target


def main(argv=None):
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser()
    ap.add_argument("--meta", default=None)
    ap.add_argument("--dev_ratio", type=float, default=0.25)
    ap.add_argument("--seed", type=int, default=42)
    ap.add_argument("--resplit", action="store_true")
    ap.add_argument("--test_runs", default=str(TEST_RUNS))
    ap.add_argument("--report", default=str(REPORT))
    args = ap.parse_args(argv)
    rows = read_own_meta(args.meta)
    if not rows:
        print("chưa có ảnh tự chụp (own_metadata.csv trống/không có) -> không chia")
        return rows
    if args.resplit and Path(args.test_runs).exists() and Path(args.test_runs).stat().st_size > 0:
        raise SystemExit("--resplit bị từ chối: tập test đã được chạy (data_meta/test_runs.csv)")
    n_new, target = assign(rows, args.dev_ratio, args.seed, args.resplit)
    check_split(rows)
    write_own_meta(rows, args.meta)

    with (ROOT / "data_meta/classes.csv").open(encoding="utf-8-sig") as f:
        names = {r["class_id"]: r["ten_viet"] for r in csv.DictReader(f)}
    stat = defaultdict(lambda: {"dev": [0, set()], "test": [0, set()]})
    for r in rows:
        if r["split_own"]:
            stat[r["class_id"]][r["split_own"]][0] += 1
            stat[r["class_id"]][r["split_own"]][1].add(r["phien_chup"])
    L = ["# Chia ảnh tự chụp dev / test (theo phiên chụp)", "",
         f"Seed {args.seed}, dev_ratio {args.dev_ratio}. Phiên mới chia lần này: {n_new}. Chỉ đếm metadata, không mở ảnh.",
         "Kiểm tra không phiên nào ở cả hai phía: ĐẠT.", "",
         "| class_id | lớp | dev ảnh | dev phiên | test ảnh | test phiên | chỉ tiêu dev (phiên) |", "|---|---|---|---|---|---|---|"]
    for c in sorted(stat, key=lambda c: (c == "oos", int(c) if c != "oos" else 0)):
        d, t = stat[c]["dev"], stat[c]["test"]
        L.append(f"| {c} | {names.get(c, 'ngoài phạm vi')} | {d[0]} | {len(d[1])} | {t[0]} | {len(t[1])} | {target.get(c, '')} |")
    dang = Counter((r["class_id"], r["dang_anh"], r["split_own"]) for r in rows
                   if r["split_own"] and names.get(r["class_id"]) in ("mít", "sầu riêng"))
    if dang:
        L += ["", "Mít / sầu riêng theo dạng ảnh:", ""] + [f"- {names[c]} {da or '(trống)'} {s}: {n}"
                                                          for (c, da, s), n in sorted(dang.items())]
    Path(args.report).parent.mkdir(parents=True, exist_ok=True)
    Path(args.report).write_text("\n".join(L) + "\n", encoding="utf-8")
    print("\n".join(L))
    return rows


if __name__ == "__main__":
    main()
