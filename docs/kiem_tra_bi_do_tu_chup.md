# Kiểm tra định tính: 8 ảnh bí đỏ tự chụp (v1, v2, v3)

Giả thuyết dưới đây do Claude ghi lúc 2026-12-09 ≈ 04:30, TRƯỚC khi có ảnh tự chụp trên máy (data/own trống) và
TRƯỚC khi có model v3. Chưa ai xem dự đoán của model nào trên các ảnh này. Người dùng có thể sửa / bổ sung giả thuyết
trước khi chạy; mọi sửa đổi sau thời điểm có kết quả phải ghi rõ.

Đây là kiểm tra định tính (8 ảnh), không phải đánh giá: không tính CI, không dùng để chọn model hay ngưỡng.

## Cơ sở (kiểm tra thành phần train lớp 7, 2026-12-09; runs/kiem_tra_bi_do/, src/kiem_tra_bi_do.py)

- Train cũ (v1): 797 ảnh, chỉ từ 2 bộ S4/S6. Mẫu 120 ảnh: (b) tròn vỏ xám xanh/nâu có múi 64, (d) vỏ xanh sọc/vằn 34,
  (e) đã cắt 21, (a) bí ngô cam phương Tây 0, (c) bí hồ lô/butternut 0.
- Bổ sung v2 (114 ảnh): (a) 54, (b) 17, (c) 7, (d) 4, (e) 6, (f) khác 26.
- Bổ sung v3: butternut / bí hồ lô (C. moschata) + bí tròn kiểu kabocha, không thêm bí cam Halloween (v3_log mục 1).

## Giả thuyết (theo kiểu ảnh)

1. Bí đỏ tròn vỏ xanh / xám xanh có múi (giống bí Việt phổ biến): cả v1, v2, v3 nhận đúng phần lớn, vì train cũ
   đã nhiều kiểu này.
2. Bí hồ lô / butternut (thắt eo, vỏ vàng cam nhạt): v1 hay sai (train cũ không có ảnh kiểu này; dễ bị đoán sang
   bầu, đu đủ, khoai lang hoặc xoài); v2 khá hơn một ít (7 ảnh butternut); v3 tốt nhất.
3. Bí vỏ cam/vàng tròn: v1 hay sai (v1 trên test_v2 nhầm bí đỏ → hành tây, cà chua, cam); v2 và v3 tốt hơn.
4. Bí đã cắt / miếng (ruột vàng cam): v1, v2, v3 tương đương (train cũ có ~18% ảnh cắt).
5. Mức tin cậy: với ảnh kiểu 2–3, nếu v1 sai thì phần lớn rơi vào "có thể là" hoặc "từ chối" hơn là "chấp nhận" sai
   (ngưỡng t_cao cao, 0,991).

## Cách chạy (bước 7)

Mỗi model dùng T, t_cao, t_thap của chính nó (thresholds.json / thresholds_v2.json / thresholds_v3.json); ghi top-1,
top-3, MSP, mức (chấp nhận / có thể là / từ chối) cho từng ảnh, kèm kiểu ảnh (gán bằng mắt TRƯỚC khi xem dự đoán).

## Kết quả

Chưa chạy: chưa có 8 ảnh tự chụp trên máy. Kiểm lại 2026-12-09 ≈ 17:15 (sau khi có model v3, bước 7 prompt v3): data/own vẫn trống → vẫn chưa chạy.
