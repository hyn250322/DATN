"""Chép model, config, nhãn, CSDL dinh dưỡng vào app/assets và kiểm tra sha256 của model theo model_config.json."""
import argparse
import hashlib
import json
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
# Model dùng trong app. 2026-12-09 (app 1.2.0): v3 (docs/freeze_v3.md; quy tắc chọn chốt trước, docs/v3_log.md mục 4).
# v2 (app 1.1.0): APP_MODEL_DIR = "model_v2", APP_THRESHOLDS = "data_meta/thresholds_v2.json" (docs/freeze_v2.md).
# v1: APP_MODEL_DIR = "model", APP_THRESHOLDS = "data_meta/thresholds.json" (docs/freeze.md).
APP_MODEL_DIR = "model_v3"
APP_THRESHOLDS = "data_meta/thresholds_v3.json"


def sha256(path):
    h = hashlib.sha256()
    with Path(path).open("rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def kiem_nguong(cfg, thresholds_path):
    """T và t_cao/t_thap app dùng (model_config.json) phải đúng bằng tệp ngưỡng chốt của model (APP_THRESHOLDS). Có
    che_do_3_muc trong thresholds thì config phải có. Lệch thì SystemExit, không chép gì."""
    p = Path(thresholds_path)
    if not p.exists():
        return
    th = json.loads(p.read_text(encoding="utf-8"))
    lech = []
    if cfg.get("nhiet_do_T") != th.get("temperature"):
        lech.append(f"nhiet_do_T {cfg.get('nhiet_do_T')} != temperature {th.get('temperature')}")
    if "che_do_3_muc" in th:
        for k in ("t_cao", "t_thap"):
            a, b = (cfg.get("che_do_3_muc") or {}).get(k), th["che_do_3_muc"].get(k)
            if a != b:
                lech.append(f"che_do_3_muc.{k} {a} != {b}")
    if lech:
        raise SystemExit(f"model_config.json lệch {p.name}: " + "; ".join(lech))


def sync(root=ROOT, allow_missing_model=False, src_dir=APP_MODEL_DIR, thresholds=APP_THRESHOLDS):
    """Trả về danh sách tệp đã chép. Thiếu model hoặc sai sha thì SystemExit, không chép gì."""
    root = Path(root)
    model_dir, db_dir = root / "app/assets/model", root / "app/assets/db"
    src_d = root / src_dir
    cfg = json.loads((src_d / "model_config.json").read_text(encoding="utf-8"))
    tep = cfg.get("tep_mo_hinh")
    if tep:
        src = src_d / tep
        if not src.exists():
            raise SystemExit(f"thiếu {src}")
        got = sha256(src)
        if got != cfg.get("tep_sha256"):
            raise SystemExit(f"sha256 của {tep} là {got}, config ghi {cfg.get('tep_sha256')}")
    elif not allow_missing_model:
        raise SystemExit("model_config.json chưa có tep_mo_hinh: chưa giải nén ket_qua_export.zip?")
    kiem_nguong(cfg, root / thresholds)
    model_dir.mkdir(parents=True, exist_ok=True)
    db_dir.mkdir(parents=True, exist_ok=True)
    pairs = [(src_d / "model_config.json", model_dir), (src_d / "labels.csv", model_dir),
             (root / "data_meta/nutrition.sqlite", db_dir)]
    if tep:
        pairs.append((src_d / tep, model_dir))
        for old in model_dir.glob("*.tflite"):  # chỉ giữ đúng model trong config
            if old.name != tep:
                old.unlink()
    done = []
    for s, d in pairs:
        shutil.copy2(s, d / s.name)
        done.append((d / s.name).relative_to(root).as_posix())
    return done


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--allow_missing_model", action="store_true", help="chép config và CSDL khi chưa có .tflite")
    args = ap.parse_args(argv)
    for f in sync(allow_missing_model=args.allow_missing_model):
        print("đã chép", f)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
