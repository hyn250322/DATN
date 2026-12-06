"""Kiểm tra zip do chế độ thu thập của app xuất ra (bản debug) có nhập được bằng src/ingest_own.py không.

Giải nén vào thư mục tạm (KHÔNG ghi data/own/), gọi đúng hàm scan() của ingest_own, so từng ảnh với thu_thap_app.csv:
class_id, phien_chup, dang_anh (trong phạm vi), mo_ta_oos (ngoài phạm vi). Kiểm tra thêm: zip không lỗi CRC, CSV đúng cột,
ảnh mở được, EXIF không còn GPS.

Chạy: python src/check_app_export.py <tệp.zip>
      python src/check_app_export.py --pull   (kéo zip mới nhất từ điện thoại qua adb run-as về runs/app_export/)
"""
import argparse
import csv
import io
import os
import subprocess
import sys
import tempfile
import zipfile
from pathlib import Path

from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ingest_own import CLASSES, scan  # noqa: E402
from own_data import DANG_ANH, ROOT  # noqa: E402

PKG = "com.datn.rau_cu_qua"
COT = ["image_id", "class_id", "mo_ta_oos", "dang_anh", "phien_chup", "thoi_gian", "du_doan_top3", "xac_suat", "tu_choi",
       "model_version", "dinh_dang", "thoi_gian_chup"]
DINH_DANG = {"jpeg": "JPEG", "png": "PNG", "webp": "WEBP"}  # heic: Pillow chưa đọc được (cần pillow-heif, chưa cài)


def adb_path():
    p = Path(os.environ.get("LOCALAPPDATA", "")) / "Android/Sdk/platform-tools/adb.exe"
    return str(p) if p.exists() else "adb"


def pull():
    ls = subprocess.run([adb_path(), "shell", f"run-as {PKG} ls files/xuat"], capture_output=True, text=True, check=True)
    names = sorted(n for n in ls.stdout.split() if n.endswith(".zip"))
    if not names:
        raise SystemExit("không có zip trong files/xuat của app")
    out = ROOT / "runs/app_export" / names[-1]
    out.parent.mkdir(parents=True, exist_ok=True)
    r = subprocess.run([adb_path(), "exec-out", "run-as", PKG, "cat", f"files/xuat/{names[-1]}"], capture_output=True, check=True)
    out.write_bytes(r.stdout)
    print(f"kéo về {out} ({len(r.stdout)} byte)")
    return out


def check(zpath):
    """-> danh sách lỗi (rỗng = đạt) và số ảnh."""
    err = []
    with zipfile.ZipFile(zpath) as z:
        bad = z.testzip()
        if bad:
            err.append(f"CRC sai: {bad}")
        raw = z.read("thu_thap_app.csv")
        if not raw.startswith(b"\xef\xbb\xbf"):
            err.append("thu_thap_app.csv không có BOM utf-8-sig")
        rows = list(csv.DictReader(io.StringIO(raw.decode("utf-8-sig"), newline="")))
        cols = next(csv.reader(io.StringIO(raw.decode("utf-8-sig"))))
        if cols != COT:
            err.append(f"cột CSV {cols} khác {COT}")
        with tempfile.TemporaryDirectory() as tmp:
            z.extractall(tmp)
            with CLASSES.open(encoding="utf-8-sig") as f:
                class_ids = {r["class_id"] for r in csv.DictReader(f)}
            warns = []
            items = scan(Path(tmp), class_ids, warns.append)
            err += [f"ingest_own cảnh báo: {w}" for w in warns]
            by_id = {it["file"].stem: it for it in items}
            if len(items) != len(rows):
                err.append(f"ingest_own thấy {len(items)} ảnh, CSV có {len(rows)} dòng")
            for r in rows:
                it = by_id.get(r["image_id"])
                if it is None:
                    err.append(f"{r['image_id']}: ingest_own không thấy ảnh")
                    continue
                if it["class_id"] != r["class_id"] or it["phien_chup"] != r["phien_chup"]:
                    err.append(f"{r['image_id']}: ingest đọc {it['class_id']}/{it['phien_chup']}, CSV {r['class_id']}/{r['phien_chup']}")
                if r["class_id"] == "oos":
                    if it["mo_ta_oos"] != r["mo_ta_oos"].strip():
                        err.append(f"{r['image_id']}: mô tả ingest '{it['mo_ta_oos']}' khác CSV '{r['mo_ta_oos']}'")
                elif it["dang_anh"] != r["dang_anh"] or r["dang_anh"] not in DANG_ANH:
                    err.append(f"{r['image_id']}: dang_anh ingest '{it['dang_anh']}' / CSV '{r['dang_anh']}'")
                if r["dinh_dang"] == "heic":
                    print(f"{r['image_id']}: HEIC, bỏ qua kiểm ảnh (chưa có thư viện đọc)")
                    continue
                with Image.open(it["file"]) as im:
                    im.load()
                    if DINH_DANG.get(r["dinh_dang"]) != im.format:
                        err.append(f"{r['image_id']}: CSV ghi dinh_dang {r['dinh_dang']}, tệp là {im.format}")
                    gps = dict(im.getexif().get_ifd(0x8825))
                    if gps:
                        err.append(f"{r['image_id']}: còn GPS {gps}")
                print(f"{r['image_id']}: {it['class_id']} / {it['phien_chup']} / dang_anh={it['dang_anh'] or '-'} / "
                      f"mo_ta={it['mo_ta_oos'] or '-'} / {im.size} / top3 {r['du_doan_top3']} / tu_choi {r['tu_choi']}")
    return err, len(rows)


def main(argv=None):
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("zip", nargs="?")
    ap.add_argument("--pull", action="store_true")
    a = ap.parse_args(argv)
    zpath = pull() if a.pull else Path(a.zip)
    err, n = check(zpath)
    print(f"{n} ảnh; " + ("ĐẠT" if not err else "KHÔNG ĐẠT:\n- " + "\n- ".join(err)))
    return 0 if not err else 1


if __name__ == "__main__":
    sys.exit(main())
