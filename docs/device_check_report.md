# Kiểm tra trên điện thoại thật

Sinh bởi `src/device_check.py`. Máy: **Xiaomi 2406APNFAG**, Android 16 (SDK 36), ABI arm64-v8a, SoC Mediatek MT6897 (mt6897), 8 lõi, page size 4096. APK `app-debug.apk` (Flutter debug, `app/tool/device_check.dart`), model `b1-aug-manh_fp32.tflite`, LiteRT 4 luồng như app. Tham chiếu Python: `best.pt` chạy PyTorch CPU (không phải LiteRT). Không dùng ảnh test.

## Nạp model

Classifier.load (kiểm tra kiểu và shape vào/ra theo config): thành công, 98.9 ms.

## 12 ảnh dev_ext: chế độ 3 mức trong app so với Python (không dùng test_ext)

Ngưỡng từ config (chép từ thresholds.json): t_cao 0.9909754256877116, t_thap 0.7278133294702177, T 0.5753902475650094. muc_app = decide() của app trên logits máy; muc_py = cùng công thức trên logits PyTorch (tensor Python).

| Mục | image_id | nhãn (chỉ số 0–29; -1 = ngoài phạm vi) | top-1 Python / máy | MSP Python / máy | mức Python | mức app | trùng |
|---|---|---|---|---|---|---|---|
| dev_0 | EXT-18-0022 | 17 | 17 / 17 | 0.997155 / 0.997048 | nhan | nhan | có |
| dev_1 | EXT-02-0030 | 1 | 1 / 1 | 0.994279 / 0.994531 | nhan | nhan | có |
| dev_2 | EXT-25-0025 | 24 | 24 / 24 | 0.996752 / 0.996875 | nhan | nhan | có |
| dev_3 | EXT-27-0014 | 26 | 26 / 26 | 0.999147 / 0.999147 | nhan | nhan | có |
| dev_4 | EXT-26-0003 | 25 | 25 / 25 | 0.989941 / 0.989878 | coTheLa | coTheLa | có |
| dev_5 | EXT-08-0003 | 7 | 16 / 16 | 0.911294 / 0.910654 | coTheLa | coTheLa | có |
| dev_6 | EXT-03-0029 | 2 | 19 / 19 | 0.926962 / 0.924925 | coTheLa | coTheLa | có |
| dev_7 | EXT-20-0008 | 19 | 19 / 19 | 0.983594 / 0.984749 | coTheLa | coTheLa | có |
| dev_8 | EXT-OOS-0080 | -1 | 8 / 8 | 0.721462 / 0.713379 | tuChoi | tuChoi | có |
| dev_9 | EXT-28-0004 | 27 | 26 / 26 | 0.705297 / 0.705599 | tuChoi | tuChoi | có |
| dev_10 | EXT-OOS-0117 | -1 | 22 / 22 | 0.708963 / 0.717166 | tuChoi | tuChoi | có |
| dev_11 | EXT-14-0008 | 13 | 5 / 5 | 0.390095 / 0.374333 | tuChoi | tuChoi | có |

Trùng mức 3 mức: **12/12**; trùng top-1: 12/12; lệch MSP lớn nhất 1.58e-02.

## Tóm tắt trên 5 ảnh val_sạch (seed 42)

| Chỉ số | Giá trị |
|---|---|
| App (tiền xử lý Dart + LiteRT trên máy) trùng top-1 với Python | 5/5 |
| Trùng quyết định từ chối ở ngưỡng 0.9707 | 5/5 |
| Top-1 đúng nhãn: Python / app | 5/5 / 5/5 |
| Chấp nhận: Python / app | 4 / 4 |
| Lệch tensor Dart–Python lớn nhất: 5 ảnh đầu / cả 5 ảnh | 0.7146 / 0.7146 |
| Lệch tensor TB lớn nhất (theo ảnh) | 0.028372 |
| Ảnh lệch tensor 0 / có lệch | 1 / 4 |
| Lệch MSP lớn nhất | 0.014189 |
| Cùng tensor Python, LiteRT trên máy so với PyTorch: lệch logit lớn nhất | 0.000002 (trùng top-1 5/5) |

Ảnh lệch top-1 hoặc quyết định: không có

## Logits: cùng tensor đầu vào (Python tạo), model trên máy so với PyTorch

| Mục | lệch logit lớn nhất | top-1 Python / máy | MSP Python / máy | trùng quyết định |
|---|---|---|---|---|
| chuan_0 | 0.000003 | 17 / 17 | 0.170144 / 0.170144 | có |
| chuan_ngau_nhien | 0.000004 | 11 / 11 | 0.180351 / 0.180351 | có |
| tong_hop_py | 0.000001 | 17 / 17 | 0.504393 / 0.504393 | có |
| val_0_py | 0.000002 | 7 / 7 | 0.995144 / 0.995144 | có |
| val_1_py | 0.000002 | 18 / 18 | 0.998430 / 0.998430 | có |
| val_2_py | 0.000001 | 5 / 5 | 0.994634 / 0.994634 | có |
| val_3_py | 0.000002 | 8 / 8 | 0.997851 / 0.997851 | có |
| val_4_py | 0.000002 | 17 / 17 | 0.802678 / 0.802678 | có |
| dev_0_py | 0.000001 | 17 / 17 | 0.997155 / 0.997155 | có |
| dev_1_py | 0.000003 | 1 / 1 | 0.994279 / 0.994279 | có |
| dev_2_py | 0.000002 | 24 / 24 | 0.996752 / 0.996752 | có |
| dev_3_py | 0.000002 | 26 / 26 | 0.999147 / 0.999147 | có |
| dev_4_py | 0.000003 | 25 / 25 | 0.989941 / 0.989941 | có |
| dev_5_py | 0.000002 | 16 / 16 | 0.911294 / 0.911294 | có |
| dev_6_py | 0.000003 | 19 / 19 | 0.926962 / 0.926962 | có |
| dev_7_py | 0.000003 | 19 / 19 | 0.983594 / 0.983594 | có |
| dev_8_py | 0.000003 | 8 / 8 | 0.721462 / 0.721463 | có |
| dev_9_py | 0.000004 | 26 / 26 | 0.705297 / 0.705298 | có |
| dev_10_py | 0.000003 | 22 / 22 | 0.708963 / 0.708963 | có |
| dev_11_py | 0.000004 | 5 / 5 | 0.390095 / 0.390096 | có |

## Ảnh: tiền xử lý Dart trên máy + model trên máy, so với tiền xử lý Python + PyTorch

| Mục | image_id | nhãn đúng | top-1 Python / máy | lệch logit max | lệch tensor TB / max | MSP Python / máy | trùng quyết định | tiền xử lý trên máy (ms) |
|---|---|---|---|---|---|---|---|---|
| tong_hop | tổng hợp PNG | — | 17 / 17 | 0.000001 | 0.000000 / 0.0000 | 0.504393 / 0.504393 | có | 129 |
| val_0 | S4-006656 | 7 | 7 / 7 | 0.068594 | 0.014992 / 0.3486 | 0.995144 / 0.995417 | có | 100 |
| val_1 | S12-001347 | 18 | 18 / 18 | 0.000002 | 0.000000 / 0.0000 | 0.998430 / 0.998430 | có | 47 |
| val_2 | S6-006961 | 5 | 5 / 5 | 0.034582 | 0.007894 / 0.2789 | 0.994634 / 0.994546 | có | 35 |
| val_3 | S6-004646 | 8 | 8 / 8 | 0.031098 | 0.027284 / 0.7146 | 0.997851 / 0.997853 | có | 20 |
| val_4 | S6-001898 | 17 | 17 / 17 | 0.064063 | 0.028372 / 0.6336 | 0.802678 / 0.816867 | có | 24 |
| dev_0 | EXT-18-0022 | 17 | 17 / 17 | 0.034438 | 0.008268 / 0.1220 | 0.997155 / 0.997048 | có | 98 |
| dev_1 | EXT-02-0030 | 1 | 1 / 1 | 0.024225 | 0.008503 / 0.0871 | 0.994279 / 0.994531 | có | 62 |
| dev_2 | EXT-25-0025 | 24 | 24 / 24 | 0.020990 | 0.008822 / 0.0697 | 0.996752 / 0.996875 | có | 94 |
| dev_3 | EXT-27-0014 | 26 | 26 / 26 | 0.000002 | 0.000000 / 0.0000 | 0.999147 / 0.999147 | có | 63 |
| dev_4 | EXT-26-0003 | 25 | 25 / 25 | 0.032552 | 0.010764 / 0.2092 | 0.989941 / 0.989878 | có | 74 |
| dev_5 | EXT-08-0003 | 7 | 16 / 16 | 0.033328 | 0.007517 / 0.0523 | 0.911294 / 0.910654 | có | 124 |
| dev_6 | EXT-03-0029 | 2 | 19 / 19 | 0.034635 | 0.007055 / 0.0523 | 0.926962 / 0.924925 | có | 110 |
| dev_7 | EXT-20-0008 | 19 | 19 / 19 | 0.096628 | 0.011214 / 0.2789 | 0.983594 / 0.984749 | có | 77 |
| dev_8 | EXT-OOS-0080 | -1 | 8 / 8 | 0.049504 | 0.009298 / 0.1046 | 0.721462 / 0.713379 | có | 83 |
| dev_9 | EXT-28-0004 | 27 | 26 / 26 | 0.051661 | 0.009704 / 0.1917 | 0.705297 / 0.705599 | có | 75 |
| dev_10 | EXT-OOS-0117 | -1 | 22 / 22 | 0.055511 | 0.008887 / 0.0697 | 0.708963 / 0.717166 | có | 83 |
| dev_11 | EXT-14-0008 | 13 | 5 / 5 | 0.060170 | 0.008806 / 0.2092 | 0.390095 / 0.374333 | có | 70 |

## Độ trễ suy luận trên máy (50 lần sau 5 lần khởi động; Classifier.logits qua IsolateInterpreter, không gồm tiền xử lý)

TB 47.57 ± 7.40 ms; trung vị 50.98; p90 54.19; min 31.80; max 56.96.

## SQLite trên máy (sqflite) so với sqlite3 Python, cùng tệp CSDL

CSDL sha256 102940635e11…

| Kiểm tra | Trùng |
|---|---|
| SQL `dem_lop` | có |
| SQL `lop_9_10` | có |
| SQL `chat_lop_9` | có |
| SQL `giau_vit_c` | có |
| SQL `khuyen_nghi` | có |
| SQL `thong_tin` | có |
| tìm "bông cải" -> ['9', '10'] | có |
| tìm "bong cai" -> ['9', '10'] | có |
| tìm "súp lơ" -> ['9', '10'] | có |
| tìm "broccoli" -> ['9'] | có |
| tìm "cải" -> ['8', '9', '10', '15'] | có |
| tìm "xyz" -> [] | có |
| thẻ dinh dưỡng lớp 9 | có |
| thẻ dinh dưỡng lớp 10 | có |
| thẻ dinh dưỡng lớp 28 | có |

## Xếp hạng, năng lượng tra cứu, rau quả hôm nay (SQL thật trên máy)

| Kiểm tra | Trùng |
|---|---|
| xếp hạng nang_luong (30 loại) | có |
| xếp hạng chat_dam (30 loại) | có |
| xếp hạng chat_beo (24 loại) | có |
| xếp hạng chat_bot_duong (30 loại) | có |
| xếp hạng chat_xo (28 loại) | có |
| xếp hạng vit_a_rae (23 loại) | có |
| xếp hạng beta_caroten (24 loại) | có |
| xếp hạng vit_b6 (23 loại) | có |
| xếp hạng folat (23 loại) | có |
| xếp hạng vit_c (29 loại) | có |
| xếp hạng vit_e (17 loại) | có |
| xếp hạng vit_k (17 loại) | có |
| xếp hạng kali (28 loại) | có |
| xếp hạng magie (27 loại) | có |
| xếp hạng sat (30 loại) | có |
| xếp hạng canxi (30 loại) | có |
| xếp hạng kem (27 loại) | có |
| xếp hạng mangan (26 loại) | có |
| xếp hạng dong (27 loại) | có |
| xếp hạng natri (28 loại) | có |
| xếp hạng nuoc (30 loại) | có |
| năng lượng trong danh sách tra cứu (30 loại) | có |
| an_uong: thêm 150 g (lịch sử 3) + 100,5 g -> tổng 250.5, theo lịch sử {'3': 150.0} | có |

## Lịch sử (sqflite thật trên máy, thư mục riêng)

Thêm 2 mục -> 2 mục, mới nhất trước (id [2, 1]), chấp nhận [False, True], MSP [0.243, 0.9999]; top-3 mục cũ ['8:0.9999', '22:0.00001', '10:0.000001']; ảnh gốc trùng byte: True; ảnh thu nhỏ [16880, 16880] byte; đuôi ['png', 'jpg']; phiên bản model 1.0.0. Xóa 1 -> còn 1 (tệp của mục đã xóa còn: False); xóa hết -> 0 (thư mục ảnh còn: False). **ĐẠT**.

Chỉ 5 ảnh val nên không phải đánh giá độ chính xác; chỉ kiểm tra app trên máy cho cùng kết quả với Python.
