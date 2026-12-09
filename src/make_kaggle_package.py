"""Tạo gói tải lên Kaggle: kaggle_upload/ + kaggle_upload.zip (chỉ mã + metadata, KHÔNG có ảnh, token, CLAUDE.md).

Chỉ chép các file trong danh sách cho phép; dừng nếu thấy tên file bị cấm.
Chạy: python -I src/make_kaggle_package.py
"""
import shutil
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "kaggle_upload"
ZIP = ROOT / "kaggle_upload.zip"
DATA_META = ["images_metadata.csv", "classes.csv", "class_weights.csv", "out_of_scope.csv",
             "data_roots_kaggle.json", "train_config.json", "val_audit.csv",
             "khac_train.csv", "v2_train_extra.csv", "v3_train_tong.csv"]
FORBIDDEN_NAMES = {"kaggle.json", "claude.md", ".env"}
FORBIDDEN_PARTS = {".kaggle", "raw"}
FORBIDDEN_SUBSTR = ("credentials", "token", "secret")


def forbidden(path):
    parts = [x.lower() for x in Path(path).parts]
    name = parts[-1]
    return (name in FORBIDDEN_NAMES or any(x in FORBIDDEN_PARTS for x in parts)
            or any(b in name for b in FORBIDDEN_SUBSTR))


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    if OUT.exists():
        shutil.rmtree(OUT)
    (OUT / "src").mkdir(parents=True)
    (OUT / "data_meta").mkdir()
    (OUT / "model").mkdir()
    (OUT / "model_v2").mkdir()
    (OUT / "model_v3").mkdir()
    files = [(p, OUT / "src" / p.name) for p in sorted((ROOT / "src").glob("*.py"))]
    files += [(ROOT / "data_meta" / n, OUT / "data_meta" / n) for n in DATA_META]
    files += [(ROOT / "model" / n, OUT / "model" / n) for n in ("model_config.json", "labels.csv")]
    files += [(ROOT / "model_v2" / n, OUT / "model_v2" / n) for n in ("model_config.json", "labels.csv")]  # v2
    files += [(ROOT / "model_v3" / n, OUT / "model_v3" / n) for n in ("model_config.json", "labels.csv")
              if (ROOT / "model_v3" / n).exists()]  # v3 (có sau khi train)
    files += [(ROOT / "requirements.txt", OUT / "requirements.txt")]
    for src, dst in files:
        if forbidden(src.relative_to(ROOT)):
            raise SystemExit(f"tên file bị cấm: {src}")
        shutil.copy2(src, dst)
    if ZIP.exists():
        ZIP.unlink()
    with zipfile.ZipFile(ZIP, "w", zipfile.ZIP_DEFLATED) as z:
        for p in sorted(OUT.rglob("*")):
            if p.is_file():
                z.write(p, p.relative_to(OUT).as_posix())
    with zipfile.ZipFile(ZIP) as z:
        names = z.namelist()
    bad = [n for n in names if forbidden(n) or n.startswith("data/")]
    if bad:
        raise SystemExit(f"zip chứa file bị cấm: {bad}")
    for n in names:
        print(n)
    print(f"{ZIP.name}: {len(names)} file, {ZIP.stat().st_size / 1e6:.1f} MB")


if __name__ == "__main__":
    main()
