"""Ảnh tự chụp: nhập (EXIF), chia dev/test theo phiên, khóa test. Chỉ dùng ảnh giả trong thư mục tạm."""
import csv
import hashlib
import json
import sys
from pathlib import Path

import numpy as np
import pytest
from PIL import ExifTags, Image

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))
import own_data  # noqa: E402
from data_common import ImageRows  # noqa: E402
from dedupe import phash  # noqa: E402
from ingest_own import main as ingest  # noqa: E402
from split_own import assign, check_split  # noqa: E402
from split_own import main as split_main  # noqa: E402

MIT = "27"  # class_id của mít trong classes.csv (kiểm tra trong test_class_ids)


def fake_jpg(path, seed, gps=True, orient=None, size=(160, 120)):
    path.parent.mkdir(parents=True, exist_ok=True)
    rng = np.random.default_rng(seed)
    im = Image.fromarray(rng.integers(0, 255, (size[1], size[0], 3), dtype=np.uint8))
    ex = Image.Exif()
    ex[ExifTags.Base.Make] = "FakePhone"
    ex[ExifTags.Base.DateTime] = "2026:11:02 08:00:00"
    ex.get_ifd(ExifTags.IFD.Exif)[ExifTags.Base.DateTimeOriginal] = "2026:11:02 07:59:58"
    if orient:
        ex[ExifTags.Base.Orientation] = orient
    if gps:
        g = ex.get_ifd(ExifTags.IFD.GPSInfo)
        g[ExifTags.GPS.GPSLatitudeRef] = "N"
        g[ExifTags.GPS.GPSLatitude] = (10.0, 46.0, 30.0)
    im.save(path, exif=ex, quality=95)
    return path


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


@pytest.fixture
def own(tmp_path, monkeypatch):
    d = tmp_path / "own"
    tp = d / "trong_pham_vi"
    seed = 0
    for cid in ("1", "2"):
        for s in ("p1", "p2", "p3", "p4"):
            for k in range(3):
                seed += 1
                fake_jpg(tp / cid / f"{s}_c{cid}" / f"IMG_{k}.jpg", seed)
    for s, dang in (("p1", "nguyen_qua"), ("p2", "mui"), ("p3", "mui")):
        seed += 1
        fake_jpg(tp / MIT / f"{s}_mit" / dang / "a.jpg", seed)
    for s in ("o1", "o2", "o3", "o4"):
        seed += 1
        fake_jpg(d / "ngoai_pham_vi" / s / "ca_phao" / "x.jpg", seed)
    fake_jpg(tp / "1" / "p1_c1" / "rot.jpg", 999, orient=6, size=(160, 100))
    (tp / "1" / "p1_c1" / "copy.jpg").write_bytes((tp / "1" / "p1_c1" / "IMG_0.jpg").read_bytes())
    pub = tmp_path / "pub.csv"
    with Image.open(tp / "2" / "p1_c2" / "IMG_1.jpg") as im:
        ph = f"{phash(im.convert('RGB')):016x}"
    pub.write_text("image_id,phash\nPUB-1," + ph + "\n", encoding="utf-8-sig")
    meta = tmp_path / "own_metadata.csv"
    monkeypatch.setenv("DATN_OWN_META", str(meta))
    goc = {p: sha(p) for p in d.rglob("*.jpg")}
    args = ["--own_dir", str(d), "--clean_dir", str(tmp_path / "clean"), "--meta", str(meta), "--public_meta", str(pub)]
    rows = ingest(args)
    return {"dir": d, "meta": meta, "rows": rows, "args": args, "goc": goc, "tmp": tmp_path}


def test_class_ids():
    with (ROOT / "data_meta/classes.csv").open(encoding="utf-8-sig") as f:
        names = {r["class_id"]: r["ten_viet"] for r in csv.DictReader(f)}
    assert names[MIT] == "mít"


def test_ingest_exif_rename_and_originals(own):
    rows = {r["duong_dan_goc"].split("/own/")[-1]: r for r in own["rows"]}
    r = rows["trong_pham_vi/1/p1_c1/IMG_1.jpg"]
    assert r["image_id"].startswith("OWN-01-") and r["duong_dan"].endswith(f"{r['image_id']}.jpg")
    assert r["ngay_chup"] == "2026-11-02 07:59:58" and r["phien_chup"] == "p1_c1" and r["loai_nguon"] == "tu_chup"
    with Image.open(own_data.own_abs(r["duong_dan"])) as im:
        ex = im.getexif()
        assert ExifTags.IFD.GPSInfo not in ex and not dict(ex.get_ifd(ExifTags.IFD.GPSInfo))
        assert ex.get_ifd(ExifTags.IFD.Exif)[ExifTags.Base.DateTimeOriginal] == "2026:11:02 07:59:58"
    rot = rows["trong_pham_vi/1/p1_c1/rot.jpg"]
    assert (int(rot["rong"]), int(rot["cao"])) == (100, 160)  # đã xoay theo Orientation 6
    # ảnh gốc không bị sửa, không bị xóa
    assert all(p.exists() and sha(p) == h for p, h in own["goc"].items())


def test_ingest_labels_and_dups(own):
    rows = {r["duong_dan_goc"].split("/own/")[-1]: r for r in own["rows"]}
    assert rows["trong_pham_vi/27/p2_mit/mui/a.jpg"]["dang_anh"] == "mui"
    o = rows["ngoai_pham_vi/o1/ca_phao/x.jpg"]
    assert o["class_id"] == "oos" and o["mo_ta_oos"] == "ca_phao" and o["image_id"].startswith("OWN-OOS-")
    pair = [rows["trong_pham_vi/1/p1_c1/copy.jpg"], rows["trong_pham_vi/1/p1_c1/IMG_0.jpg"]]  # thứ tự duyệt tùy hệ điều hành
    assert sorted(r["trang_thai"] for r in pair) == ["ok", "trung_noi_bo"]
    assert [bool(r["image_id"]) for r in pair if r["trang_thai"] == "trung_noi_bo"] == [False]
    pubdup = rows["trong_pham_vi/2/p1_c2/IMG_1.jpg"]
    assert pubdup["trang_thai"] == "trung_cong_khai" and "PUB-1" in pubdup["trung_voi"]


def test_ingest_rerun_keeps_ids(own):
    before = {r["sha256_goc"]: r["image_id"] for r in own["rows"] if r["image_id"]}
    fake_jpg(own["dir"] / "trong_pham_vi" / "2" / "p5_c2" / "new.jpg", 4242)
    rows = ingest(own["args"])
    after = {r["sha256_goc"]: r["image_id"] for r in rows if r["image_id"]}
    assert all(after[s] == i for s, i in before.items())
    assert len(after) == len(before) + 1 and len(set(after.values())) == len(after)
    assert len(rows) == len(own["rows"]) + 1  # không nhân bản dòng trung_noi_bo / khong_ho_tro


def test_split_by_session(own):
    rows = split_main(["--meta", str(own["meta"]), "--report", str(own["tmp"] / "r.md")])
    assert check_split(rows)
    ok = [r for r in rows if r["trang_thai"] == "ok"]
    assert all(r["split_own"] in ("dev", "test") for r in ok)
    assert all(r["split_own"] == "" for r in rows if r["trang_thai"] != "ok")
    for cid in ("1", "2", MIT, "oos"):
        dev = {r["phien_chup"] for r in ok if r["class_id"] == cid and r["split_own"] == "dev"}
        test = {r["phien_chup"] for r in ok if r["class_id"] == cid and r["split_own"] == "test"}
        assert len(dev) == 1 and len(test) >= 2  # 3–4 phiên -> 1 phiên dev
    again = split_main(["--meta", str(own["meta"]), "--report", str(own["tmp"] / "r.md")])
    assert [r["split_own"] for r in again] == [r["split_own"] for r in rows]


def test_split_keeps_existing_and_detects_overlap():
    rows = [{"image_id": f"x{i}", "class_id": "1", "phien_chup": f"s{i % 4}", "trang_thai": "ok", "split_own": ""}
            for i in range(8)]
    assign(rows, seed=1)
    first = {r["phien_chup"]: r["split_own"] for r in rows}
    rows += [{"image_id": "y", "class_id": "1", "phien_chup": "s9", "trang_thai": "ok", "split_own": ""}]
    assign(rows, seed=123)  # seed khác: phiên cũ vẫn giữ nguyên
    assert all(first[r["phien_chup"]] == r["split_own"] for r in rows if r["phien_chup"] in first)
    rows[0]["split_own"] = "dev" if rows[0]["split_own"] == "test" else "test"
    with pytest.raises(ValueError):
        check_split(rows)


def test_lock_blocks_test_everywhere(own):
    split_main(["--meta", str(own["meta"]), "--report", str(own["tmp"] / "r.md")])
    own_data.lock_test()
    with pytest.raises(own_data.TestLockError):
        own_data.load_own("test")
    with pytest.raises(own_data.TestLockError):
        own_data.load_own(("dev", "test"))
    test_rows = [r for r in own_data.read_own_meta() if r["split_own"] == "test"]
    dev_rows = own_data.load_own("dev")
    assert test_rows and dev_rows and all(r["split_own"] == "dev" for r in dev_rows)
    for key in ("duong_dan", "duong_dan_goc"):  # cả bản sạch lẫn bản gốc
        with pytest.raises(own_data.TestLockError):
            ImageRows([own_data.own_abs(test_rows[0][key])], [0], None)
    ImageRows([own_data.own_abs(r["duong_dan"]) for r in dev_rows], [0] * len(dev_rows), None)
    allr = own_data.read_own_meta()
    dup = [r for r in allr if r["trang_thai"] == "trung_noi_bo"][0]
    twin = [r for r in allr if r["sha256_goc"] == dup["sha256_goc"] and r["image_id"]][0]
    with pytest.raises(own_data.TestLockError) if twin["split_own"] == "test" else _nullctx():
        ImageRows([own_data.own_abs(dup["duong_dan_goc"])], [0], None)
    with pytest.raises(own_data.TestLockError):
        own_data.unlock_test()  # thiếu confirm_final=True
    own_data.unlock_test(confirm_final=True)
    try:
        assert own_data.load_own("test")
        ImageRows([own_data.own_abs(test_rows[0]["duong_dan"])], [0], None)
    finally:
        own_data.lock_test()


class _nullctx:
    def __enter__(self):
        return self

    def __exit__(self, *a):
        return False


def test_lock_covers_byte_copies(tmp_path, monkeypatch):
    a, b = tmp_path / "a.jpg", tmp_path / "b.jpg"
    meta = tmp_path / "m.csv"
    own_data.write_own_meta([
        {"image_id": "OWN-01-00001", "class_id": "1", "duong_dan": str(a), "duong_dan_goc": str(a), "sha256_goc": "h",
         "trang_thai": "ok", "split_own": "test"},
        {"image_id": "", "class_id": "1", "duong_dan_goc": str(b), "sha256_goc": "h", "trang_thai": "trung_noi_bo",
         "split_own": ""}], meta)
    monkeypatch.setenv("DATN_OWN_META", str(meta))
    own_data.lock_test()
    with pytest.raises(own_data.TestLockError):
        ImageRows([b], [0], None)


def test_only_eval_test_unlocks():
    users = sorted(p.name for p in (ROOT / "src").glob("*.py") if "unlock_test(" in p.read_text(encoding="utf-8"))
    assert users == ["eval_test.py", "own_data.py"]


def make_ckpt(run):
    import timm
    import torch
    sys.path.insert(0, str(ROOT / "src"))
    from data_common import load_classes
    classes = load_classes()
    m = timm.create_model("mobilenetv3_small_050", pretrained=False, num_classes=len(classes))
    cfg = {"model": "mobilenetv3_small_050", "img_size": 64,
           "data_config": {"mean": [0.485, 0.456, 0.406], "std": [0.229, 0.224, 0.225]}}
    run.mkdir(parents=True)
    torch.save({"model": m.state_dict(), "epoch": 0, "config": cfg, "classes": classes}, run / "best.pt")
    th = run / "th.json"
    th.write_text(json.dumps({"temperature": 1.3, "nguong": {"can_bang": {"gia_tri": 0.5}}}), encoding="utf-8")
    return th


def test_eval_test_needs_flag_and_runs_once(own, monkeypatch):
    import eval_test
    split_main(["--meta", str(own["meta"]), "--report", str(own["tmp"] / "r.md")])
    run = own["tmp"] / "run"
    th = make_ckpt(run)
    log = own["tmp"] / "test_runs.csv"
    base = ["--run_dir", str(run), "--thresholds", str(th), "--threshold_name", "can_bang", "--meta", str(own["meta"]),
            "--test_runs", str(log)]

    def boom(*a, **k):
        raise AssertionError("không được đọc ảnh khi thiếu --confirm-final")
    monkeypatch.setattr(eval_test, "own_logits", boom)
    with pytest.raises(SystemExit, match="confirm-final"):
        eval_test.main(base)
    assert not log.exists()
    monkeypatch.undo()
    monkeypatch.setenv("DATN_OWN_META", str(own["meta"]))
    m = eval_test.main(base + ["--confirm-final"])
    assert m["n"] > 0 and m["tu_choi"]["n_oos"] > 0 and not own_data.is_test_unlocked()
    with log.open(encoding="utf-8-sig") as f:
        assert [r["trang_thai"] for r in csv.DictReader(f)] == ["xong"]
    with pytest.raises(SystemExit, match="đã chạy test"):
        eval_test.main(base + ["--confirm-final"])
