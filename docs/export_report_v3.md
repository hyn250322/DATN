# Kiểm tra bản xuất model

Sinh bởi `src/verify_export.py`. Model **CHỐT 2026-12-09 (v3-aug-manh-bo-sung), chọn theo quy tắc chốt trước trên dev_ext (docs/v3_log.md mục 4)** (`v3-aug-manh-bo-sung`, mobilenetv3_large_100.ra_in1k, config 3.0.0). Bản xuất: `v3-aug-manh-bo-sung_fp32.tflite`, backend: LiteRT (ai_edge_litert.interpreter.Interpreter, 1 luồng), shape đầu vào (1, 3, 224, 224). Mẫu: 5007 ảnh val_sạch (trong 5007); không dùng test.

**Kết luận: ĐẠT** (trùng top-1 100.00%, ngưỡng ≥ 99.5%; lệch 0 ảnh).

| Chỉ số | Giá trị |
|---|---|
| Trùng top-1 | 100.0000% |
| Trùng tập top-3 | 100.0000% |
| Lệch logit: trung bình / p99 / lớn nhất | 0.000001 / 0.000005 / 0.000059 |
| Lệch MSP sau T: trung bình / lớn nhất | 0.0000001 / 0.0000088 |
| Trùng quyết định chấp nhận/từ chối ở ngưỡng 0.9868 | 100.0000% |
| Trùng quyết định 3 mức (t_cao 0.9907, t_thap 0.8733) | 100.0000% (lệch 0 ảnh) |
| top-1 trên ảnh trong phạm vi (5007): PyTorch / bản xuất | 0.9776 / 0.9776 |
| Kích thước tệp | 17.05 MB |
| Trễ CPU 1 luồng, PyTorch: TB ± lệch chuẩn (trung vị, p90) | 29.5 ± 2.6 ms (28.9, 30.2) |
| Trễ CPU 1 luồng, bản xuất: TB ± lệch chuẩn (trung vị, p90) | 17.7 ± 0.3 ms (17.6, 18.2) |

## Cặp dễ nhầm trên mẫu (nhầm trong nhóm / n của nhóm)

| Nhóm | PyTorch | Bản xuất |
|---|---|---|
| bông cải xanh–súp lơ | 4/415 | 4/415 |
| bầu–dưa leo | 0/273 | 0/273 |
| chôm chôm–vải | 4/452 | 4/452 |
| mít–sầu riêng | 1/227 | 1/227 |
| nhãn–vải | 4/413 | 4/413 |

Độ trễ đo trên CPU của máy chạy script, chưa phải điện thoại. Số cặp dễ nhầm chỉ để so hai bản với nhau, không phải đánh giá mô hình.
