# So tiền xử lý Dart với Python

Sinh bởi `src/check_app_preprocess.py`. 300 ảnh val_sạch (trong 5007), seed 42; không dùng test. Cả hai tensor chạy qua cùng `best.pt` (PyTorch) nên bảng này chỉ đo ảnh hưởng của giải mã và tiền xử lý. Dart chạy trên máy tính, chưa đo trên điện thoại.

| Chỉ số | Giá trị |
|---|---|
| Trùng top-1 Dart/Python | 100.00% (lệch 0 ảnh) |
| top-1 đúng: Python / Dart | 0.9767 / 0.9767 |
| Trùng quyết định ở ngưỡng 0.9961 | 99.00% (lệch 3 ảnh) |
| Tỉ lệ chấp nhận: Python / Dart | 0.8167 / 0.8200 |
| Lệch MSP: trung bình / lớn nhất | 0.002418 / 0.108023 |
| Lệch tensor sau chuẩn hóa: trung bình / trung vị của max theo ảnh / lớn nhất | 0.016590 / 0.4009 / 1.2723 |
| Ảnh có EXIF xoay trong mẫu | 1 |

Cặp dễ nhầm trên mẫu (chỉ để so hai đường tiền xử lý, không phải đánh giá mô hình):

| Nhóm | Python (nhầm trong nhóm / n) | Dart |
|---|---|---|
| bông cải xanh–súp lơ | 1/31 | 1/31 |
| bầu–dưa leo | 0/15 | 0/15 |
| chôm chôm–vải | 1/23 | 1/23 |
| mít–sầu riêng | 0/19 | 0/19 |
| nhãn–vải | 0/19 | 0/19 |
