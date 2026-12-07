"""Phần B: đẩy / theo dõi / tải kết quả kernel Kaggle cho các run so sánh (kaggle/compare_b.ipynb).

- Mỗi run một kernel riêng (Private, GPU T4, Internet bật để tải trọng số pretrained), nguồn dữ liệu: gói mã datn-code
  của người dùng + 5 bộ ảnh train/val (theo data_meta/data_roots_kaggle.json). KHÔNG có ảnh dev_ext/test_ext.
- Tên tài khoản lấy từ `kaggle datasets list --mine --csv` (không đọc kaggle.json), chỉ giữ trong bộ nhớ; mọi dòng in ra
  thay tên tài khoản bằng <user>. kernel-metadata.json chỉ tạo trong thư mục tạm, xóa ngay sau khi đẩy.
- GPU: machine_shape "NvidiaTeslaT4" + --accelerator NvidiaTeslaT4 (docs/kernels_metadata.md, docs/kernels.md của
  kaggle-cli, đọc 2026-12-07).

Dùng:
  python -I src/kaggle_kernel.py push cmp-effl0      # đẩy (tạo phiên bản mới, chạy ngay)
  python -I src/kaggle_kernel.py status cmp-effl0
  python -I src/kaggle_kernel.py output cmp-effl0    # tải output + log vào runs/_kaggle_out/<run>/v<lần>/
"""
import argparse
import csv
import io
import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
NB = ROOT / "kaggle/compare_b.ipynb"
RUNS = ("cmp-effl0", "cmp-mnv3s")
_OWNER = None


def owner():
    global _OWNER
    if _OWNER is None:
        out = subprocess.run(["kaggle", "datasets", "list", "--mine", "--csv"], capture_output=True, text=True,
                             encoding="utf-8", errors="replace").stdout
        refs = [r["ref"] for r in csv.DictReader(io.StringIO(out[out.index("ref,"):])) if r["ref"].endswith("/datn-code")]
        assert len(refs) == 1, "không tìm thấy dataset datn-code của tài khoản"
        _OWNER = refs[0].split("/")[0]
    return _OWNER


def an(s):
    """Che tên tài khoản trong chuỗi in ra."""
    return s.replace(owner(), "<user>") if _OWNER else s


def kaggle(*args):
    env = {**os.environ, "PYTHONUTF8": "1"}  # log kernel có tiếng Việt; mặc định cp1252 làm hỏng file log
    p = subprocess.run(["kaggle", *args], capture_output=True, text=True, encoding="utf-8", errors="replace", env=env)
    txt = "\n".join(l for l in (p.stdout + p.stderr).splitlines() if "outdated `kaggle` version" not in l)
    print(an(txt))
    return p.returncode, txt


def slug(run):
    return f"datn-b-{run}"


def nguon_anh():
    roots = json.loads((ROOT / "data_meta/data_roots_kaggle.json").read_text(encoding="utf-8"))
    return [v["prefix"].split("/")[-1].replace("__", "/") for k, v in roots.items() if not k.startswith("_")]


def push(run):
    nb = json.loads(NB.read_text(encoding="utf-8"))
    c0 = "".join(nb["cells"][0]["source"])
    assert 'RUN_NAME = "cmp-effl0"' in c0
    nb["cells"][0]["source"] = c0.replace('RUN_NAME = "cmp-effl0"', f'RUN_NAME = "{run}"').splitlines(keepends=True)
    meta = {
        "id": f"{owner()}/{slug(run)}", "title": slug(run), "code_file": "compare_b.ipynb", "language": "python",
        "kernel_type": "notebook", "is_private": "true", "enable_gpu": "true", "enable_internet": "true",
        "machine_shape": "NvidiaTeslaT4",
        "dataset_sources": [f"{owner()}/datn-code"] + nguon_anh(),
        "competition_sources": [], "kernel_sources": [], "model_sources": [],
    }
    d = Path(tempfile.mkdtemp(prefix="kpush_"))
    try:
        (d / "compare_b.ipynb").write_text(json.dumps(nb, ensure_ascii=False, indent=1), encoding="utf-8")
        (d / "kernel-metadata.json").write_text(json.dumps(meta, indent=1), encoding="utf-8")
        print("nguồn dữ liệu:", [an(x) for x in meta["dataset_sources"]])
        rc, _ = kaggle("kernels", "push", "-p", str(d), "--accelerator", "NvidiaTeslaT4")
    finally:
        shutil.rmtree(d, ignore_errors=True)
    return rc


def status(run):
    return kaggle("kernels", "status", f"{owner()}/{slug(run)}")


def output(run, lan):
    dst = ROOT / "runs/_kaggle_out" / run / f"v{lan}"
    dst.mkdir(parents=True, exist_ok=True)
    rc, _ = kaggle("kernels", "output", f"{owner()}/{slug(run)}", "-p", str(dst), "-o")
    for f in sorted(dst.rglob("*")):
        if f.is_file():
            print(" ", f.relative_to(ROOT), f.stat().st_size)
    return rc


def main(argv=None):
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("lenh", choices=["push", "status", "output"])
    ap.add_argument("run", choices=RUNS)
    ap.add_argument("--lan", type=int, default=1, help="lần chạy (thư mục tải về v<lan>)")
    a = ap.parse_args(argv)
    if a.lenh == "push":
        sys.exit(push(a.run))
    if a.lenh == "status":
        sys.exit(status(a.run)[0])
    sys.exit(output(a.run, a.lan))


if __name__ == "__main__":
    main()
