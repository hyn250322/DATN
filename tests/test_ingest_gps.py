"""ingest_own.process: bản sạch là JPEG, không còn GPS, kể cả khi ảnh gốc là PNG có GPS hoặc JPEG có GPS."""
import sys
from pathlib import Path

from PIL import ExifTags, Image

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))
from ingest_own import process  # noqa: E402


def anh_co_gps(path, fmt):
    ex = Image.Exif()
    ex[ExifTags.Base.Make] = "Hang"
    ex[0x8825] = {1: "N", 2: (10.0, 45.0, 12.34)}
    Image.new("RGB", (400, 300), (10, 200, 30)).save(path, fmt, exif=ex)
    with Image.open(path) as im:
        assert dict(im.getexif().get_ifd(0x8825)), "ảnh thử phải có GPS"


def test_png_va_jpeg_co_gps_ra_jpeg_sach(tmp_path):
    for fmt, ext in [("PNG", "png"), ("JPEG", "jpg")]:
        src, dst = tmp_path / f"a.{ext}", tmp_path / f"sach_{ext}.jpg"
        anh_co_gps(src, fmt)
        info = process(src, dst, min_side=100)
        assert info["trang_thai"] == "ok", info
        with Image.open(dst) as im:
            assert im.format == "JPEG"
            assert not dict(im.getexif().get_ifd(0x8825)), f"{fmt}: còn GPS"
            assert im.getexif().get(ExifTags.Base.Make) == "Hang"  # giữ hãng máy
