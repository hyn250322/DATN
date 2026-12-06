"""Ảnh tự chụp (data/own/) + KHÓA TẬP TEST.

- data_meta/own_metadata.csv: một dòng mỗi ảnh tự chụp (sinh bởi ingest_own.py, cột split_own do split_own.py ghi).
- Khóa test (quy tắc 4–5 CLAUDE.md): ảnh split_own = test chỉ được đọc bởi src/eval_test.py sau khi gọi
  unlock_test(confirm_final=True). Mọi đường đọc ảnh khác đều qua:
    * load_own(splits)            -> từ chối "test" khi chưa mở khóa;
    * assert_not_test(paths)      -> ImageRows (data_common) gọi cho MỌI dataset, nên train/calibrate/eval_val/... không
                                     đọc được ảnh test kể cả khi ai đó tự ghép đường dẫn.
  Đường dẫn test gồm cả bản gốc (data/own/...) lẫn bản sạch (data/processed/own/...).
"""
import csv
import os
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OWN_DIR = ROOT / "data/own"
OWN_CLEAN = ROOT / "data/processed/own"
OWN_META = ROOT / "data_meta/own_metadata.csv"
OWN_FIELDS = ["image_id", "class_id", "mo_ta_oos", "dang_anh", "phien_chup", "nen", "anh_sang", "ngay_chup",
              "duong_dan", "duong_dan_goc", "sha256", "sha256_goc", "phash", "rong", "cao", "tac_gia", "giay_phep",
              "loai_nguon", "trang_thai", "trung_voi", "ghi_chu", "split_own"]
DANG_ANH = ("nguyen_qua", "mui", "cat_lat", "nhieu_qua", "khac")


class TestLockError(PermissionError):
    """Đọc ảnh test tự chụp khi chưa mở khóa (chỉ eval_test.py --confirm-final được mở)."""


_UNLOCKED = False


def unlock_test(confirm_final=False):
    """Chỉ src/eval_test.py gọi, sau khi người dùng truyền --confirm-final."""
    global _UNLOCKED
    if confirm_final is not True:
        raise TestLockError("mở khóa test cần confirm_final=True (eval_test.py --confirm-final)")
    _UNLOCKED = True


def lock_test():
    global _UNLOCKED
    _UNLOCKED = False


def is_test_unlocked():
    return _UNLOCKED


def read_own_meta(meta=None):
    p = Path(meta or os.environ.get("DATN_OWN_META") or OWN_META)
    if not p.exists():
        return []
    with p.open(encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


def write_own_meta(rows, meta=None):
    p = Path(meta or os.environ.get("DATN_OWN_META") or OWN_META)
    p.parent.mkdir(parents=True, exist_ok=True)
    with p.open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=OWN_FIELDS, extrasaction="ignore")
        w.writeheader()
        w.writerows(rows)


def own_abs(rel):
    p = Path(rel)
    return p if p.is_absolute() else ROOT / p


def _norm(p):
    return os.path.normcase(os.path.abspath(str(p)))


def locked_paths(meta=None):
    """Tập đường dẫn (đã chuẩn hóa) của mọi ảnh split_own = test (bản sạch + bản gốc)."""
    rows = read_own_meta(meta)
    shas = {r["sha256_goc"] for r in rows if r.get("split_own") == "test"}
    out = set()
    for r in rows:  # gồm cả bản sao trùng byte của ảnh test (trung_noi_bo, không có split_own)
        if r.get("split_own") == "test" or r.get("sha256_goc") in shas:
            for k in ("duong_dan", "duong_dan_goc"):
                if r.get(k):
                    out.add(_norm(own_abs(r[k])))
    return out


def assert_not_test(paths, meta=None):
    """Ném TestLockError nếu có đường dẫn nào là ảnh test tự chụp và test chưa được mở khóa."""
    if _UNLOCKED:
        return
    tp = locked_paths(meta)
    if not tp:
        return
    bad = [str(p) for p in paths if _norm(p) in tp]
    if bad:
        raise TestLockError(f"{len(bad)} ảnh thuộc tập TEST tự chụp (vd. {bad[0]}); chỉ eval_test.py --confirm-final "
                            "được đọc")


def load_own(splits=("dev",), meta=None, status="ok"):
    """Dòng metadata ảnh tự chụp theo split_own. 'test' bị từ chối khi chưa mở khóa."""
    splits = (splits,) if isinstance(splits, str) else tuple(splits)
    if "test" in splits and not _UNLOCKED:
        raise TestLockError("load_own('test') bị khóa; chỉ eval_test.py --confirm-final được đọc")
    return [r for r in read_own_meta(meta) if r.get("split_own") in splits and (status is None or r["trang_thai"] == status)]
