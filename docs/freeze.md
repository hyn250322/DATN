# Freeze mô hình chốt

Trạng thái: **ĐÃ DUYỆT** (người dùng, 2026-12-08). test_ext đã chạy **một lần** cho đúng bản này lúc 2026-12-08T00:11:06 (quy tắc 5; log `data_meta/test_runs.csv`, kết quả `docs/test_result.md`). Bản v1 không chỉnh gì thêm. Xem mục 8.

## 1. Định danh

| Mục | Giá trị |
|---|---|
| Tên run | `b1-aug-manh` (người dùng duyệt B1, 2026-12-07) |
| Kiến trúc | `mobilenetv3_large_100.ra_in1k` (timm), 30 lớp, epoch tốt nhất 15/15 |
| SHA-256 `runs/b1-aug-manh/best.pt` | `ce1e066f4a06f516689c5377940adadd3a733db6bd71105ed0fe794bd8b73c8e` |
| Tệp xuất | `model/b1-aug-manh_fp32.tflite` (LiteRT FP32, 17,052,028 byte) |
| SHA-256 `.tflite` | `a39ffd5968b0d95ff517a72a273c123f645a5947bcc18951df191571d2eebc95` |
| SHA-256 `data_meta/external_split.csv` | `b71cb9d60204db3aa25f5a844f682527faeeffa928d248259f453de8a2c49473` |
| SHA-256 `data_meta/thresholds.json` | `5093b936c7044c8f266dafb1de6d1051a5f7f001b1e1caec25ffa321741dc381` |
| SHA-256 `model/model_config.json` | `43bb60b56ba653b164f97402829aa659d9995353b4434cd2f983b418d027afd8` (config 1.0.0) |
| SHA-256 `model/labels.csv` | `069e45f784186e04ab9503913c325c959dd7c979cbdb95e183a287dc5d0bac8e` |
| Commit chứa mã + ngưỡng + config đã chốt | `3274339368368cc0735e0a747f328dacb688b942` |
| Thời điểm ghi | 2026-12-07 22:40:59 +0700 |

`runs/` và `*.tflite` không nằm trong git; hai SHA-256 trên là cách đối chiếu tệp.

## 2. Huấn luyện (tóm tắt, chi tiết `runs/b1-aug-manh/config.json`)

- seed 42, 15 epoch, early stopping patience 4, batch 64, AdamW lr 0.0005 wd 0.05, label smoothing 0.1, aug `manh`, cap 800 ảnh/lớp/epoch, 224 px.
- Kaggle Tesla T4, python 3.13.16, torch 2.11.0+cu130, torchvision 0.26.0+cu130, timm 1.0.30, numpy 2.1.3.

## 3. Hiệu chỉnh và ngưỡng (msp = max softmax(logits / T) trên 30 lớp)

| Mục | Giá trị (nguyên độ chính xác, không làm tròn) |
|---|---|
| T (khớp trên toàn bộ val_sạch) | `0.5753902475650094` (≈ 0,58) |
| t_cao (≥ → chấp nhận, hiện top-1) | `0.9909754256877116` |
| t_thap (≥ → "có thể là", hiện top-3; < → từ chối) | `0.7278133294702177` |
| can_bang 2 mức (chỉ tham khảo) | `0.9706864622622904` |

Quy tắc chọn t_cao, t_thap: OOS chấp nhận thẳng <= 15%, OOS lọt (chấp nhận + có thể là) <= 50% (trọng số nhóm); tối đa (a)+(b) trong phạm vi; chọn trên CHÍNH dev_ext.
Số trên dev_ext tại ngưỡng này (lạc quan vì chọn trên chính dev_ext):
- trong phạm vi (182 ảnh): (a) chấp nhận đúng 36.8%, (b) có thể là và đúng trong top-3 41.8%, từ chối 17.6%;
- ngoài phạm vi (51 ảnh, trọng số nhóm): chấp nhận 13.6%, có thể là 36.4%, từ chối 50.0%.

## 4. Tiền xử lý (app phải đọc từ `model/model_config.json`)

1. Xoay theo EXIF (True), chuyển RGB.
2. Resize cạnh ngắn về 256 px, nội suy bicubic; cắt giữa (center) 224×224.
3. Chia 255 (thang [0.0, 1.0]), chuẩn hóa mean [0.485, 0.456, 0.406], std [0.229, 0.224, 0.225].
4. Đầu vào NCHW float32 [1, 3, 224, 224]; đầu ra logits [1, 30], thứ tự lớp = `thu_tu_lop` (class_id 1…30).

## 5. Xuất và kiểm tra bản xuất

- Xuất trên Kaggle (kernel Private `datn-b-export-b1`, CPU, không có ảnh): litert-torch 0.10.0, litert-converter 0.5.0, ai-edge-litert 2.3.0, torch 2.11.0+cpu, timm 1.0.30, numpy 2.1.3, python 3.13.18.
- Kiểm tra trên máy (`src/verify_export.py`, ai-edge-litert 2.4.1, torch 2.9.1+cpu, timm 1.0.30, 1 luồng):

| Tập | n | trùng top-1 | ảnh lệch top-1 | trùng top-3 | lệch logit lớn nhất | lệch MSP lớn nhất | trùng quyết định 3 mức | top-1 PyTorch / .tflite |
|---|---|---|---|---|---|---|---|---|
| val_sach | 5007 | 100.00% | 0 | 100.00% | 1.89e-05 | 1.21e-05 | 100.00% | 0.9780 / 0.9780 |
| dev_ext | 233 | 100.00% | 0 | 100.00% | 1.14e-05 | 3.25e-06 | 100.00% | 0.7967 / 0.7967 |

val_sạch: toàn bộ 5007 ảnh; dev_ext: toàn bộ 233 ảnh (trong + ngoài phạm vi). Không dùng test_ext. Báo cáo: `docs/export_report.md`, `docs/export_report_dev_ext.md`; logits hai bản: `runs/b1-aug-manh/export_verify/`.
Trễ CPU máy tính 1 luồng (trung vị): PyTorch 54.2 ms, .tflite 25.0 ms (chưa phải điện thoại).

## 6. Ứng dụng

- Runtime trong app: `flutter_litert` 3.9.4 (app/pubspec.lock).
- ~~Chưa đồng bộ~~ → **Đã đồng bộ 2026-12-08 (app 1.0.0)** bằng `src/sync_app_assets.py`: `app/assets/model/` có `b1-aug-manh_fp32.tflite` (SHA-256 `a39ffd59…`), `model_config.json` (`43bb60b5…`), `labels.csv` (`069e45f7…`), đúng bảng mục 1. Trước khi chép, script kiểm `nhiet_do_T`, `che_do_3_muc.t_cao/t_thap` của config bằng đúng `data_meta/thresholds.json` (lệch thì dừng). App quyết định theo chế độ 3 mức (`lib/classify/decision.dart`); `can_bang` không còn dùng.
- Kiểm tra (2026-12-08): logic 3 mức của Dart khớp Python trên logits của toàn bộ 233 ảnh dev_ext (test `app/test/decision_test.dart`, fixture `src/xuat_fixture_ba_muc.py`); trên điện thoại Xiaomi 2406APNFAG, 12 ảnh dev_ext (4 mỗi mức) chạy tiền xử lý Dart + LiteRT trong app trùng mức 12/12 và top-1 12/12 với Python (`docs/device_check_report.md`). Không dùng test_ext.

## 7. Giới hạn

- T, t_cao, t_thap chọn trên dev_ext (182 ảnh trong phạm vi, 51 ảnh ngoài phạm vi / 19 nhóm), và dev_ext cũng dùng để chọn giữa baseline / B1 / B2 → mọi số dev_ext ở đây lạc quan. Số không thiên lệch: test_ext (Phần C), chạy một lần.
- Theo docs/model_comparison.md mục 9: AUROC từ chối trên dev_ext của B1 = 0.731 (msp); khoảng một nửa ảnh ngoài phạm vi vẫn lọt vào "chấp nhận" hoặc "có thể là".

## 8. Sau kiểm thử

- Kết quả test_ext của v1 đã chốt (top-1 0,746); không chỉnh gì thêm cho model v1 (người dùng, 2026-12-08).
- **Mở xem ảnh test_ext để phân tích lỗi: 2026-12-08 01:34:31 +0700** (`src/contact_sheet_loi.py`, người dùng cho phép). Chỉ đọc `predictions.csv` + `logits.npz` đã lưu, không chạy lại model. Kết quả: `runs/b1-aug-manh/test_ext/loi/` (28 contact sheet + `danh_sach.csv`).
- Từ thời điểm trên, test_ext không còn là tập kiểm thử chưa nhìn thấy: **không dùng ảnh test_ext cho train hay chọn ngưỡng**, và **mọi mô hình sau v1 phải đánh giá trên một tập test mới** (không dùng test_ext để báo kết quả cuối).
