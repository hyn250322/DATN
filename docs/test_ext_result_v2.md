# Kết quả kiểm thử cuối trên test_ext — v2-aug-manh-bo-sung

**test_ext đã bị nhiễm sau khi xem ảnh lỗi, chỉ tham khảo.**

Chạy **một lần** lúc 2026-12-09T03:06:01 bằng `src/eval_test.py --tap test_ext --confirm-final` (log: data_meta/test_runs.csv). Checkpoint SHA-256 `d8b926ce39aebc4a978a2e44917b982e45f9ed2e588ace2dd044f7d1660f31b8` (như docs/freeze_v2.md). Không chỉnh gì sau lần chạy: T = 0.609796371769193, t_cao = 0.9927839854064561, t_thap = 0.8597313822648258 lấy nguyên từ data_meta/thresholds_v2.json. Logits lưu tại `runs/v2-aug-manh-bo-sung/test_ext/logits.npz` (SHA-256 `5cf5152f4ebe8dcf…`); mọi số dưới đây tính lại được từ tệp đó bằng `--tu_logits`, không cần đọc lại ảnh.

test_ext: 397 ảnh trong phạm vi (30 lớp) + 91 ảnh ngoài phạm vi (19 nhóm), ảnh công khai Wikimedia / iNaturalist chia theo tác giả, không trùng nhóm với dev_ext (data_meta/external_split.csv, SHA-256 b71cb9d6…). **Không phải ảnh tự chụp** (tập test tự chụp theo quy tắc 4 là phần riêng). Bootstrap: percentile, 2000 lần lấy lại ảnh, seed 42.

## 1. So sánh test_ext / dev_ext / val_sạch

dev_ext đã dùng để chọn mô hình, T và ngưỡng → số dev_ext lạc quan; val_sạch cùng nguồn với train và T khớp trên chính val_sạch → lạc quan hơn nữa. test_ext đã bị nhiễm sau khi xem ảnh lỗi, chỉ tham khảo.

| Chỉ số | test_ext | dev_ext | val_sạch |
|---|---|---|---|
| n trong / ngoài phạm vi | 397 / 91 | 182 / 51 | 5007 / 11788 (oos_val) |
| top-1 [CI 95%] | **0.834** [0.798; 0.869] | 0.835 [0.780; 0.885] | 0.978 |
| top-3 [CI 95%] | **0.935** [0.909; 0.957] | 0.929 [0.890; 0.962] | 0.994 |
| macro-F1 [CI 95%] | **0.831** [0.787; 0.861] | 0.831 [0.757; 0.871] | 0.976 |
| ECE trước → sau T | 0.128 → 0.060 | 0.121 → 0.071 | 0.110 → 0.005 |
| AUROC từ chối msp / energy / margin | 0.811 / 0.737 / 0.809 | 0.726 / 0.700 / 0.723 | 0.935 / 0.857 / 0.937 |
| 3 mức, trong phạm vi: (a) nhận đúng | 37.3% | 39.0% | 78.2% |
| (a') nhận sai | 0.5% | 0.0% | 0.2% |
| (b) có thể là, lớp đúng trong top-3 | 35.0% | 35.7% | 18.3% |
| (b') có thể là, không trong top-3 | 1.3% | 0.5% | 0.0% |
| (c) từ chối | 25.9% | 24.7% | 3.3% |
| (a)+(b) | **72.3%** | 74.7% | 96.5% |
| 3 mức, ngoài phạm vi (trọng số nhóm): nhận thẳng | **2.9%** | 9.2% | 6.4% |
| vào "có thể là" | 28.2% | 39.0% | 33.5% |
| từ chối | 68.9% | 51.8% | 60.1% |

val_sạch: ngoài phạm vi = toàn bộ oos_val, trọng số mỗi tên = 1; dev_ext/test_ext: trọng số mỗi nhóm tu_khoa = 1.

## 2. Phân loại trên test_ext

- top-1 0.8338 [0.798; 0.869], top-3 0.9345 [0.909; 0.957], macro-F1 0.8307 [0.787; 0.861].
- Theo nguồn ảnh: wikimedia: n = 376, top-1 0.827 [0.787; 0.864], top-3 0.931, macro-F1 0.822; inaturalist: n = 21, top-1 0.952 [0.857; 1.000], top-3 1.000, macro-F1 0.985.

### 2a. Từng lớp (top-1, CI 95% bootstrap trong lớp; ma trận đầy đủ: runs/.../test_ext/confusion_matrix.csv)

| class_id | lớp | n | đúng | top-1 [CI 95%] | dev_ext top-1 |
|---|---|---|---|---|---|
| 1 | cà chua | 18 | 17 | 0.94 [0.833; 1.000] | 1.00 (9) |
| 2 | cà rốt | 13 | 11 | 0.85 [0.615; 1.000] | 0.60 (5) |
| 3 | khoai tây | 11 | 8 | 0.73 [0.455; 1.000] | 1.00 (5) |
| 4 | hành tây | 12 | 9 | 0.75 [0.500; 1.000] | 0.80 (5) |
| 5 | tỏi | 11 | 9 | 0.82 [0.545; 1.000] | 0.83 (6) |
| 6 | dưa leo | 12 | 8 | 0.67 [0.417; 0.917] | 1.00 (5) |
| 7 | bí đỏ | 11 | 11 | 1.00 [1.000; 1.000] | 1.00 (5) |
| 8 | bắp cải | 11 | 10 | 0.91 [0.727; 1.000] | 0.83 (6) |
| 9 | súp lơ xanh | 13 | 13 | 1.00 [1.000; 1.000] | 1.00 (5) |
| 10 | súp lơ trắng | 11 | 10 | 0.91 [0.727; 1.000] | 1.00 (5) |
| 11 | cà tím | 11 | 9 | 0.82 [0.545; 1.000] | 1.00 (5) |
| 12 | ớt | 13 | 10 | 0.77 [0.538; 1.000] | 0.80 (5) |
| 13 | khổ qua | 14 | 10 | 0.71 [0.500; 0.929] | 1.00 (6) |
| 14 | bầu | 14 | 10 | 0.71 [0.500; 0.929] | 0.25 (8) |
| 15 | củ cải trắng | 11 | 5 | 0.45 [0.182; 0.727] | 0.50 (4) |
| 16 | khoai lang | 11 | 5 | 0.45 [0.182; 0.727] | 0.50 (6) |
| 17 | rau muống | 10 | 9 | 0.90 [0.700; 1.000] | 1.00 (4) |
| 18 | chuối | 13 | 12 | 0.92 [0.769; 1.000] | 1.00 (5) |
| 19 | cam | 13 | 11 | 0.85 [0.615; 1.000] | 1.00 (5) |
| 20 | xoài | 19 | 16 | 0.84 [0.684; 1.000] | 0.62 (8) |
| 21 | dưa hấu | 18 | 13 | 0.72 [0.500; 0.889] | 0.62 (8) |
| 22 | thanh long | 17 | 17 | 1.00 [1.000; 1.000] | 0.86 (7) |
| 23 | dứa | 11 | 10 | 0.91 [0.727; 1.000] | 1.00 (5) |
| 24 | đu đủ | 12 | 12 | 1.00 [1.000; 1.000] | 1.00 (6) |
| 25 | ổi | 13 | 11 | 0.85 [0.615; 1.000] | 1.00 (6) |
| 26 | chôm chôm | 16 | 16 | 1.00 [1.000; 1.000] | 1.00 (7) |
| 27 | mít | 16 | 14 | 0.88 [0.688; 1.000] | 0.75 (8) |
| 28 | sầu riêng | 18 | 13 | 0.72 [0.500; 0.889] | 0.89 (9) |
| 29 | nhãn | 10 | 9 | 0.90 [0.700; 1.000] | 0.50 (6) |
| 30 | vải | 14 | 13 | 0.93 [0.786; 1.000] | 1.00 (8) |

### 2b. 10 cặp nhầm nhiều nhất (thật → dự đoán: số ảnh / n lớp thật)

1. 21 dưa hấu → 7 bí đỏ: 5/18
2. 16 khoai lang → 3 khoai tây: 4/11
3. 5 tỏi → 4 hành tây: 2/11
4. 6 dưa leo → 1 cà chua: 2/12
5. 11 cà tím → 4 hành tây: 2/11
6. 12 ớt → 1 cà chua: 2/13
7. 13 khổ qua → 6 dưa leo: 2/14
8. 14 bầu → 25 ổi: 2/14
9. 15 củ cải trắng → 5 tỏi: 2/11
10. 27 mít → 28 sầu riêng: 2/16

### 2c. 5 nhóm dễ nhầm (quy tắc 11, chỉ số đo được)

Tỉ lệ nhầm trong nhóm = ảnh của nhóm bị đoán sang lớp khác TRONG nhóm / tổng ảnh nhóm.

| Nhóm | test_ext | dev_ext |
|---|---|---|
| bông cải xanh–súp lơ | 0/24 = 0.0% | 0/10 = 0.0% |
| bầu–dưa leo | 1/26 = 3.8% | 0/13 = 0.0% |
| chôm chôm–vải | 0/30 = 0.0% | 0/15 = 0.0% |
| mít–sầu riêng | 2/34 = 5.9% | 1/17 = 5.9% |
| nhãn–vải | 1/24 = 4.2% | 0/14 = 0.0% |

#### Cặp dễ nhầm — test_ext

Hàng = nhãn thật, cột = dự đoán trong nhóm + 'khác'. Chỉ số đo được.

### bông cải xanh–súp lơ

| thật \ dự đoán | súp lơ xanh | súp lơ trắng | khác | n |
|---|---|---|---|---|
| súp lơ xanh | 13 | 0 | 0 | 13 |
| súp lơ trắng | 0 | 10 | 1 | 11 |

Tỉ lệ nhầm trong nhóm: 0/24 = 0.00%

### bầu–dưa leo

| thật \ dự đoán | dưa leo | bầu | khác | n |
|---|---|---|---|---|
| dưa leo | 8 | 0 | 4 | 12 |
| bầu | 1 | 10 | 3 | 14 |

Tỉ lệ nhầm trong nhóm: 1/26 = 3.85%

### chôm chôm–vải

| thật \ dự đoán | chôm chôm | vải | khác | n |
|---|---|---|---|---|
| chôm chôm | 16 | 0 | 0 | 16 |
| vải | 0 | 13 | 1 | 14 |

Tỉ lệ nhầm trong nhóm: 0/30 = 0.00%

### mít–sầu riêng

| thật \ dự đoán | mít | sầu riêng | khác | n |
|---|---|---|---|---|
| mít | 14 | 2 | 0 | 16 |
| sầu riêng | 0 | 13 | 5 | 18 |

Tỉ lệ nhầm trong nhóm: 2/34 = 5.88%

### nhãn–vải

| thật \ dự đoán | nhãn | vải | khác | n |
|---|---|---|---|---|
| nhãn | 9 | 1 | 0 | 10 |
| vải | 0 | 13 | 1 | 14 |

Tỉ lệ nhầm trong nhóm: 1/24 = 4.17%


### 2d. Mít / sầu riêng theo dạng ảnh (dang_anh)

| | test_ext | dev_ext |
|---|---|---|
| Mít nguyên quả | 12/14 [0.643; 1.000] | 2/3 |
| Mít múi | 2/2 [1.000; 1.000] | 4/5 |
| Sầu riêng nguyên quả | 11/15 [0.533; 0.933] | 6/6 |
| Sầu riêng múi | 2/3 [0.000; 1.000] | 2/3 |

## 3. Hiệu chỉnh và từ chối trên test_ext

- ECE (15 bin) trước / sau T: 0.1284 / 0.0596; NLL 0.7154 / 0.6584.

| Điểm | AUROC | AUROC nhóm gần / xa | FPR@TPR95 |
|---|---|---|---|
| msp | 0.8107 | 0.8031 / 0.8391 | 75.7% |
| energy | 0.7366 | 0.7323 / 0.7530 | 80.6% |
| margin | 0.8093 | 0.8031 / 0.8327 | 76.9% |

## 4. Chế độ 3 mức trên test_ext (ngưỡng cố định từ thresholds_v2.json)

Trong phạm vi (397 ảnh): (a) nhận đúng 37.3% (148), (a') nhận sai 0.5% (2), (b) có thể là + đúng trong top-3 35.0% (139), (b') có thể là + không trong top-3 1.3% (5), (c) từ chối 25.9% (103).

Ngoài phạm vi (91 ảnh, 19 nhóm, mỗi nhóm trọng số 1): nhận thẳng 2.9%, "có thể là" 28.2%, từ chối 68.9% (theo số ảnh: 3 / 27 / 61). Ràng buộc khi chọn ngưỡng trên dev_ext là nhận thẳng ≤ 15%, lọt (nhận + có thể là) ≤ 50%; trên test_ext đây là số đo, không được chỉnh lại.

## 5. Tệp

runs/v2-aug-manh-bo-sung/test_ext/: logits.npz, rows.csv, metrics.json, per_class.csv, confusion_matrix.csv, confusable.md, predictions.csv, so_sanh.json.
