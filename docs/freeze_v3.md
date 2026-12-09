# Freeze mô hình v3

Trạng thái: **ĐÓNG BĂNG 2026-12-09** (prompt "v3 — vòng cuối", nhật ký docs/v3_log.md). **Dùng trong app 1.2.0**: quy tắc chọn model chốt trước (v3_log mục 4, ghi trước khi có số v3 và trước test_v2) cho kết quả chọn v3. Trên dev_ext: top-1 0,8516 ≥ 0,8252, (a)+(b) 75,27% ≥ 72,73%, OOS lọt 49,12% ≤ 53,25%. Model v1, v2, docs/freeze.md, docs/freeze_v2.md, test_ext không bị thay đổi.

## 1. Định danh

| Mục | Giá trị |
|---|---|
| Tên run | `v3-aug-manh-bo-sung` |
| Kiến trúc | `mobilenetv3_large_100.ra_in1k` (timm), 30 lớp, epoch tốt nhất 15/15 |
| SHA-256 `runs/v3-aug-manh-bo-sung/best.pt` | `380c32c8fbac15bd3f30c9fb4e8b96f625984f6365687d1894964849031d3ed6` |
| Tệp xuất | `model_v3/v3-aug-manh-bo-sung_fp32.tflite` (LiteRT FP32, 17,052,028 byte) |
| SHA-256 `.tflite` | `d7de15a67dc842e8f4babe904742e7460f9cae4b9d85b4ca8d4e337c7f5a1444` |
| SHA-256 `data_meta/thresholds_v3.json` | `764fcec813834bc6f027d11d2d1dd12550bfa509345de18246d2ab526632c47b` |
| SHA-256 `model_v3/model_config.json` | `b282ed1ee1eb45c9216b51cdab3e229c9e4200467762b344b52f6f2b48bf44ff` (config 3.0.0, tệp làm việc LF) |
| SHA-256 `model_v3/labels.csv` | `069e45f784186e04ab9503913c325c959dd7c979cbdb95e183a287dc5d0bac8e` (giống model/labels.csv của v1, model_v2) |
| SHA-256 `data_meta/v3_train_tong.csv` | `aff216d541c97e3356b54a5168bdffd6f1ad95a8e56058832b012880ec8f215d` (1562 ảnh bổ sung = 1212 v2 + 350 v3) |
| SHA-256 `data_meta/v3_train_extra.csv` | `71b2227da13e95d73bd21a9085b84f7c483907cf1274c9f8fd91d85346aec8d7` (2747 ứng viên v3, 350 ok) |
| Khóa test_v2 | docs/test_v2_lock.md, SHA-256 danh sách `f3bf724a068bd353cca8dc7b82bfe4c777a912c8c092b5355e6be6e95a3902cc` |
| Commit chứa mã + ngưỡng + config đã đóng băng | commit ghi tệp này (xem `git log -- docs/freeze_v3.md`) |

`runs/` và `*.tflite` không nằm trong git; các SHA-256 trên là cách đối chiếu tệp.

## 2. Huấn luyện (chi tiết `runs/v3-aug-manh-bo-sung/config.json`, `log.txt`)

- Cấu hình giống hệt v2 (B1): seed 42, 15 epoch, early stopping patience 4, batch 64, AdamW lr 0.0005 wd 0.05, label smoothing 0.1, aug `manh`, cap 800 ảnh/lớp/epoch, 224 px.
- Train = train cũ (như v1) + `--extra_csv data_meta/v3_train_tong.csv`. Tệp này gồm ảnh bổ sung v2 trừ 4 ảnh nhiễu (V2W-07-0165, V2I-07-0186, V2W-07-0008, V2W-07-0155) và 350 ảnh bổ sung v3 từ Wikimedia, iNaturalist, Openverse/Flickr: bí đỏ 80, củ cải trắng 59, khoai lang 52, rau muống 45, nhãn 30, vải 84.
- Log: train=26418, n_train mỗi epoch 20240. val_sạch như cũ (5007 ảnh).
- Ảnh v3 đã loại mọi tác giả có trong test_v2/test_ext/dev_ext và lọc trùng (pHash ≤ 6, cosine ≥ 0,95) với mọi tập đánh giá (docs/v3_log.md mục 1).
- Kaggle kernel Private `datn-b-v3-aug-manh-bo-sung` (phiên bản 2; phiên bản 1 lỗi ở cell dò thư mục, xem v3_log mục 2), Tesla T4, 4510 s. python 3.13.16, torch 2.11.0+cu130, torchvision 0.26.0+cu130, timm 1.0.30, numpy 2.1.3.
- val_sạch: top-1 0,9776 (v2 0,9784), top-3 0,9932, macro-F1 0,9753.

## 3. Hiệu chỉnh và ngưỡng (msp = max softmax(logits / T) trên 30 lớp)

Cùng mã và quy tắc như v1/v2 (`src/eval_dev_ext.py`).

| Mục | Giá trị (nguyên độ chính xác, không làm tròn) |
|---|---|
| T (khớp trên toàn bộ val_sạch) | `0.5920504356133724` (≈ 0,59) |
| t_cao (≥ → chấp nhận, hiện top-1) | `0.9906945836700846` |
| t_thap (≥ → "có thể là", hiện top-3; < → từ chối) | `0.873337004208445` |
| can_bang 2 mức (chỉ tham khảo) | `0.9867584073955029` |

Quy tắc chọn t_cao, t_thap:
- OOS chấp nhận thẳng ≤ 15% (trọng số nhóm);
- OOS lọt (chấp nhận + có thể là) ≤ 50% (trọng số nhóm);
- trong các ngưỡng thỏa hai điều trên, lấy ngưỡng cho (a)+(b) trong phạm vi lớn nhất;
- chọn trên CHÍNH dev_ext.

Số trên dev_ext tại ngưỡng này (lạc quan vì chọn trên chính dev_ext):
- Trong phạm vi (182 ảnh):
  - (a) chấp nhận đúng 47.8%; chấp nhận sai 0.0%;
  - (b) có thể là, đúng trong top-3 27.5%;
  - từ chối 24.2%;
  - (a)+(b) 75.3%.
- Ngoài phạm vi (51 ảnh, trọng số nhóm): chấp nhận 4.4%, có thể là 44.7%, từ chối 50.9%.
- Phân loại dev_ext: top-1 0,8516 [0,797; 0,896], top-3 0,9286, macro-F1 0,8454; ECE sau T 0,071; AUROC msp 0,783.

## 4. Tiền xử lý (như v1/v2, đọc từ `model_v3/model_config.json`)

1. Xoay theo EXIF (True), chuyển RGB.
2. Resize cạnh ngắn về 256 px, nội suy bicubic; cắt giữa (center) 224×224.
3. Chia 255 (thang [0.0, 1.0]), chuẩn hóa mean [0.485, 0.456, 0.406], std [0.229, 0.224, 0.225].
4. Đầu vào NCHW float32 [1, 3, 224, 224]; đầu ra logits [1, 30], thứ tự lớp = `thu_tu_lop` (class_id 1…30).

## 5. Xuất và kiểm tra bản xuất

- Xuất trên Kaggle: kernel Private `datn-b-export-v3`, CPU, không có ảnh; notebook `kaggle/export_v3.ipynb`.
  - Phiên bản công cụ: litert-torch 0.10.0, litert-converter 0.5.0, ai-edge-litert 2.3.0, torch 2.11.0+cpu, timm 1.0.30, numpy 2.1.3, python 3.13.18.
  - Kernel kiểm SHA-256 best.pt khớp config trước khi xuất. Lệch logit lớn nhất trên 8 tensor ngẫu nhiên: 5.48e-06.
- Kiểm tra trên máy (`src/verify_export.py --config model_v3/model_config.json`, ai-edge-litert 2.4.1, 1 luồng):

| Tập | n | trùng top-1 | ảnh lệch top-1 | trùng top-3 | lệch logit lớn nhất | lệch MSP lớn nhất | trùng quyết định 3 mức | top-1 PyTorch / .tflite |
|---|---|---|---|---|---|---|---|---|
| val_sach | 5007 | 100.00% | 0 | 100.00% | 5.9e-05 | 8.8e-06 | 100.00% | 0.9776 / 0.9776 |
| dev_ext | 233 | 100.00% | 0 | 100.00% | 1.3e-05 | 7.2e-06 | 100.00% | 0.8516 / 0.8516 |

- val_sạch: toàn bộ 5007 ảnh (`--data_roots data_meta/data_roots.json --n 0`).
- dev_ext: toàn bộ 233 ảnh (trong và ngoài phạm vi).
- Trễ CPU máy tính 1 luồng (trung vị, lần đo val_sạch): PyTorch 28.9 ms, .tflite 17.6 ms. Đây chưa phải số đo trên điện thoại.

Báo cáo: `docs/export_report_v3.md`, `docs/export_report_v3_dev_ext.md`. Logits hai bản: `runs/v3-aug-manh-bo-sung/export_verify/`. Không dùng test_ext / test_v2.

## 6. Ứng dụng

Tích hợp v3 vào app 1.2.0 (docs/v3_log.md mục 8). `src/sync_app_assets.py` (APP_MODEL_DIR = model_v3, APP_THRESHOLDS = data_meta/thresholds_v3.json); APK release versionName 1.2.0 (versionCode 4), SHA-256 `5cb92132ebce9bcc86b9a23e01cac8c18d949fd9456db76b5a694e34d8d72d99`.

## 7. Giới hạn

- T, t_cao, t_thap chọn trên dev_ext (182 ảnh trong phạm vi; 51 ảnh ngoài phạm vi / 19 nhóm), nên số dev_ext lạc quan.
- test_v2 đã dùng một lần để so v1–v2. Ở v2, người dùng chọn model cho app sau khi xem test_v2. Vì vậy test_v2 không còn hoàn toàn "chưa nhìn thấy" ở cấp quy trình.
- v3 được thiết kế dựa trên kiểm tra thành phần train và ảnh tự chụp, không dựa trên lỗi test_v2.
- Ảnh bổ sung v3 thiếu so với mức prompt ở 4 lớp: củ cải 59/60, khoai lang 52/60, rau muống 45/60, nhãn 30/60. Rau muống v3 chủ yếu là ảnh cây đang mọc, không có bó rau ở chợ.
- Chênh lệch v3 − v2 trên dev_ext đều có CI 95% chứa 0 (top-1 +1,6 [−2,7; +6,0]; (a)+(b) +0,5 [−4,9; +6,6]; OOS lọt +0,9 [−15,4; +18,4]).
- Từ chối ảnh ngoài phạm vi vẫn yếu: OOS lọt dev_ext 49,1%, AUROC msp 0,783.
