"""So sánh mô hình: tham số train.py, điểm từ chối, val_sạch, bench CPU."""
import json
import sys
from pathlib import Path

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))
from data_common import load_split_rows, load_val_near_dup  # noqa: E402
from metrics_common import cls_metrics, confusable_summary, confusion, scores  # noqa: E402


def test_scores_energy_margin():
    lo = np.array([[5.0, 1.0, 0.0], [1.0, 1.0, 1.0]])
    s = scores(lo, T=1.0)
    assert np.allclose(s["energy"], np.log(np.exp(lo).sum(1)))
    assert s["margin"][1] == pytest.approx(0.0) and s["msp"][1] == pytest.approx(1 / 3)
    assert s["margin"][0] > 0.9 and np.all(s["msp"] >= s["margin"])
    s2 = scores(lo * 1000, T=1.0)  # không tràn số
    assert np.isfinite(s2["energy"]).all()


def test_cls_metrics_and_confusable():
    y = np.array([0, 0, 1, 2])
    lo = np.eye(3)[[0, 1, 1, 2]] * 5
    m = cls_metrics(lo, y, 3)
    assert m["top1"] == 0.75 and m["top3"] == 1.0
    classes = [("1", "a", "g"), ("2", "b", "g"), ("3", "c", "")]
    c = confusable_summary(confusion(y, lo.argmax(1), 3), classes)
    assert c == {"g": {"n": 3, "nham_trong_nhom": 1, "ti_le": 1 / 3}}


def test_val_clean_fixed_list():
    near = load_val_near_dup(0.95)
    val = {r["image_id"] for r in load_split_rows()["val"]}
    assert len(near) == 1203 and near <= val and len(val - near) == 5007


def test_train_model_and_label_smoothing_override(tmp_path):
    import train
    args = ["--run_name", "pt-ls", "--runs_dir", str(tmp_path), "--no_pretrained", "--max_samples", "8",
            "--batch_size", "4", "--img_size", "64", "--epochs", "1", "--num_workers", "0", "--device", "cpu",
            "--model", "mobilenetv3_small_050", "--label_smoothing", "0.1"]
    run_dir = train.main(args)
    cfg = json.loads((run_dir / "config.json").read_text(encoding="utf-8"))
    assert cfg["model"] == "mobilenetv3_small_050" and cfg["label_smoothing"] == 0.1
    done = json.loads((run_dir / "done.json").read_text(encoding="utf-8"))
    assert done["model"] == "mobilenetv3_small_050" and done["epochs_run"] == 1
    bad = [a if a != "0.1" else "0.0" for a in args] + ["--resume", "--epochs", "2"]
    with pytest.raises(SystemExit, match="label_smoothing"):
        train.main(bad)


def test_bench_cpu_small(tmp_path):
    import bench_cpu
    res = bench_cpu.main(["--models", "mobilenetv3_small_050", "--repeat", "3", "--warmup", "1", "--out", str(tmp_path)])
    assert res[0]["params"] > 0 and res[0]["fp32_mb"] > 0 and res[0]["mean_ms"] > 0
    assert (tmp_path / "bench_cpu.csv").exists()
