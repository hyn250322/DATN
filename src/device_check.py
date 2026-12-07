"""Kiểm tra app trên điện thoại thật qua adb: nạp model, logits so với Python, độ trễ, SQLite.

Bước:
  prepare  sinh đầu vào vào runs/<run>/device_check/input/: 2 tensor chuẩn (toàn 0, ngẫu nhiên seed 42), 1 ảnh PNG tổng hợp
           (vừa ảnh vừa tensor Python), n ảnh val_sạch (seed 42; ảnh gốc + tensor Python), và --n_dev_ext ảnh dev_ext mỗi
           mức 3 mức (chọn theo mức Python trên cache logits, seed 42). Logits tham chiếu từ best.pt (PyTorch). Câu SQL và
           kết quả tham chiếu từ app/assets/db/nutrition.sqlite. Không dùng test_ext.
  device   build APK debug của app/tool/device_check.dart, cài, đẩy đầu vào (adb push + run-as cp vào files/ của app),
           chạy, chờ logcat, kéo kết quả về (run-as cat). run-as chỉ dùng được với APK debug.
  compare  so và ghi docs/device_check_report.md + runs/<run>/device_check/result.json.
Không có tham số: chạy cả ba.
"""
import argparse
import hashlib
import json
import os
import shutil
import sqlite3
import subprocess
import sys
import time
import unicodedata
from pathlib import Path

import numpy as np
import torch
from PIL import Image, ImageOps

sys.path.insert(0, str(Path(__file__).resolve().parent))
from data_common import resolve_path  # noqa: E402
from infer_common import load_model, resolve_roots  # noqa: E402
from model_contract import ROOT, build_preprocess, load_config  # noqa: E402
from verify_export import pick_rows  # noqa: E402
from eval_dev_ext import EXT_ROOTS, dev_rows  # noqa: E402

PKG = "com.datn.rau_cu_qua"
TMP = "/data/local/tmp/device_check"  # adb push vào đây
REMOTE, REMOTE_OUT = "files/device_check", "files/device_check_out"  # tương đối với thư mục app khi run-as
DB = ROOT / "app/assets/db/nutrition.sqlite"
SQL = [
    {"ten": "dem_lop", "sql": "SELECT count(*) AS n, count(ten_goi_khac) AS n_ten_khac FROM lop", "args": []},
    {"ten": "lop_9_10", "sql": "SELECT * FROM lop WHERE class_id IN (?, ?) ORDER BY class_id", "args": ["9", "10"]},
    {"ten": "chat_lop_9", "sql": "SELECT * FROM chat_dinh_duong WHERE class_id = ? ORDER BY rowid", "args": ["9"]},
    {"ten": "giau_vit_c", "sql": "SELECT class_id, gia_tri FROM chat_dinh_duong WHERE chat = ? AND gia_tri IS NOT NULL "
                                 "ORDER BY gia_tri DESC, class_id LIMIT 5", "args": ["vit_c"]},
    {"ten": "khuyen_nghi", "sql": "SELECT * FROM khuyen_nghi_tham_chieu", "args": []},
    {"ten": "thong_tin", "sql": "SELECT * FROM thong_tin ORDER BY khoa", "args": []},
]
TIM = ["bông cải", "bong cai", "súp lơ", "broccoli", "cải", "xyz"]
THE = ["9", "10", "28"]
SO_LAN, KHOI_DONG = 50, 5


def adb_path():
    p = Path(os.environ.get("LOCALAPPDATA", "")) / "Android/Sdk/platform-tools/adb.exe"
    return str(p) if p.exists() else "adb"


def adb(*a, check=True, capture=True):
    r = subprocess.run([adb_path(), *a], capture_output=capture, text=True, encoding="utf-8", errors="replace")
    if check and r.returncode != 0:
        raise SystemExit(f"adb {' '.join(a)} lỗi: {r.stderr or r.stdout}")
    return (r.stdout or "").strip()


def bo_dau(s):
    s = unicodedata.normalize("NFD", s.lower().replace("đ", "d"))
    return " ".join("".join(c for c in s if unicodedata.category(c) != "Mn").split())


def sql_ref():
    conn = sqlite3.connect(DB)
    conn.row_factory = sqlite3.Row
    out = {s["ten"]: [dict(r) for r in conn.execute(s["sql"], s["args"])] for s in SQL}
    lop = [dict(r) for r in conn.execute("SELECT class_id, ten_viet, ten_goi_khac FROM lop ORDER BY CAST(class_id AS INTEGER)")]
    tim = {}
    for q in TIM:
        k = bo_dau(q)
        tim[q] = [r["class_id"] for r in lop
                  if k and any(k in bo_dau(n) for n in [r["ten_viet"], *(r["ten_goi_khac"] or "").split(",")] if n.strip())]
    the = {}
    for cid in THE:
        r = conn.execute("SELECT ten_viet, co_du_lieu, ten_goi_khac FROM lop WHERE class_id = ?", (cid,)).fetchone()
        rows = conn.execute("SELECT chat, gia_tri_goc, ma_so_vdd, nguon_url, ngay_truy_cap FROM chat_dinh_duong "
                            "WHERE class_id = ?", (cid,)).fetchall()
        the[cid] = {"ten_viet": r["ten_viet"], "co_du_lieu": bool(r["co_du_lieu"]),
                    "ten_goi_khac": [x.strip() for x in (r["ten_goi_khac"] or "").split(",") if x.strip()],
                    "chat": {x["chat"]: x["gia_tri_goc"] for x in rows},
                    "nguon": sorted({f"{x['ma_so_vdd']}|{x['nguon_url']}|{x['ngay_truy_cap']}" for x in rows})}
    xh = {chat: [f"{r[0]}:{r[1]}" for r in conn.execute(
        "SELECT class_id, gia_tri_goc FROM chat_dinh_duong WHERE chat = ? AND gia_tri IS NOT NULL "
        "ORDER BY gia_tri DESC, CAST(class_id AS INTEGER)", (chat,))] for (chat,) in conn.execute("SELECT ma FROM chat ORDER BY thu_tu").fetchall()}
    kcal = {r[0]: None for r in conn.execute("SELECT class_id FROM lop")}
    kcal.update({r[0]: r[1] for r in conn.execute(
        "SELECT class_id, gia_tri_goc FROM chat_dinh_duong WHERE chat = 'nang_luong' AND gia_tri_goc IS NOT NULL")})
    conn.close()
    return out, tim, the, xh, kcal


def muc3(logits, T, t_cao, t_thap):
    z = np.asarray(logits, np.float64) / T
    e = np.exp(z - z.max())
    m = float((e / e.sum()).max())
    return "nhan" if m >= t_cao else ("coTheLa" if m >= t_thap else "tuChoi")


def chon_dev_ext(cfg, seed, n_moi_muc):
    """n ảnh dev_ext cho mỗi mức (theo mức Python trên cache logits của model chốt), seed cố định."""
    z = np.load(ROOT / "runs" / cfg["nguon_run"] / "cache/dev_ext.npz")
    T, c3 = cfg["nhiet_do_T"], cfg["che_do_3_muc"]
    muc = {str(i): muc3(lg, T, c3["t_cao"], c3["t_thap"]) for i, lg in zip(z["ids"], z["logits"])}
    rows = {r["image_id"]: r for r in dev_rows()}
    rng = np.random.default_rng(seed)
    out = []
    for m in ("nhan", "coTheLa", "tuChoi"):
        ids = sorted(i for i, v in muc.items() if v == m)
        out += [rows[i] for i in rng.choice(ids, size=min(n_moi_muc, len(ids)), replace=False)]
    return out


def prepare(work, seed, n_val, n_dev_ext=0):
    cfg = load_config()
    inp = work / "input"
    shutil.rmtree(inp, ignore_errors=True)
    inp.mkdir(parents=True)
    run_dir = ROOT / "runs" / cfg["nguon_run"]
    model, ck_cfg, _ = load_model(run_dir, "best.pt", "cpu")
    tf, s = build_preprocess(cfg), cfg["img_size"]
    muc, ref = [], {}

    def add_tensor(ten, t):
        (inp / f"{ten}.bin").write_bytes(np.ascontiguousarray(t, dtype="<f4").tobytes())
        muc.append({"ten": ten, "loai": "tensor", "tep": f"{ten}.bin"})
        with torch.inference_mode():
            ref[ten] = model(torch.from_numpy(np.asarray(t, dtype=np.float32))[None])[0].tolist()

    add_tensor("chuan_0", np.zeros((3, s, s), np.float32))
    add_tensor("chuan_ngau_nhien", np.random.default_rng(seed).standard_normal((3, s, s)).astype(np.float32))
    yy, xx = np.mgrid[0:300, 0:400]
    synth = np.stack([(xx * 255 // 399), (yy * 255 // 299), ((xx + yy) * 7) % 256], -1).astype(np.uint8)
    Image.fromarray(synth).save(inp / "tong_hop.png")
    anh = [("tong_hop", "tong_hop.png", None)]
    rows, n_clean = pick_rows(n_val, seed)
    roots = resolve_roots(ck_cfg, "data_meta/data_roots.json")
    lab = {c: i for i, c in enumerate(cfg["thu_tu_lop"])}
    for i, r in enumerate(rows):
        src = Path(resolve_path(r, roots))
        ten = f"val_{i}"
        shutil.copyfile(src, inp / f"{ten}{src.suffix.lower()}")
        anh.append((ten, f"{ten}{src.suffix.lower()}", {"image_id": r["image_id"], "class_id": r["class_id"], "y": lab[r["class_id"]]}))
    for i, r in enumerate(chon_dev_ext(cfg, seed, n_dev_ext) if n_dev_ext else []):
        src = Path(resolve_path(r, EXT_ROOTS))
        ten = f"dev_{i}"
        shutil.copyfile(src, inp / f"{ten}{src.suffix.lower()}")
        anh.append((ten, f"{ten}{src.suffix.lower()}", {"image_id": r["image_id"], "class_id": r["class_id"],
                                                         "y": lab.get(r["class_id"], -1)}))
    for ten, tep, meta in anh:
        with Image.open(inp / tep) as im:
            f = ImageOps.exif_transpose(im)
            f = f.convert("RGBA").convert("RGB") if f.mode in ("P", "LA") else f.convert("RGB")
        t = tf(f).numpy()
        add_tensor(f"{ten}_py", t)  # tensor Python của ảnh: so model trên máy với cùng đầu vào
        muc.append({"ten": ten, "loai": "anh", "tep": tep, **({"meta": meta} if meta else {})})
        ref[ten] = ref[f"{ten}_py"]  # ảnh do Dart tiền xử lý trên máy, so với logits của tensor Python
    sql, tim, the, xh, kcal = sql_ref()
    manifest = {"muc": muc, "tensor_do_tre": "val_0_py.bin", "so_lan_do": SO_LAN, "khoi_dong": KHOI_DONG,
                "sql": SQL, "tim": TIM, "the": THE}
    (inp / "manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=1), encoding="utf-8")
    (work / "ref.json").write_text(json.dumps({
        "logits": ref, "sql": sql, "tim": tim, "the": the, "xep_hang": xh, "kcal": kcal, "n_val_sach": n_clean, "seed": seed,
        "db_sha256": hashlib.sha256(DB.read_bytes()).hexdigest()}, ensure_ascii=False), encoding="utf-8")
    print(f"prepare: {len(muc)} mục, {len(rows)} ảnh val_sạch (trong {n_clean}) -> {inp}", flush=True)


def device(work, timeout):
    lines = [l for l in adb("devices").splitlines()[1:] if l.strip().endswith("device")]
    if len(lines) != 1:
        raise SystemExit(f"cần đúng 1 thiết bị adb, thấy {len(lines)}: {adb('devices')}")
    app = ROOT / "app"
    t0 = time.time()
    print("build APK debug tool/device_check.dart ...", flush=True)
    subprocess.run("flutter build apk --debug -t tool/device_check.dart --target-platform android-arm64",
                   cwd=app, shell=True, check=True)
    print(f"build xong {time.time() - t0:.0f}s", flush=True)
    apk = app / "build/app/outputs/flutter-apk/app-debug.apk"
    print(adb("install", "-r", str(apk)), flush=True)
    adb("shell", "am", "force-stop", PKG)
    adb("shell", "rm", "-rf", TMP)
    adb("shell", "mkdir", "-p", TMP)
    for f in sorted((work / "input").iterdir()):
        adb("push", str(f), f"{TMP}/{f.name}")
    adb("shell", "chmod", "-R", "a+rX", TMP)
    adb("shell", f"run-as {PKG} sh -c 'rm -rf {REMOTE} {REMOTE_OUT} && mkdir -p {REMOTE} && cp {TMP}/* {REMOTE}/'")
    print(adb("shell", f"run-as {PKG} ls {REMOTE}").replace(chr(10), " "), flush=True)
    print("đã đẩy đầu vào", flush=True)
    adb("logcat", "-c")
    adb("shell", "monkey", "-p", PKG, "-c", "android.intent.category.LAUNCHER", "1")
    r = subprocess.run([adb_path(), "logcat", "-m", "1", "-e", "DEVICE_CHECK_DONE", "flutter:I", "*:S"], capture_output=True, text=True,
                       encoding="utf-8", errors="replace", timeout=timeout)
    print(r.stdout.strip(), flush=True)
    out = work / "output"
    shutil.rmtree(out, ignore_errors=True)
    out.mkdir()
    for name in adb("shell", f"run-as {PKG} ls {REMOTE_OUT}").split():
        r = subprocess.run([adb_path(), "exec-out", "run-as", PKG, "cat", f"{REMOTE_OUT}/{name}"], capture_output=True, check=True)
        (out / name).write_bytes(r.stdout)
    props = ["ro.product.manufacturer", "ro.product.model", "ro.build.version.release", "ro.build.version.sdk",
             "ro.product.cpu.abi", "ro.soc.manufacturer", "ro.soc.model", "ro.hardware"]
    info = {p: adb("shell", "getprop", p, check=False) for p in props}
    info["page_size"] = adb("shell", "getconf", "PAGE_SIZE", check=False)
    info["apk"] = apk.name
    (out / "thiet_bi.json").write_text(json.dumps(info, ensure_ascii=False, indent=1), encoding="utf-8")


def stats(x):
    x = np.asarray(x)
    return {"tb": float(x.mean()), "lech_chuan": float(x.std(ddof=1)), "trung_vi": float(np.median(x)),
            "p90": float(np.percentile(x, 90)), "min": float(x.min()), "max": float(x.max()), "n": int(len(x))}


def compare(work):
    cfg = load_config()
    T, thr = cfg["nhiet_do_T"], cfg["nguong_lam_viec_tam"]["gia_tri"]
    c3 = cfg["che_do_3_muc"]
    ref = json.loads((work / "ref.json").read_text(encoding="utf-8"))
    dev = json.loads((work / "output/device_result.json").read_text(encoding="utf-8"))
    info = json.loads((work / "output/thiet_bi.json").read_text(encoding="utf-8"))
    man = json.loads((work / "input/manifest.json").read_text(encoding="utf-8"))
    if "loi" in dev:
        raise SystemExit("lỗi trên máy:\n" + dev["loi"])
    s = cfg["img_size"]
    names = {m["ten"]: m for m in man["muc"]}

    def sm(v):
        z = np.asarray(v, np.float64) / T
        e = np.exp(z - z.max())
        return e / e.sum()

    rows = []
    for ten, r in ref["logits"].items():
        d = np.asarray(dev["logits"][ten], np.float64)
        a = np.asarray(r, np.float64)
        pa, pd = sm(a), sm(d)
        row = {"ten": ten, "loai": names[ten]["loai"], "lech_logit_max": float(np.abs(a - d).max()),
               "top1_py": int(a.argmax()), "top1_may": int(d.argmax()), "msp_py": float(pa.max()), "msp_may": float(pd.max()),
               "quyet_dinh_trung": bool((pa.max() >= thr) == (pd.max() >= thr)),
               "muc_py": muc3(a, T, c3["t_cao"], c3["t_thap"]), "muc_may": muc3(d, T, c3["t_cao"], c3["t_thap"]),
               "muc_app": (dev.get("muc") or {}).get(ten)}
        if names[ten]["loai"] == "anh":
            py_t = np.fromfile(work / f"input/{ten}_py.bin", "<f4")
            dv_t = np.fromfile(work / f"output/dev_{ten}.bin", "<f4")
            row["lech_tensor_tb"] = float(np.abs(py_t - dv_t).mean())
            row["lech_tensor_max"] = float(np.abs(py_t - dv_t).max())
            row["tien_xu_ly_ms"] = dev["tien_xu_ly_ms"][ten]
            meta = names[ten].get("meta")
            if meta:
                row["nhan_dung"] = meta["y"]
                row["image_id"] = meta["image_id"]
        rows.append(row)
    assert all(len(dev["logits"][k]) == len(cfg["thu_tu_lop"]) for k in dev["logits"])
    sql_ok = {k: dev["sql"][k] == v for k, v in ref["sql"].items()}
    tim_ok = {k: dev["tim"][k] == v for k, v in ref["tim"].items()}
    the_ok = {}
    for cid, v in ref["the"].items():
        d = dev["the"][cid]
        chat_ok = all(d["chat"].get(c) == g for c, g in v["chat"].items()) and \
            all(g is None for c, g in d["chat"].items() if c not in v["chat"])
        the_ok[cid] = (d["ten_viet"] == v["ten_viet"] and d["co_du_lieu"] == v["co_du_lieu"]
                       and d["ten_goi_khac"] == v["ten_goi_khac"] and chat_ok and sorted(d["nguon"]) == v["nguon"])
    tre = stats(dev["tre_ms"])
    res = {"thiet_bi": info, "che_do": dev["che_do"], "he_dieu_hanh": dev["he_dieu_hanh"], "so_cpu": dev["so_cpu"],
           "nap_model_ms": dev["nap_model_ms"], "muc": rows, "tre_ms": tre, "tre_tho_ms": dev["tre_ms"],
           "sql_trung": sql_ok, "tim_trung": tim_ok, "tim_may": dev["tim"], "the_trung": the_ok,
           "khuyen_nghi_may": dev["khuyen_nghi"], "lich_su": dev.get("lich_su"), "db_sha256": ref["db_sha256"], "luong_litert": 4}
    (work / "result.json").write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")

    t_rows = [r for r in rows if r["loai"] == "tensor"]
    a_rows = [r for r in rows if r["loai"] == "anh"]
    dev_name = f"{info.get('ro.product.manufacturer', '')} {info.get('ro.product.model', '')}".strip()
    L = ["# Kiểm tra trên điện thoại thật", "",
         f"Sinh bởi `src/device_check.py`. Máy: **{dev_name}**, Android {info.get('ro.build.version.release')} "
         f"(SDK {info.get('ro.build.version.sdk')}), ABI {info.get('ro.product.cpu.abi')}, SoC "
         f"{info.get('ro.soc.manufacturer', '')} {info.get('ro.soc.model', '')} ({info.get('ro.hardware', '')}), "
         f"{dev['so_cpu']} lõi, page size {info.get('page_size')}. APK `{info['apk']}` (Flutter {dev['che_do']}, "
         f"`app/tool/device_check.dart`), model `{dev.get('tep_mo_hinh') or cfg['tep_mo_hinh']}`, LiteRT 4 luồng như app. "
         "Tham chiếu Python: `best.pt` chạy PyTorch CPU (không phải LiteRT). Không dùng ảnh test.", "",
         f"## Nạp model", "", f"Classifier.load (kiểm tra kiểu và shape vào/ra theo config): thành công, {dev['nap_model_ms']:.1f} ms.", ""]
    d_img = [r for r in a_rows if r["ten"].startswith("dev_")]
    if d_img:
        L += [f"## {len(d_img)} ảnh dev_ext: chế độ 3 mức trong app so với Python (không dùng test_ext)", "",
              f"Ngưỡng từ config (chép từ thresholds.json): t_cao {c3['t_cao']}, t_thap {c3['t_thap']}, T {T}. "
              "muc_app = decide() của app trên logits máy; muc_py = cùng công thức trên logits PyTorch (tensor Python).", "",
              "| Mục | image_id | nhãn (chỉ số 0–29; -1 = ngoài phạm vi) | top-1 Python / máy | MSP Python / máy | mức Python | mức app | trùng |",
              "|---|---|---|---|---|---|---|---|"]
        L += [f"| {r['ten']} | {r['image_id']} | {r['nhan_dung']} | {r['top1_py']} / {r['top1_may']} | {r['msp_py']:.6f} / "
              f"{r['msp_may']:.6f} | {r['muc_py']} | {r['muc_app']} | {'có' if r['muc_py'] == r['muc_app'] else 'KHÔNG'} |"
              for r in d_img]
        L += ["", f"Trùng mức 3 mức: **{sum(r['muc_py'] == r['muc_app'] for r in d_img)}/{len(d_img)}**; trùng top-1: "
              f"{sum(r['top1_py'] == r['top1_may'] for r in d_img)}/{len(d_img)}; lệch MSP lớn nhất "
              f"{max(abs(r['msp_py'] - r['msp_may']) for r in d_img):.2e}.", ""]
        res["dev_ext_3_muc"] = {"n": len(d_img), "trung_muc": sum(r["muc_py"] == r["muc_app"] for r in d_img)}
        (work / "result.json").write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    v_img = [r for r in a_rows if "image_id" in r and r["ten"].startswith("val_")]
    v_ten = [r for r in t_rows if r["ten"].startswith("val_")]
    if v_img:
        jpg = [r for r in v_img if r["lech_tensor_max"] > 0]
        L += [f"## Tóm tắt trên {len(v_img)} ảnh val_sạch (seed {ref['seed']})", "",
              "| Chỉ số | Giá trị |", "|---|---|",
              f"| App (tiền xử lý Dart + LiteRT trên máy) trùng top-1 với Python | {sum(r['top1_py'] == r['top1_may'] for r in v_img)}/{len(v_img)} |",
              f"| Trùng quyết định từ chối ở ngưỡng {thr:.4f} | {sum(r['quyet_dinh_trung'] for r in v_img)}/{len(v_img)} |",
              f"| Top-1 đúng nhãn: Python / app | {sum(r['top1_py'] == r['nhan_dung'] for r in v_img)}/{len(v_img)} / "
              f"{sum(r['top1_may'] == r['nhan_dung'] for r in v_img)}/{len(v_img)} |",
              f"| Chấp nhận: Python / app | {sum(r['msp_py'] >= thr for r in v_img)} / {sum(r['msp_may'] >= thr for r in v_img)} |",
              f"| Lệch tensor Dart–Python lớn nhất: 5 ảnh đầu / cả {len(v_img)} ảnh | "
              f"{max(r['lech_tensor_max'] for r in v_img[:5]):.4f} / {max(r['lech_tensor_max'] for r in v_img):.4f} |",
              f"| Lệch tensor TB lớn nhất (theo ảnh) | {max(r['lech_tensor_tb'] for r in v_img):.6f} |",
              f"| Ảnh lệch tensor 0 / có lệch | {len(v_img) - len(jpg)} / {len(jpg)} |",
              f"| Lệch MSP lớn nhất | {max(abs(r['msp_py'] - r['msp_may']) for r in v_img):.6f} |",
              f"| Cùng tensor Python, LiteRT trên máy so với PyTorch: lệch logit lớn nhất | "
              f"{max(r['lech_logit_max'] for r in v_ten):.6f} (trùng top-1 {sum(r['top1_py'] == r['top1_may'] for r in v_ten)}/{len(v_ten)}) |",
              ""]
        lech = [r for r in v_img if r["top1_py"] != r["top1_may"] or not r["quyet_dinh_trung"]]
        L += ["Ảnh lệch top-1 hoặc quyết định: " + (", ".join(f"{r['ten']} ({r['image_id']})" for r in lech) or "không có"), ""]
    L += ["## Logits: cùng tensor đầu vào (Python tạo), model trên máy so với PyTorch", "",
         "| Mục | lệch logit lớn nhất | top-1 Python / máy | MSP Python / máy | trùng quyết định |", "|---|---|---|---|---|"]
    L += [f"| {r['ten']} | {r['lech_logit_max']:.6f} | {r['top1_py']} / {r['top1_may']} | {r['msp_py']:.6f} / {r['msp_may']:.6f} | "
          f"{'có' if r['quyet_dinh_trung'] else 'KHÔNG'} |" for r in t_rows]
    L += ["", "## Ảnh: tiền xử lý Dart trên máy + model trên máy, so với tiền xử lý Python + PyTorch", "",
          "| Mục | image_id | nhãn đúng | top-1 Python / máy | lệch logit max | lệch tensor TB / max | MSP Python / máy | trùng quyết định | tiền xử lý trên máy (ms) |",
          "|---|---|---|---|---|---|---|---|---|"]
    L += [f"| {r['ten']} | {r.get('image_id', 'tổng hợp PNG')} | {r.get('nhan_dung', '—')} | {r['top1_py']} / {r['top1_may']} | "
          f"{r['lech_logit_max']:.6f} | {r['lech_tensor_tb']:.6f} / {r['lech_tensor_max']:.4f} | {r['msp_py']:.6f} / {r['msp_may']:.6f} | "
          f"{'có' if r['quyet_dinh_trung'] else 'KHÔNG'} | {r['tien_xu_ly_ms']:.0f} |" for r in a_rows]
    L += ["", f"## Độ trễ suy luận trên máy ({tre['n']} lần sau {man['khoi_dong']} lần khởi động; Classifier.logits qua "
          "IsolateInterpreter, không gồm tiền xử lý)", "",
          f"TB {tre['tb']:.2f} ± {tre['lech_chuan']:.2f} ms; trung vị {tre['trung_vi']:.2f}; p90 {tre['p90']:.2f}; "
          f"min {tre['min']:.2f}; max {tre['max']:.2f}.", "",
          "## SQLite trên máy (sqflite) so với sqlite3 Python, cùng tệp CSDL", "",
          f"CSDL sha256 {ref['db_sha256'][:12]}…", "", "| Kiểm tra | Trùng |", "|---|---|"]
    L += [f"| SQL `{k}` | {'có' if v else 'KHÔNG'} |" for k, v in sql_ok.items()]
    L += [f"| tìm \"{k}\" -> {dev['tim'][k]} | {'có' if v else 'KHÔNG'} |" for k, v in tim_ok.items()]
    L += [f"| thẻ dinh dưỡng lớp {k} | {'có' if v else 'KHÔNG'} |" for k, v in the_ok.items()]
    if "xep_hang" in dev:
        xh_ok = {k: dev["xep_hang"].get(k) == v for k, v in ref["xep_hang"].items()}
        kcal_ok = dev["kcal_tra_cuu"] == ref["kcal"]
        au = dev["an_uong"]
        au_ok = au["tong_hom_nay"] == 250.5 and au["theo_lich_su"] == {"3": 150.0}
        res.update(xep_hang_trung=xh_ok, kcal_trung=kcal_ok, an_uong=au)
        (work / "result.json").write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
        L += ["", "## Xếp hạng, năng lượng tra cứu, rau quả hôm nay (SQL thật trên máy)", "", "| Kiểm tra | Trùng |", "|---|---|"]
        L += [f"| xếp hạng {k} ({len(ref['xep_hang'][k])} loại) | {'có' if v else 'KHÔNG'} |" for k, v in xh_ok.items()]
        L += [f"| năng lượng trong danh sách tra cứu (30 loại) | {'có' if kcal_ok else 'KHÔNG'} |",
              f"| an_uong: thêm 150 g (lịch sử 3) + 100,5 g -> tổng {au['tong_hom_nay']}, theo lịch sử {au['theo_lich_su']} | "
              f"{'có' if au_ok else 'KHÔNG'} |"]
    ls = dev.get("lich_su")
    if ls:
        ok = (ls["so_muc"] == 2 and ls["thu_tu_id"] == sorted(ls["thu_tu_id"], reverse=True) and ls["chap_nhan"] == [False, True]
              and ls["goc_sha_bang"] and all(n > 0 for n in ls["nho_byte"]) and ls["duoi_goc"] == ["png", "jpg"]
              and ls["sau_xoa_1"] == 1 and not ls["tep_muc_xoa_con"] and ls["sau_xoa_het"] == 0 and not ls["thu_muc_anh_con"])
        L += ["", "## Lịch sử (sqflite thật trên máy, thư mục riêng)", "",
              f"Thêm 2 mục -> {ls['so_muc']} mục, mới nhất trước (id {ls['thu_tu_id']}), chấp nhận {ls['chap_nhan']}, MSP {ls['msp']}; "
              f"top-3 mục cũ {ls['top3_muc_cu']}; ảnh gốc trùng byte: {ls['goc_sha_bang']}; ảnh thu nhỏ {ls['nho_byte']} byte; "
              f"đuôi {ls['duoi_goc']}; phiên bản model {ls['phien_ban']}. Xóa 1 -> còn {ls['sau_xoa_1']} (tệp của mục đã xóa còn: "
              f"{ls['tep_muc_xoa_con']}); xóa hết -> {ls['sau_xoa_het']} (thư mục ảnh còn: {ls['thu_muc_anh_con']}). "
              f"**{'ĐẠT' if ok else 'KHÔNG ĐẠT'}**."]
    L += ["", "Chỉ 5 ảnh val nên không phải đánh giá độ chính xác; chỉ kiểm tra app trên máy cho cùng kết quả với Python.", ""]
    (ROOT / "docs/device_check_report.md").write_text("\n".join(L), encoding="utf-8")
    print("\n".join(L))


def main(argv=None):
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("buoc", nargs="?", choices=["prepare", "device", "compare"])
    ap.add_argument("--seed", type=int, default=42)
    ap.add_argument("--timeout", type=int, default=600)
    ap.add_argument("--n_val", type=int, default=50, help="số ảnh val_sạch so trên máy")
    ap.add_argument("--n_dev_ext", type=int, default=0, help="số ảnh dev_ext mỗi mức 3 mức (0 = không dùng)")
    args = ap.parse_args(argv)
    torch.set_num_threads(2)
    work = ROOT / "runs" / load_config()["nguon_run"] / "device_check"
    work.mkdir(parents=True, exist_ok=True)
    if args.buoc in (None, "prepare"):
        prepare(work, args.seed, args.n_val, args.n_dev_ext)
    if args.buoc in (None, "device"):
        device(work, args.timeout)
    if args.buoc in (None, "compare"):
        compare(work)


if __name__ == "__main__":
    main()
