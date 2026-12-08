# Kiểm tra bản xuất model

Sinh bởi `src/verify_export.py`. Model **v2 đóng băng 2026-12-09 (v2-aug-manh-bo-sung); KHÔNG dùng trong app: quy tắc bước 5 giữ v1 (docs/v2_log.md)** (`v2-aug-manh-bo-sung`, mobilenetv3_large_100.ra_in1k, config 2.0.0). Bản xuất: `v2-aug-manh-bo-sung_fp32.tflite`, backend: LiteRT (ai_edge_litert.interpreter.Interpreter, 1 luồng), shape đầu vào (1, 3, 224, 224). Mẫu: toàn bộ 233 ảnh dev_ext (trong + ngoài phạm vi); không đọc test_ext.

**Kết luận: ĐẠT** (trùng top-1 100.00%, ngưỡng ≥ 99.5%; lệch 0 ảnh).

| Chỉ số | Giá trị |
|---|---|
| Trùng top-1 | 100.0000% |
| Trùng tập top-3 | 100.0000% |
| Lệch logit: trung bình / p99 / lớn nhất | 0.000001 / 0.000006 / 0.000012 |
| Lệch MSP sau T: trung bình / lớn nhất | 0.0000005 / 0.0000051 |
| Trùng quyết định chấp nhận/từ chối ở ngưỡng 0.9805 | 100.0000% |
| Trùng quyết định 3 mức (t_cao 0.9928, t_thap 0.8597) | 100.0000% (lệch 0 ảnh) |
| top-1 trên ảnh trong phạm vi (182): PyTorch / bản xuất | 0.8352 / 0.8352 |
| Kích thước tệp | 17.05 MB |
| Trễ CPU 1 luồng, PyTorch: TB ± lệch chuẩn (trung vị, p90) | 29.8 ± 3.5 ms (28.7, 32.0) |
| Trễ CPU 1 luồng, bản xuất: TB ± lệch chuẩn (trung vị, p90) | 18.2 ± 1.7 ms (17.8, 18.8) |

## Cặp dễ nhầm trên mẫu (nhầm trong nhóm / n của nhóm)

| Nhóm | PyTorch | Bản xuất |
|---|---|---|
| bông cải xanh–súp lơ | 0/10 | 0/10 |
| bầu–dưa leo | 0/13 | 0/13 |
| chôm chôm–vải | 0/15 | 0/15 |
| mít–sầu riêng | 1/17 | 1/17 |
| nhãn–vải | 0/14 | 0/14 |

Độ trễ đo trên CPU của máy chạy script, chưa phải điện thoại. Số cặp dễ nhầm chỉ để so hai bản với nhau, không phải đánh giá mô hình.
