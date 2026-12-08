# Freeze mô hình v2

Trạng thái: **ĐÓNG BĂNG 2026-12-09** (prompt "Làm trọn v2 tự động…", nhật ký docs/v2_log.md). **Không dùng trong app**: quy tắc chọn model chốt trước (v2_log mục 5) cho kết quả giữ v1 vì (a)+(b) trên dev_ext của v2 (74,73%) thấp hơn v1 (78,57%), dù top-1 cao hơn (0,8352 so với 0,7967). Bản này đóng băng để chạy test_v2 một lần và báo cáo. Model v1, docs/freeze.md và test_ext không bị thay đổi.

## 1. Định danh

| Mục | Giá trị |
|---|---|
| Tên run | `v2-aug-manh-bo-sung` |
| Kiến trúc | `mobilenetv3_large_100.ra_in1k` (timm), 30 lớp, epoch tốt nhất 15/15 |
| SHA-256 `runs/v2-aug-manh-bo-sung/best.pt` | `d8b926ce39aebc4a978a2e44917b982e45f9ed2e588ace2dd044f7d1660f31b8` |
| Tệp xuất | `model_v2/v2-aug-manh-bo-sung_fp32.tflite` (LiteRT FP32, 17,052,028 byte) |
| SHA-256 `.tflite` | `6d473b30de89af8b75ecf17293df9002f6f1e46a9f626523404cb1f89cf79ab1` |
| SHA-256 `data_meta/thresholds_v2.json` | `c6de127208907a9f68ac630a08763f6a8c0b743f1ae364b30ca883e1f98f2979` |
| SHA-256 `model_v2/model_config.json` | `1e400bf7a610eb2f2f3dc5ffb810a0594bad55d97dd026ad2d6abdfa971710bf` (config 2.0.0, tệp làm việc LF) |
| SHA-256 `model_v2/labels.csv` | `069e45f784186e04ab9503913c325c959dd7c979cbdb95e183a287dc5d0bac8e` (giống model/labels.csv của v1) |
| SHA-256 `data_meta/v2_train_extra.csv` | `c863c843fc15f9b22d09068cb0676bcda30855a66218ddc7011476f8deb858a5` (1216 ảnh ok) |
| Khóa test_v2 | docs/test_v2_lock.md, SHA-256 danh sách `f3bf724a068bd353cca8dc7b82bfe4c777a912c8c092b5355e6be6e95a3902cc` (khóa 2026-12-08 12:07, trước khi chọn ảnh train bổ sung) |
| Commit chứa mã + ngưỡng + config đã đóng băng | commit ghi tệp này (xem `git log -- docs/freeze_v2.md`) |

`runs/` và `*.tflite` không nằm trong git; các SHA-256 trên là cách đối chiếu tệp.

## 2. Huấn luyện (chi tiết `runs/v2-aug-manh-bo-sung/config.json`, `log.txt`)

- Cấu hình B1 giữ nguyên: seed 42, 15 epoch, early stopping patience 4, batch 64, AdamW lr 0.0005 wd 0.05, label smoothing 0.1, aug `manh`, cap 800 ảnh/lớp/epoch, 224 px.
- Train = train cũ (như v1) + 1216 ảnh bổ sung Wikimedia/iNaturalist (`--extra_csv data_meta/v2_train_extra.csv`; log: `bo_sung_v2=1216`, n_train mỗi epoch 20084 so với 19524 của v1). val_sạch như cũ (5007 ảnh).
- Kaggle kernel Private `datn-b-v2-aug-manh-bo-sung` (phiên bản 2, người dùng bấm chạy trên web), Tesla T4, 4073 s. python 3.13.16, torch 2.11.0+cu130, torchvision 0.26.0+cu130, timm 1.0.30, numpy 2.1.3.
- val_sạch: top-1 0,9784 (v1 0,9780), top-3 0,9936, macro-F1 0,9762.

## 3. Hiệu chỉnh và ngưỡng (msp = max softmax(logits / T) trên 30 lớp)

Cùng mã và quy tắc như v1 (`src/eval_dev_ext.py`).

| Mục | Giá trị (nguyên độ chính xác, không làm tròn) |
|---|---|
| T (khớp trên toàn bộ val_sạch) | `0.609796371769193` (≈ 0,61) |
| t_cao (≥ → chấp nhận, hiện top-1) | `0.9927839854064561` |
| t_thap (≥ → "có thể là", hiện top-3; < → từ chối) | `0.8597313822648258` |
| can_bang 2 mức (chỉ tham khảo) | `0.9805342768825652` |

Quy tắc chọn t_cao, t_thap: OOS chấp nhận thẳng ≤ 15%, OOS lọt (chấp nhận + có thể là) ≤ 50% (trọng số nhóm); tối đa (a)+(b) trong phạm vi; chọn trên CHÍNH dev_ext.
Số trên dev_ext tại ngưỡng này (lạc quan vì chọn trên chính dev_ext):
- trong phạm vi (182 ảnh): (a) chấp nhận đúng 39.0%, chấp nhận sai 0.0%, (b) có thể là và đúng trong top-3 35.7%, từ chối 24.7%; (a)+(b) 74.7%;
- ngoài phạm vi (51 ảnh, trọng số nhóm): chấp nhận 9.2%, có thể là 39.0%, từ chối 51.8%.
- Phân loại dev_ext: top-1 0,8352 [0,780; 0,885], top-3 0,9286, macro-F1 0,8309; ECE sau T 0,071; AUROC msp 0,726.

## 4. Tiền xử lý (như v1, đọc từ `model_v2/model_config.json`)

1. Xoay theo EXIF (True), chuyển RGB.
2. Resize cạnh ngắn về 256 px, nội suy bicubic; cắt giữa (center) 224×224.
3. Chia 255 (thang [0.0, 1.0]), chuẩn hóa mean [0.485, 0.456, 0.406], std [0.229, 0.224, 0.225].
4. Đầu vào NCHW float32 [1, 3, 224, 224]; đầu ra logits [1, 30], thứ tự lớp = `thu_tu_lop` (class_id 1…30).

## 5. Xuất và kiểm tra bản xuất

- Xuất trên Kaggle (kernel Private `datn-b-export-v2`, CPU, không có ảnh; notebook `kaggle/export_v2.ipynb`): litert-torch 0.10.0, litert-converter 0.5.0, ai-edge-litert 2.3.0, torch 2.11.0+cpu, timm 1.0.30, numpy 2.1.3, python 3.13.18. Kernel kiểm SHA-256 best.pt khớp config trước khi xuất; lệch logit lớn nhất trên 8 tensor ngẫu nhiên 4.29e-06.
- Kiểm tra trên máy (`src/verify_export.py --config model_v2/model_config.json`, ai-edge-litert 2.4.1, 1 luồng):

| Tập | n | trùng top-1 | ảnh lệch top-1 | trùng top-3 | lệch logit lớn nhất | lệch MSP lớn nhất | trùng quyết định 3 mức | top-1 PyTorch / .tflite |
|---|---|---|---|---|---|---|---|---|
| val_sach | 5007 | 100.00% | 0 | 100.00% | 2.4e-05 | 8.8e-06 | 100.00% | 0.9784 / 0.9784 |
| dev_ext | 233 | 100.00% | 0 | 100.00% | 1.2e-05 | 5.1e-06 | 100.00% | 0.8352 / 0.8352 |

val_sạch: toàn bộ 5007 ảnh (`--data_roots data_meta/data_roots.json`); dev_ext: toàn bộ 233 ảnh (trong + ngoài phạm vi).
Trễ CPU máy tính 1 luồng (trung vị, lần đo val_sạch): PyTorch 39.3 ms, .tflite 21.2 ms (chưa phải điện thoại).

Báo cáo: `docs/export_report_v2.md`, `docs/export_report_v2_dev_ext.md`; logits hai bản: `runs/v2-aug-manh-bo-sung/export_verify/`. Không dùng test_ext / test_v2.

## 6. Ứng dụng

Không tích hợp v2 (quy tắc bước 5 giữ v1). App giữ nguyên bản hiện tại 1.0.1 (model v1, `app/assets/model/b1-aug-manh_fp32.tflite`).

## 7. Giới hạn

- T, t_cao, t_thap chọn trên dev_ext (182 ảnh trong phạm vi, 51 ảnh ngoài phạm vi / 19 nhóm) → số dev_ext lạc quan. Số không thiên lệch: test_v2, chạy một lần (docs/test_v2_result.md).
- Ràng buộc OOS lọt ≤ 50% đẩy t_thap của v2 lên 0,860 (v1 0,728) nên tỉ lệ từ chối ảnh trong phạm vi cao hơn v1 (24,7% so với 17,6%) dù top-1 cao hơn.
- Từ chối ảnh ngoài phạm vi vẫn yếu (AUROC msp dev_ext 0,726, v1 0,731).

## 8. Quyết định sau kiểm thử (người dùng, 2026-12-09, SAU KHI đã xem kết quả test_v2)

Nguyên văn quyết định của người dùng:

> Quyết định MỚI (sau khi đã biết kết quả test_v2): dùng v2 cho app. Lý do: quy tắc chọn đặt trước chỉ xét top-1 và (a)+(b) trên dev_ext, bỏ sót tiêu chí từ chối ảnh ngoài phạm vi (v1 lọt 57,9% trên test_v2, vượt trần 50%); v2 hơn v1 có ý nghĩa thống kê về top-1 (+3,7 [+0,5; +7,2]) và ảnh ngoài phạm vi lọt (−26,8 [−38,4; −14,7]), (a)+(b) tương đương.

- Đây là quyết định đưa ra **sau khi đã xem kết quả test_v2**, không theo quy tắc chọn chốt trước (v2_log mục 5).
  Quy tắc cũ và kết quả áp quy tắc cũ (giữ v1) giữ nguyên trong nhật ký; không sửa số liệu nào.
- Hệ quả cho báo cáo: vì test_v2 đã góp phần vào việc chọn model cho app, số test_v2 của v2 không còn là ước lượng
  hoàn toàn độc lập với quá trình chọn (đã chọn giữa 2 model dựa trên test_v2). Ngưỡng T/t_cao/t_thap của v2 vẫn chọn
  trên dev_ext, không chỉnh theo test_v2.
- Không chạy thêm đánh giá nào trên test_v2 hoặc test_ext; không train thêm.

### Tích hợp v2 vào app 1.1.0 (2026-12-09)

- `model_v2/model_config.json` sinh lại (make_model_config, cùng checkpoint) chỉ đổi `trang_thai`, `ghi_chu`
  (bản trước ghi "KHÔNG dùng trong app"); mọi trường số giữ nguyên. SHA-256 mới
  `26fca4558b295dcdffc116e70d23d9743fd5e4c153ea035d10d65ed29c759e8a` (mục 1 giữ SHA bản trước, `1e400bf7…`).
- `src/sync_app_assets.py`: APP_MODEL_DIR = model_v2, APP_THRESHOLDS = data_meta/thresholds_v2.json (kiểm T, t_cao,
  t_thap của config bằng đúng thresholds_v2.json trước khi chép). `app/assets/model/`: `v2-aug-manh-bo-sung_fp32.tflite`
  (`6d473b30…`), `model_config.json` (`26fca455…`), `labels.csv` (`069e45f7…`). Mục 6 ở trên ("Không tích hợp v2") là
  trạng thái trước quyết định này.
- Fixture Dart `app/test/fixtures/ba_muc_dev_ext.json` sinh lại từ logits dev_ext của v2 (src/xuat_fixture_ba_muc.py):
  logic 3 mức Dart khớp Python 233/233 ảnh (mức, top-3, MSP); đếm mức nhan 76 / coTheLa 86 / tuChoi 71.
- App: versionName 1.1.0 (versionCode 3); trang Giới thiệu thêm thẻ "Phiên bản" (app 1.1.0, model 2.0.0
  (v2-aug-manh-bo-sung) + trạng thái). pytest 131 passed; flutter analyze không lỗi; flutter test 141 passed.
- APK release `app/build/app/outputs/flutter-apk/app-release.apk` (55 243 634 byte, SHA-256 `18e868ab…`), model
  trong APK đúng SHA-256 trên. Cài qua adb lên Xiaomi (versionName 1.1.0), mở app không lỗi FATAL. Chưa đo lại
  trên điện thoại như docs/device_check_report.md (v1).
