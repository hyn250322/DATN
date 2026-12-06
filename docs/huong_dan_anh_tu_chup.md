# Hướng dẫn đặt ảnh tự chụp (dev/test)

## 1. Đặt ảnh (không cần đổi tên; ảnh gốc không bị sửa hay xóa)
```
data/own/trong_pham_vi/<class_id>/<phien_chup>/<ảnh>            # class_id theo data_meta/classes.csv (1..30)
data/own/trong_pham_vi/27/<phien_chup>/nguyen_qua/<ảnh>          # mít, sầu riêng (27, 28): BẮT BUỘC thư mục dạng ảnh
data/own/trong_pham_vi/27/<phien_chup>/mui/<ảnh>                 #   nguyen_qua | mui (lớp khác: tùy chọn cat_lat, nhieu_qua, khac)
data/own/ngoai_pham_vi/<phien_chup>/<mo_ta>/<ảnh>                # vd. ngoai_pham_vi/2026-11-02_cho-thu-duc/ca_phao/
```
- `<phien_chup>`: một nơi/lần chụp, tên **duy nhất toàn cục**, nên dạng `YYYY-MM-DD_noi-chup`. Cùng tên ở nhiều lớp
  = cùng một phiên → cả phiên luôn ở cùng phía dev hoặc test. Mỗi lớp ≥ 3 phiên (CLAUDE.md).
- Thư mục 30 lớp đã tạo sẵn (rỗng).
- Tùy chọn: `data/own/phien_chup.csv` (cột `phien_chup, nen, anh_sang, ghi_chu`: mặc định cho cả phiên) và
  `data/own/ghi_chu_anh.csv` (cột `duong_dan, dang_anh, nen, anh_sang, mo_ta_oos`; `duong_dan` tương đối từ `data/own`,
  dấu `/`). Lưu UTF-8.
- HEIC chưa đọc được (chưa cài thư viện): chuyển sang JPG trên điện thoại, hoặc báo để tôi hỏi cài `pillow-heif`.

## 2. Chạy
```
python -I src/ingest_own.py      # bản sạch -> data/processed/own/<image_id>.jpg + data_meta/own_metadata.csv
python -I src/split_own.py       # chia dev/test theo phiên (25% phiên dev, stratify lớp, seed 42) -> docs/own_split_report.md
```
- Bản sạch: xoay theo EXIF, JPEG q95, EXIF chỉ giữ ngày giờ + hãng/đời máy (GPS và mọi thứ khác bị bỏ). **Ảnh gốc
  trong data/own vẫn còn GPS** — data/ không commit; tự xóa nếu cần.
- Ảnh gần trùng ảnh công khai (pHash ≤ 6), trùng byte, hoặc gần trùng ảnh ở phiên khác được ghi trạng thái, không chia.
- Thêm ảnh sau: chạy lại hai lệnh; ảnh/phiên cũ giữ image_id và phía đã chia, chỉ phiên mới được chia.

## 3. Khóa test
- Ảnh `split_own = test` (cả bản sạch lẫn bản gốc, và bản sao trùng byte) bị từ chối ở mọi script đọc ảnh
  (`data_common.ImageRows`) và ở `own_data.load_own("test")`.
- Chỉ `src/eval_test.py --confirm-final --threshold_name <ngưỡng đã chốt>` được đọc, **một lần cho mỗi checkpoint**
  (ghi `data_meta/test_runs.csv`). Kiểm thử: `tests/test_own.py`.
