"""check_app_export: zip đúng cấu trúc ingest_own thì đạt; sai thư mục dạng ảnh, thiếu cột, còn GPS thì báo lỗi."""
import io
import sys
import zipfile
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))
from check_app_export import COT, check  # noqa: E402


def jpg(gps=False):
    b = io.BytesIO()
    im = Image.new("RGB", (8, 8), (200, 10, 10))
    ex = Image.Exif()
    if gps:
        ex[0x8825] = {1: "N", 2: (10.0, 45.0, 12.34)}
    im.save(b, "JPEG", exif=ex)
    return b.getvalue()


def make(tmp_path, rows, files, cols=COT):
    p = tmp_path / "x.zip"
    with zipfile.ZipFile(p, "w") as z:
        for name, data in files.items():
            z.writestr(name, data)
        csv = ",".join(cols) + "\r\n" + "".join(",".join(r) + "\r\n" for r in rows)
        z.writestr("thu_thap_app.csv", b"\xef\xbb\xbf" + csv.encode("utf-8"))
    return p


ROW_IN = ["APP-1", "8", "", "nguyen_qua", "2026-11-12_cho-a", "2026-11-12T09:00:00", "8:0.990000", "0.990000", "1", "v",
          "jpeg", "2026-11-12T08:59:58"]
ROW_OOS = ["APP-2", "oos", "cái cốc", "khac", "2026-11-12_cho-a", "2026-11-12T09:00:01", "8:0.300000", "0.300000", "1", "v",
           "jpeg", ""]


def test_ok(tmp_path):
    p = make(tmp_path, [ROW_IN, ROW_OOS], {
        "trong_pham_vi/8/2026-11-12_cho-a/nguyen_qua/APP-1.jpg": jpg(),
        "ngoai_pham_vi/2026-11-12_cho-a/cái cốc/APP-2.jpg": jpg(),
    })
    err, n = check(p)
    assert (err, n) == ([], 2)


def test_wrong_layout_and_gps_reported(tmp_path):
    p = make(tmp_path, [ROW_IN], {"trong_pham_vi/8/2026-11-12_cho-a/APP-1.jpg": jpg(gps=True)})
    err, _ = check(p)
    assert any("dang_anh" in e for e in err) and any("GPS" in e for e in err)


def test_wrong_format_reported(tmp_path):
    p = make(tmp_path, [ROW_IN[:-2] + ["png", ""]], {"trong_pham_vi/8/2026-11-12_cho-a/nguyen_qua/APP-1.jpg": jpg()})
    err, _ = check(p)
    assert any("dinh_dang" in e for e in err)


def test_wrong_columns(tmp_path):
    p = make(tmp_path, [ROW_IN[:-1]], {"trong_pham_vi/8/2026-11-12_cho-a/nguyen_qua/APP-1.jpg": jpg()}, cols=COT[:-1])
    err, _ = check(p)
    assert any("cột CSV" in e for e in err)
