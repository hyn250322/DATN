"""Xuất các bảng của app/assets/db/nutrition.sqlite ra app/test/fixtures/nutrition_db.json (dữ liệu thật cho test Dart,
vì test Dart trên máy tính không mở được sqflite). Chạy lại sau mỗi lần build_nutrition_db + sync_app_assets.

Chạy: python -I src/dump_app_fixture.py
"""
import json
import sqlite3
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DB = ROOT / "app/assets/db/nutrition.sqlite"
OUT = ROOT / "app/test/fixtures/nutrition_db.json"
BANG = ["lop", "chat", "chat_dinh_duong", "khuyen_nghi_tham_chieu", "khuyen_nghi_loai_tru", "chat_thong_tin"]


def main():
    c = sqlite3.connect(DB)
    c.row_factory = sqlite3.Row
    d = {b: [dict(r) for r in c.execute(f"SELECT * FROM {b} ORDER BY rowid")] for b in BANG}
    OUT.write_text(json.dumps(d, ensure_ascii=False, indent=0) + "\n", encoding="utf-8")
    print({b: len(v) for b, v in d.items()}, "->", OUT.relative_to(ROOT))


if __name__ == "__main__":
    main()
