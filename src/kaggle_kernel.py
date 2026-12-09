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
RUNS = ("cmp-effl0", "cmp-mnv3s", "b1-aug-manh", "b2-aug-manh-khac", "export-b1", "v2-aug-manh-bo-sung", "export-v2",
        "v3-aug-manh-bo-sung", "export-v3")
V2_DATASET = "datn-v2-extra"  # ảnh train bổ sung v2 (Wikimedia + iNaturalist), Private
V3_DATASET = "datn-v3-extra"  # ảnh train bổ sung v3 (Wikimedia + iNaturalist + Openverse/Flickr), Private
# export-b1: kaggle/export_b1.ipynb, CPU, nguồn = datn-code + output kernel datn-b-b1-aug-manh (best.pt); KHÔNG có ảnh.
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


EXPORTS = {"export-b1": ("export_b1.ipynb", "b1-aug-manh"),
           "export-v2": ("export_v2.ipynb", "v2-aug-manh-bo-sung"),
           "export-v3": ("export_v3.ipynb", "v3-aug-manh-bo-sung")}  # v2: cấu hình model_v2/, không đụng model/ của v1


def push_export(run="export-b1"):
    nb, nguon = EXPORTS[run]
    meta = {"id": f"{owner()}/{slug(run)}", "title": slug(run), "code_file": nb,
            "language": "python", "kernel_type": "notebook", "is_private": "true", "enable_gpu": "false",
            "enable_internet": "true", "dataset_sources": [f"{owner()}/datn-code"], "competition_sources": [],
            "kernel_sources": [f"{owner()}/{slug(nguon)}"], "model_sources": []}
    d = Path(tempfile.mkdtemp(prefix="kpush_"))
    try:
        shutil.copy2(ROOT / "kaggle" / nb, d / nb)
        (d / "kernel-metadata.json").write_text(json.dumps(meta, indent=1), encoding="utf-8")
        print("nguồn:", [an(x) for x in meta["dataset_sources"] + meta["kernel_sources"]])
        rc, _ = kaggle("kernels", "push", "-p", str(d))
    finally:
        shutil.rmtree(d, ignore_errors=True)
    return rc


def push(run, acc="NvidiaTeslaT4"):
    if run in EXPORTS:
        return push_export(run)
    nb = json.loads(NB.read_text(encoding="utf-8"))
    c0 = "".join(nb["cells"][0]["source"])
    assert 'RUN_NAME = "cmp-effl0"' in c0
    nb["cells"][0]["source"] = c0.replace('RUN_NAME = "cmp-effl0"', f'RUN_NAME = "{run}"').splitlines(keepends=True)
    meta = {
        "id": f"{owner()}/{slug(run)}", "title": slug(run), "code_file": "compare_b.ipynb", "language": "python",
        "kernel_type": "notebook", "is_private": "true", "enable_gpu": "true", "enable_internet": "true",
        "machine_shape": acc,
        "dataset_sources": [f"{owner()}/datn-code"] + nguon_anh()
        + ([f"{owner()}/{V2_DATASET}"] if run.startswith(("v2-", "v3-")) else [])
        + ([f"{owner()}/{V3_DATASET}"] if run.startswith("v3-") else []),
        "competition_sources": [], "kernel_sources": [], "model_sources": [],
    }
    d = Path(tempfile.mkdtemp(prefix="kpush_"))
    try:
        (d / "compare_b.ipynb").write_text(json.dumps(nb, ensure_ascii=False, indent=1), encoding="utf-8")
        (d / "kernel-metadata.json").write_text(json.dumps(meta, indent=1), encoding="utf-8")
        print("nguồn dữ liệu:", [an(x) for x in meta["dataset_sources"]])
        rc, _ = kaggle("kernels", "push", "-p", str(d), "--accelerator", acc)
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


def upload_code(msg):
    """Tạo gói mã (make_kaggle_package.py, không ảnh/token) và đẩy phiên bản mới của dataset datn-code của người dùng.
    Metadata dataset tải từ Kaggle (kaggle datasets metadata) để không đổi tiêu đề/giấy phép; thư mục tạm xóa sau đó.
    Kiểm tra lại bằng `kaggle datasets files` (kích thước src/train.py, data_meta/khac_train.csv)."""
    r = subprocess.run([sys.executable, "-I", "-X", "utf8", str(ROOT / "src/make_kaggle_package.py")],
                       capture_output=True, text=True, encoding="utf-8", errors="replace")
    print(r.stdout.splitlines()[-1] if r.stdout else r.stderr)
    if r.returncode:
        return r.returncode
    d = Path(tempfile.mkdtemp(prefix="kcode_"))
    try:
        pkg = d / "pkg"
        shutil.copytree(ROOT / "kaggle_upload", pkg)
        rc, _ = kaggle("datasets", "metadata", f"{owner()}/datn-code", "-p", str(pkg))
        mf = pkg / "dataset-metadata.json"
        if rc or not mf.exists():
            return rc or 1
        info = json.loads(mf.read_text(encoding="utf-8"))["info"]  # dạng tải về: {"info": {ownerUser, datasetSlug, ...}}
        mf.write_text(json.dumps({"id": f"{info['ownerUser']}/{info['datasetSlug']}", "title": info["title"],
                                  "licenses": info["licenses"]}, ensure_ascii=False), encoding="utf-8")
        rc, _ = kaggle("datasets", "version", "-p", str(pkg), "-m", msg, "-r", "zip")
    finally:
        shutil.rmtree(d, ignore_errors=True)
    return rc


def upload_v2(msg, tao=False):
    """Đẩy dataset Private datn-v2-extra: CHỈ ảnh trang_thai = ok trong data_meta/v2_train_extra.csv (thư mục
    wikimedia/, inaturalist/), kèm v2_train_extra.csv. Không có ảnh test/dev. Thư mục tạm xóa sau đó."""
    with (ROOT / "data_meta/v2_train_extra.csv").open(encoding="utf-8-sig") as f:
        rows = [r for r in csv.DictReader(f) if r["trang_thai"] == "ok"]
    d = Path(tempfile.mkdtemp(prefix="kv2_"))
    try:
        pkg = d / "pkg"
        for r in rows:
            assert r["duong_dan"].startswith("data/raw/v2_extra/")
            dst = pkg / r["duong_dan"][len("data/raw/v2_extra/"):]
            dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(ROOT / r["duong_dan"], dst)
        shutil.copy2(ROOT / "data_meta/v2_train_extra.csv", pkg / "v2_train_extra.csv")
        (pkg / "dataset-metadata.json").write_text(json.dumps({"id": f"{owner()}/{V2_DATASET}", "title": V2_DATASET,
                                                               "licenses": [{"name": "other"}]}), encoding="utf-8")
        print(f"{len(rows)} ảnh")
        if tao:
            rc, _ = kaggle("datasets", "create", "-p", str(pkg), "-r", "zip")
        else:
            rc, _ = kaggle("datasets", "version", "-p", str(pkg), "-m", msg, "-r", "zip")
    finally:
        shutil.rmtree(d, ignore_errors=True)
    return rc


def upload_v3(msg, tao=False):
    """Đẩy dataset Private datn-v3-extra: CHỈ ảnh trang_thai = ok trong data_meta/v3_train_extra.csv (thư mục
    wikimedia/, inaturalist/, openverse/), kèm v3_train_extra.csv. Không có ảnh test/dev. Thư mục tạm xóa sau đó."""
    with (ROOT / "data_meta/v3_train_extra.csv").open(encoding="utf-8-sig") as f:
        rows = [r for r in csv.DictReader(f) if r["trang_thai"] == "ok"]
    d = Path(tempfile.mkdtemp(prefix="kv3_"))
    try:
        pkg = d / "pkg"
        for r in rows:
            assert r["duong_dan"].startswith("data/raw/v3_extra/")
            dst = pkg / r["duong_dan"][len("data/raw/v3_extra/"):]
            dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(ROOT / r["duong_dan"], dst)
        shutil.copy2(ROOT / "data_meta/v3_train_extra.csv", pkg / "v3_train_extra.csv")
        (pkg / "dataset-metadata.json").write_text(json.dumps({"id": f"{owner()}/{V3_DATASET}", "title": V3_DATASET,
                                                               "licenses": [{"name": "other"}]}), encoding="utf-8")
        print(f"{len(rows)} ảnh")
        if tao:
            rc, _ = kaggle("datasets", "create", "-p", str(pkg), "-r", "zip")
        else:
            rc, _ = kaggle("datasets", "version", "-p", str(pkg), "-m", msg, "-r", "zip")
    finally:
        shutil.rmtree(d, ignore_errors=True)
    return rc


def code_files():
    return kaggle("datasets", "files", f"{owner()}/datn-code", "--page-size", "100")


def main(argv=None):
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("lenh", choices=["push", "status", "output", "code", "code_files", "v2_tao", "v2_cap_nhat",
                                     "v3_tao", "v3_cap_nhat"])
    ap.add_argument("run", nargs="?", choices=RUNS)
    ap.add_argument("--accelerator", default="NvidiaTeslaT4",
                    help="NvidiaTeslaT4 (= T4 ×2 theo docs kaggle-cli) | NvidiaTeslaP100 (docstring kagglesdk 2.2.4)")
    ap.add_argument("-m", "--message", default="cập nhật mã", help="ghi chú phiên bản (lệnh code)")
    ap.add_argument("--lan", type=int, default=1, help="lần chạy (thư mục tải về v<lan>)")
    a = ap.parse_args(argv)
    if a.lenh == "code":
        sys.exit(upload_code(a.message))
    if a.lenh == "code_files":
        sys.exit(code_files()[0])
    if a.lenh in ("v2_tao", "v2_cap_nhat"):
        sys.exit(upload_v2(a.message, tao=a.lenh == "v2_tao"))
    if a.lenh in ("v3_tao", "v3_cap_nhat"):
        sys.exit(upload_v3(a.message, tao=a.lenh == "v3_tao"))
    if a.run is None:
        ap.error("cần tên run")
    if a.lenh == "push":
        sys.exit(push(a.run, a.accelerator))
    if a.lenh == "status":
        sys.exit(status(a.run)[0])
    sys.exit(output(a.run, a.lan))


if __name__ == "__main__":
    main()
