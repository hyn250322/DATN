# Kiểm tra bản xuất model

Sinh bởi `src/verify_export.py`. Model **TẠM, chưa chốt** (`baseline-mnv3`, mobilenetv3_large_100.ra_in1k, config 0.1.0-tam). Bản xuất: `baseline-mnv3_fp32.tflite`, backend: LiteRT (ai_edge_litert.interpreter.Interpreter, 1 luồng), shape đầu vào (1, 3, 224, 224). Mẫu: 1000 ảnh val_sạch (trong 5007), seed 42; không dùng test.

**Kết luận: ĐẠT** (trùng top-1 100.00%, ngưỡng ≥ 99.5%; lệch 0 ảnh).

| Chỉ số | Giá trị |
|---|---|
| Trùng top-1 | 100.0000% |
| Trùng tập top-3 | 100.0000% |
| Lệch logit: trung bình / p99 / lớn nhất | 0.000004 / 0.000019 / 0.000065 |
| Lệch MSP sau T: trung bình / lớn nhất | 0.0000001 / 0.0000055 |
| Trùng quyết định chấp nhận/từ chối ở ngưỡng 0.9961 | 100.0000% |
| top-1 trên mẫu: PyTorch / bản xuất | 0.9780 / 0.9780 |
| Kích thước tệp | 17.05 MB |
| Trễ CPU 1 luồng, PyTorch: TB ± lệch chuẩn (trung vị, p90) | 29.4 ± 4.8 ms (27.6, 35.0) |
| Trễ CPU 1 luồng, bản xuất: TB ± lệch chuẩn (trung vị, p90) | 11.7 ± 0.4 ms (11.6, 12.1) |

## Cặp dễ nhầm trên mẫu (nhầm trong nhóm / n của nhóm)

| Nhóm | PyTorch | Bản xuất |
|---|---|---|
| bông cải xanh–súp lơ | 1/93 | 1/93 |
| bầu–dưa leo | 0/48 | 0/48 |
| chôm chôm–vải | 3/91 | 3/91 |
| mít–sầu riêng | 1/57 | 1/57 |
| nhãn–vải | 0/85 | 0/85 |

Độ trễ đo trên CPU của máy chạy script, chưa phải điện thoại. Mẫu 1 000 ảnh nên số cặp dễ nhầm chỉ để so hai bản với nhau, không phải đánh giá mô hình.
