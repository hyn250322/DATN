"""Sinh dữ liệu chuẩn cho test so tensor Dart-Python (app/test/preprocess_golden_test.dart).

Ảnh tổng hợp, không dùng ảnh thật. Tensor chuẩn tính bằng build_preprocess (cùng biến đổi lúc huấn luyện).
Ra app/test/golden/ (gitignore): <ten>.<png|jpg>, <ten>.f32, manifest.json.
"""
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageOps

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))
from model_contract import build_preprocess, load_config  # noqa: E402

OUT = ROOT / "app/test/golden"
SEED = 42


def scene(rng, w, h):
    """Gradient + khối màu + nhiễu: có cả vùng trơn, cạnh sắc và tần số cao."""
    yy, xx = np.mgrid[0:h, 0:w]
    a = np.stack([255 * xx / max(w - 1, 1), 255 * yy / max(h - 1, 1), 127 + 127 * np.sin((xx + yy) / 9)], -1)
    for _ in range(12):
        x0, y0 = rng.integers(0, w), rng.integers(0, h)
        a[y0:y0 + rng.integers(4, max(5, h // 3)), x0:x0 + rng.integers(4, max(5, w // 3))] = rng.integers(0, 256, 3)
    a = a + rng.normal(0, 18, a.shape)
    return np.clip(a, 0, 255).astype(np.uint8)


def fixtures(rng):
    yield "ngang_640x480", Image.fromarray(scene(rng, 640, 480)), "png", {}
    yield "doc_300x1000", Image.fromarray(scene(rng, 300, 1000)), "png", {}
    yield "vuong_256x256", Image.fromarray(scene(rng, 256, 256)), "png", {}   # không cần resize
    yield "phong_to_100x80", Image.fromarray(scene(rng, 100, 80)), "png", {}
    yield "le_crop_1001x777", Image.fromarray(scene(rng, 1001, 777)), "png", {}  # lệch crop lẻ
    yield "lon_4000x3000", Image.fromarray(scene(rng, 4000, 3000)), "png", {}  # cỡ ảnh điện thoại
    rgba = np.dstack([scene(rng, 500, 400), rng.integers(0, 256, (400, 500), dtype=np.uint8)])
    yield "rgba_500x400", Image.fromarray(rgba, "RGBA"), "png", {}
    yield "xam_500x400", Image.fromarray(scene(rng, 500, 400)).convert("L"), "png", {}
    yield "bang_mau_500x400", Image.fromarray(scene(rng, 500, 400)).convert("P", palette=Image.ADAPTIVE), "png", {}
    yield "jpeg_640x480", Image.fromarray(scene(rng, 640, 480)), "jpg", {"quality": 90}
    for o in (3, 6, 8):
        ex = Image.Exif()
        ex[0x0112] = o
        yield f"jpeg_exif{o}_640x480", Image.fromarray(scene(rng, 640, 480)), "jpg", {"quality": 90, "exif": ex}


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    OUT.mkdir(parents=True, exist_ok=True)
    tf = build_preprocess(load_config())
    rng = np.random.default_rng(SEED)
    man = []
    for name, im, ext, kw in fixtures(rng):
        p = OUT / f"{name}.{ext}"
        im.save(p, **kw)
        with Image.open(p) as f:  # đọc lại tệp đúng như app: xoay EXIF rồi đổi RGB như data_common.ImageRows
            f = ImageOps.exif_transpose(f)
            f = f.convert("RGBA").convert("RGB") if f.mode in ("P", "LA") else f.convert("RGB")
            t = tf(f).numpy().astype("<f4")
        (OUT / f"{name}.f32").write_bytes(t.tobytes())
        man.append({"ten": name, "tep": p.name, "lossless": ext == "png", "shape": list(t.shape)})
        print(name, im.size, im.mode, "->", t.shape)
    (OUT / "manifest.json").write_text(json.dumps(man, ensure_ascii=False, indent=1), encoding="utf-8")


if __name__ == "__main__":
    main()
