"""Lọc trùng tập ảnh ngoài: khoảng cách pHash, cosine, tệp duyệt tay."""
import sys
from pathlib import Path

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))
from external_dedupe import bits_of, cos_max, doc_duyet, hamming_min  # noqa: E402


def test_hamming_min_matches_bit_count():
    q = ["0000000000000000", "ffffffffffffffff", "bf14c069979178e6"]
    r = ["000000000000003f", "bf14c069979178e7", "fffffffffffffff0"]
    d, i = hamming_min(bits_of(q), bits_of(r), chunk=2)
    want = [min(bin(int(a, 16) ^ int(b, 16)).count("1") for b in r) for a in q]
    assert d.tolist() == want == [6, 4, 1]
    assert i.tolist() == [0, 2, 1]


def test_cos_max():
    q = np.array([[1, 0], [0.6, 0.8]], dtype=np.float32)
    r = np.array([[0, 1], [1, 0]], dtype=np.float32)
    c, i = cos_max(q, r)
    assert i.tolist() == [1, 0] and np.allclose(c, [1.0, 0.8])


def test_doc_duyet(tmp_path):
    p = tmp_path / "d.txt"
    p.write_text("# ghi chú\n\nEXT-01-0004 tủ lạnh, không phải ảnh cà chua\nEXT-01-0006\n", encoding="utf-8")
    assert doc_duyet(p, {"EXT-01-0004", "EXT-01-0006"}) == {"EXT-01-0004": "tủ lạnh, không phải ảnh cà chua",
                                                           "EXT-01-0006": "người dùng loại"}
    assert doc_duyet(tmp_path / "khong_co.txt", set()) == {}
    with pytest.raises(SystemExit):
        doc_duyet(p, {"EXT-01-0004"})  # gõ nhầm image_id thì dừng
