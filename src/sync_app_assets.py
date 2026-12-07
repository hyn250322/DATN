"""Chép model, config, nhãn, CSDL dinh dưỡng vào app/assets và kiểm tra sha256 của model theo model_config.json."""
import argparse
import hashlib
import json
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def sha256(path):
    h = hashlib.sha256()
    with Path(path).open("rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def kiem_nguong(cfg, thresholds_path):
    """T và t_cao/t_thap app dùng (model_config.json) phải đúng bằng data_meta/thresholds.json (nguồn chốt). Có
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
        raise SystemExit("model_config.json lệch thresholds.json: " + "; ".join(lech))


def sync(root=ROOT, allow_missing_model=False):
    """Trả về danh sách tệp đã chép. Thiếu model hoặc sai sha thì SystemExit, không chép gì."""
    root = Path(root)
    model_dir, db_dir = root / "app/assets/model", root / "app/assets/db"
    cfg = json.loads((root / "model/model_config.json").read_text(encoding="utf-8"))
    tep = cfg.get("tep_mo_hinh")
    if tep:
        src = root / "model" / tep
        if not src.exists():
            raise SystemExit(f"thiếu {src}")
        got = sha256(src)
        if got != cfg.get("tep_sha256"):
            raise SystemExit(f"sha256 của {tep} là {got}, config ghi {cfg.get('tep_sha256')}")
    elif not allow_missing_model:
        raise SystemExit("model_config.json chưa có tep_mo_hinh: chưa giải nén ket_qua_export.zip?")
    kiem_nguong(cfg, root / "data_meta/thresholds.json")
    model_dir.mkdir(parents=True, exist_ok=True)
    db_dir.mkdir(parents=True, exist_ok=True)
    pairs = [(root / "model/model_config.json", model_dir), (root / "model/labels.csv", model_dir),
             (root / "data_meta/nutrition.sqlite", db_dir)]
    if tep:
        pairs.append((root / "model" / tep, model_dir))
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
