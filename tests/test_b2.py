"""Phần B2: lớp khac (de_danh), quy tắc từ chối khac, chế độ 3 mức, aug mạnh."""
import csv
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))
from data_common import KHAC, build_transforms, load_khac_rows  # noqa: E402
from eval_dev_ext import ap_quy_tac_khac, ba_muc  # noqa: E402
from khac_pool import ly_do_loai_ten  # noqa: E402


def test_khac_rows_only_de_danh_and_no_overlap():
    rows = load_khac_rows("data_meta/khac_train.csv")
    assert len(rows) >= 1000 and all(r["class_id"] == KHAC[0] for r in rows)
    ids = {r["image_id"] for r in rows}
    with (ROOT / "data_meta/out_of_scope.csv").open(encoding="utf-8-sig") as f:
        ov = {r["image_id"] for r in csv.DictReader(f) if r["split_oos"] == "oos_val"}
    assert not ids & ov
    assert not {r["ten_chuan"] for r in rows} & {"capsicum", "pawpaw", "thaieggplant", "peaeggplant", "strawberryguava"}


def test_name_filter():
    assert ly_do_loai_ten("thaieggplant") and ly_do_loai_ten("pawpaw") and ly_do_loai_ten("redbanana")
    assert ly_do_loai_ten("mangosteen") is None and ly_do_loai_ten("kiwi") is None


def test_khac_rule_rejects_first():
    s = np.array([0.9, 0.99, 0.5])
    lg = np.array([[5.0, 0, 0], [0, 0, 9.0], [1.0, 0, 0]])  # ảnh 2 có top-1 = khac (chỉ số 2)
    out = ap_quy_tac_khac(s, lg, 2)
    assert out[1] < out.min() + 1e-12 and out[0] == 0.9 and out[2] == 0.5
    assert (ap_quy_tac_khac(s, lg, None) == s).all()


def test_ba_muc_constraints():
    rng = np.random.default_rng(0)
    p_in = rng.dirichlet(np.ones(5) * 0.3, 200)
    y = p_in.argmax(1)
    y[:40] = (y[:40] + 1) % 5
    p_out = rng.dirichlet(np.ones(5), 60)
    w = np.ones(60)
    b = ba_muc(p_in, y, p_out, w)
    o, i = b["ngoai_pham_vi"], b["trong_pham_vi"]
    assert o["chap_nhan"] <= 0.15 + 1e-9 and o["chap_nhan"] + o["co_the_la"] <= 0.50 + 1e-9
    assert b["t_thap"] <= b["t_cao"]
    tot = i["a_chap_nhan_dung"] + i["chap_nhan_sai"] + i["b_co_the_la_dung_top3"] + i["co_the_la_khong_co_trong_top3"] + i["c_tu_choi"]
    assert abs(tot - 1) < 1e-9 and abs(o["chap_nhan"] + o["co_the_la"] + o["tu_choi"] - 1) < 1e-9


def test_aug_manh_runs():
    from PIL import Image
    t = build_transforms(224, (0.5,) * 3, (0.5,) * 3, train=True, aug="manh")
    x = t(Image.new("RGB", (300, 260), (120, 200, 30)))
    assert tuple(x.shape) == (3, 224, 224)


def test_pick_thresholds_khong_dat_tpr95_voi_quy_tac_khac():
    """B2: ảnh top-1 = khac luôn bị từ chối -> ngưỡng không được thấp hơn san; TPR 95% không đạt thì báo khong_dat."""
    import numpy as np
    from eval_dev_ext import pick_thresholds
    s_in = np.r_[np.full(10, -5.0), np.linspace(0.5, 1.0, 90)]  # 10% ảnh trong phạm vi bị quy tắc khac (điểm sentinel)
    s_out = np.r_[np.full(5, -5.0), np.linspace(0.1, 0.9, 15)]
    w = np.ones(len(s_out))
    r = pick_thresholds(s_in, np.ones(100, bool), s_out, w, san=0.1)
    b = r["uu_tien_khong_bo_sot"]
    assert b["khong_dat"] and abs(b["tpr_toi_da"] - 0.9) < 1e-9 and b["nguong"] == 0.1 and b["tpr"] <= 0.9
    assert all(v["nguong"] >= 0.1 for v in r.values())
