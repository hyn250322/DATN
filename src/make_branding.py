"""NutriLens: tạo foreground adaptive icon từ app/assets/branding/icon.png (KHÔNG sửa ảnh gốc).

icon.png thu còn --scale (mặc định 0,62; người dùng chọn 2026-12-08) cạnh canvas, đặt giữa canvas 1024×1024 nền trong suốt
-> app/assets/branding/icon_foreground.png. flutter_launcher_icons dùng tệp này với adaptive_icon_foreground_inset: 0
(mặc định plugin thêm 16% nữa). Kiểm tra mặt nạ tròn: lớp adaptive 108 dp, mặt nạ tròn bán kính 36 dp (1/3 cạnh),
vùng an toàn bán kính 33 dp; in khoảng cách xa nhất của pixel cam (khung quét) tới tâm.
Cũng ghi logo_720.png (đóng gói trong app) và res/drawable-xxhdpi/splash_logo.png (600 px) từ logo.png.
Chạy: python -I src/make_branding.py [--scale 0.62]
"""
import argparse
import sys
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "app/assets/branding/icon.png"
OUT = ROOT / "app/assets/branding/icon_foreground.png"
LOGO = ROOT / "app/assets/branding/logo.png"
LOGO_APP = ROOT / "app/assets/branding/logo_720.png"  # bản thu nhỏ đóng gói trong app (giải mã nhanh ở màn khởi động)
SPLASH = ROOT / "app/android/app/src/main/res/drawable-xxhdpi/splash_logo.png"  # 600 px xxhdpi = 200 dp (Android ≤ 11)


def kiem_tra_cam(fg):
    a = np.asarray(fg).astype(int)
    cam = (a[..., 3] > 0) & (a[..., 0] > 200) & (a[..., 1] > 90) & (a[..., 1] < 170) & (a[..., 2] < 100)
    ys, xs = np.nonzero(cam)
    c = (fg.width - 1) / 2
    r = np.sqrt((xs - c) ** 2 + (ys - c) ** 2) / fg.width * 108
    return {"pixel_cam": int(cam.sum()), "ban_kinh_xa_nhat_dp": float(r.max()),
            "ngoai_mat_na_36dp": float((r > 36).mean()), "ngoai_vung_an_toan_33dp": float((r > 33).mean())}


def main(argv=None):
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--scale", type=float, default=0.62)
    a = ap.parse_args(argv)
    icon = Image.open(SRC).convert("RGBA")
    n = 1024
    k = round(n * a.scale)
    fg = Image.new("RGBA", (n, n), (0, 0, 0, 0))
    fg.paste(icon.resize((k, k), Image.LANCZOS), ((n - k) // 2, (n - k) // 2))
    fg.save(OUT)
    logo = Image.open(LOGO).convert("RGB")
    logo.resize((720, 720), Image.LANCZOS).save(LOGO_APP, optimize=True)
    logo.resize((600, 600), Image.LANCZOS).save(SPLASH, optimize=True)
    print(f"ghi {LOGO_APP.name} 720 px, {SPLASH.name} 600 px (từ logo.png, ảnh gốc giữ nguyên)")
    print(f"ghi {OUT} ({n}×{n}, icon {k}px = {a.scale:.0%})", kiem_tra_cam(fg))


if __name__ == "__main__":
    main()
