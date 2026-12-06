"""Kiểm tra APK release của app: quyền (không có INTERNET), mã chế độ thu thập đã bị loại (chuỗi đặc trưng không còn trong
libapp.so), có đủ model/CSDL, dung lượng. In bảng kết quả.

Chạy: python src/check_release_apk.py [đường dẫn apk]  (mặc định app/build/app/outputs/flutter-apk/app-release.apk)
"""
import argparse
import hashlib
import json
import os
import subprocess
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
APK = ROOT / "app/build/app/outputs/flutter-apk/app-release.apk"
# Chuỗi chỉ có trong mã chế độ thu thập (lib/collect, lib/screens/collect_screen.dart) -> phải KHÔNG có trong bản release.
# (Không dùng "phien_chup": cột này có trong CREATE TABLE thu_thap ở history_db.dart, cố ý có ở mọi bản để CSDL cùng phiên bản.)
CHI_DEBUG = ["thu_thap_app.csv", "ngoai_pham_vi/", "trong_pham_vi/", "Thu thập (debug)", "Đang thu thập: ", "Lưu nhãn",
             "Xuất zip (ảnh gốc + CSV)"]
# Chuỗi của phần app thường -> phải CÓ (để chắc cách tìm chuỗi hoạt động).
# Có cả chuỗi tiếng Việt (lưu dạng UTF-16 trong AOT) để chứng tỏ cách dò chuỗi tiếng Việt hoạt động.
PHAI_CO = ["APP_READY", "assets/model/", "lich_su", "Rau quả hôm nay", "Mình chưa chắc đây là gì"]


def find_aapt2():
    bt = Path(os.environ.get("LOCALAPPDATA", "")) / "Android/Sdk/build-tools"
    c = sorted(bt.glob("*/aapt2.exe")) if bt.exists() else []
    return str(c[-1]) if c else "aapt2"


def has(blob, s):
    """Dart AOT lưu chuỗi ASCII/Latin-1 một byte mỗi ký tự, chuỗi khác dạng UTF-16LE: tìm cả hai."""
    try:
        if blob.find(s.encode("latin-1")) >= 0:
            return True
    except UnicodeEncodeError:
        pass
    return blob.find(s.encode("utf-16-le")) >= 0 or blob.find(s.encode("utf-8")) >= 0


def main(argv=None):
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("apk", nargs="?", default=str(APK))
    a = ap.parse_args(argv)
    apk = Path(a.apk)
    perms = subprocess.run([find_aapt2(), "dump", "permissions", str(apk)], capture_output=True, text=True, check=True).stdout
    with zipfile.ZipFile(apk) as z:
        names = z.namelist()
        so = [n for n in names if n.endswith("/libapp.so")]
        blob = z.read(so[0]) if so else b""
        cfg = json.loads(z.read("assets/flutter_assets/assets/model/model_config.json"))
        tfl = "assets/flutter_assets/assets/model/" + cfg["tep_mo_hinh"]
        sha_ok = tfl in names and hashlib.sha256(z.read(tfl)).hexdigest() == cfg["tep_sha256"]
    res = {
        "apk": str(apk), "dung_luong_byte": apk.stat().st_size,
        "quyen": [l.split("'")[1] for l in perms.splitlines() if "uses-permission" in l and "'" in l],
        "co_internet": "android.permission.INTERNET" in perms,
        "abi": sorted({n.split("/")[1] for n in names if n.startswith("lib/")}),
        "libapp_so": so,
        "chuoi_debug_con": [s for s in CHI_DEBUG if has(blob, s)],
        "chuoi_phai_co_thieu": [s for s in PHAI_CO if not has(blob, s)],
        "model_sha_khop": sha_ok,
        "co_csdl": "assets/flutter_assets/assets/db/nutrition.sqlite" in names,
        "phong_chu": sorted(n.rsplit("/", 1)[1] for n in names if n.startswith("assets/flutter_assets/assets/fonts/")),
    }
    res["dat"] = (not res["co_internet"] and not res["chuoi_debug_con"] and not res["chuoi_phai_co_thieu"]
                  and res["model_sha_khop"] and res["co_csdl"] and bool(so) and len(res["phong_chu"]) == 6)
    print(json.dumps(res, ensure_ascii=False, indent=1))
    print("aapt2 dump permissions:\n" + perms)
    return 0 if res["dat"] else 1


if __name__ == "__main__":
    sys.exit(main())
