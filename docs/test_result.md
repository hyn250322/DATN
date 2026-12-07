# Kết quả kiểm thử cuối trên test_ext — b1-aug-manh

Chạy **một lần** lúc 2026-12-08T00:11:06 bằng `src/eval_test.py --tap test_ext --confirm-final` (log: data_meta/test_runs.csv). Checkpoint SHA-256 `ce1e066f4a06f516689c5377940adadd3a733db6bd71105ed0fe794bd8b73c8e` (như docs/freeze.md). Không chỉnh gì sau lần chạy: T = 0.5753902475650094, t_cao = 0.9909754256877116, t_thap = 0.7278133294702177 lấy nguyên từ data_meta/thresholds.json. Logits lưu tại `runs/b1-aug-manh/test_ext/logits.npz` (SHA-256 `968d6e8b3780a098…`); mọi số dưới đây tính lại được từ tệp đó bằng `--tu_logits`, không cần đọc lại ảnh.

test_ext: 397 ảnh trong phạm vi (30 lớp) + 91 ảnh ngoài phạm vi (19 nhóm), ảnh công khai Wikimedia / iNaturalist chia theo tác giả, không trùng nhóm với dev_ext (data_meta/external_split.csv, SHA-256 b71cb9d6…). **Không phải ảnh tự chụp** (tập test tự chụp theo quy tắc 4 là phần riêng). Bootstrap: percentile, 2000 lần lấy lại ảnh, seed 42.

## 1. So sánh test_ext / dev_ext / val_sạch

dev_ext đã dùng để chọn mô hình, T và ngưỡng → số dev_ext lạc quan; val_sạch cùng nguồn với train và T khớp trên chính val_sạch → lạc quan hơn nữa. test_ext là con số không thiên lệch duy nhất.

| Chỉ số | test_ext | dev_ext | val_sạch |
|---|---|---|---|
| n trong / ngoài phạm vi | 397 / 91 | 182 / 51 | 5007 / 11788 (oos_val) |
| top-1 [CI 95%] | **0.746** [0.705; 0.788] | 0.797 [0.736; 0.852] | 0.978 |
| top-3 [CI 95%] | **0.851** [0.816; 0.884] | 0.912 [0.868; 0.951] | 0.994 |
| macro-F1 [CI 95%] | **0.719** [0.668; 0.754] | 0.776 [0.700; 0.815] | 0.977 |
| ECE trước → sau T | 0.103 → 0.122 | 0.159 → 0.092 | 0.133 → 0.005 |
| AUROC từ chối msp / energy / margin | 0.764 / 0.675 / 0.761 | 0.731 / 0.706 / 0.732 | 0.938 / 0.878 / 0.939 |
| 3 mức, trong phạm vi: (a) nhận đúng | 37.3% | 36.8% | 85.2% |
| (a') nhận sai | 0.5% | 0.5% | 0.1% |
| (b) có thể là, lớp đúng trong top-3 | 36.8% | 41.8% | 12.2% |
| (b') có thể là, không trong top-3 | 4.8% | 3.3% | 0.2% |
| (c) từ chối | 20.7% | 17.6% | 2.3% |
| (a)+(b) | **74.1%** | 78.6% | 97.4% |
| 3 mức, ngoài phạm vi (trọng số nhóm): nhận thẳng | **4.4%** | 13.6% | 7.9% |
| vào "có thể là" | 41.5% | 36.4% | 45.8% |
| từ chối | 54.1% | 50.0% | 46.3% |

val_sạch: ngoài phạm vi = toàn bộ oos_val, trọng số mỗi tên = 1; dev_ext/test_ext: trọng số mỗi nhóm tu_khoa = 1.

## 2. Phân loại trên test_ext

- top-1 0.7456 [0.705; 0.788], top-3 0.8514 [0.816; 0.884], macro-F1 0.7193 [0.668; 0.754].
- Theo nguồn ảnh: wikimedia: n = 376, top-1 0.758 [0.715; 0.801], top-3 0.862, macro-F1 0.714; inaturalist: n = 21, top-1 0.524 [0.286; 0.714], top-3 0.667, macro-F1 0.720.

### 2a. Từng lớp (top-1, CI 95% bootstrap trong lớp; ma trận đầy đủ: runs/.../test_ext/confusion_matrix.csv)

| class_id | lớp | n | đúng | top-1 [CI 95%] | dev_ext top-1 |
|---|---|---|---|---|---|
| 1 | cà chua | 18 | 17 | 0.94 [0.833; 1.000] | 1.00 (9) |
| 2 | cà rốt | 13 | 11 | 0.85 [0.615; 1.000] | 0.80 (5) |
| 3 | khoai tây | 11 | 5 | 0.45 [0.182; 0.727] | 0.60 (5) |
| 4 | hành tây | 12 | 9 | 0.75 [0.500; 1.000] | 0.60 (5) |
| 5 | tỏi | 11 | 5 | 0.45 [0.182; 0.727] | 0.83 (6) |
| 6 | dưa leo | 12 | 10 | 0.83 [0.583; 1.000] | 1.00 (5) |
| 7 | bí đỏ | 11 | 2 | 0.18 [0.000; 0.455] | 0.00 (5) |
| 8 | bắp cải | 11 | 8 | 0.73 [0.455; 1.000] | 0.83 (6) |
| 9 | súp lơ xanh | 13 | 13 | 1.00 [1.000; 1.000] | 1.00 (5) |
| 10 | súp lơ trắng | 11 | 9 | 0.82 [0.545; 1.000] | 1.00 (5) |
| 11 | cà tím | 11 | 9 | 0.82 [0.545; 1.000] | 1.00 (5) |
| 12 | ớt | 13 | 6 | 0.46 [0.231; 0.769] | 0.80 (5) |
| 13 | khổ qua | 14 | 9 | 0.64 [0.357; 0.857] | 0.83 (6) |
| 14 | bầu | 14 | 2 | 0.14 [0.000; 0.357] | 0.12 (8) |
| 15 | củ cải trắng | 11 | 3 | 0.27 [0.000; 0.545] | 0.25 (4) |
| 16 | khoai lang | 11 | 9 | 0.82 [0.545; 1.000] | 0.83 (6) |
| 17 | rau muống | 10 | 7 | 0.70 [0.400; 1.000] | 1.00 (4) |
| 18 | chuối | 13 | 13 | 1.00 [1.000; 1.000] | 1.00 (5) |
| 19 | cam | 13 | 11 | 0.85 [0.615; 1.000] | 1.00 (5) |
| 20 | xoài | 19 | 16 | 0.84 [0.684; 1.000] | 0.75 (8) |
| 21 | dưa hấu | 18 | 15 | 0.83 [0.611; 1.000] | 0.62 (8) |
| 22 | thanh long | 17 | 15 | 0.88 [0.706; 1.000] | 0.86 (7) |
| 23 | dứa | 11 | 11 | 1.00 [1.000; 1.000] | 1.00 (5) |
| 24 | đu đủ | 12 | 11 | 0.92 [0.750; 1.000] | 0.83 (6) |
| 25 | ổi | 13 | 12 | 0.92 [0.769; 1.000] | 1.00 (6) |
| 26 | chôm chôm | 16 | 15 | 0.94 [0.812; 1.000] | 1.00 (7) |
| 27 | mít | 16 | 14 | 0.88 [0.688; 1.000] | 0.88 (8) |
| 28 | sầu riêng | 18 | 8 | 0.44 [0.222; 0.667] | 0.67 (9) |
| 29 | nhãn | 10 | 9 | 0.90 [0.700; 1.000] | 0.83 (6) |
| 30 | vải | 14 | 12 | 0.86 [0.643; 1.000] | 1.00 (8) |

### 2b. 10 cặp nhầm nhiều nhất (thật → dự đoán: số ảnh / n lớp thật)

1. 14 bầu → 25 ổi: 4/14
2. 5 tỏi → 29 nhãn: 3/11
3. 7 bí đỏ → 1 cà chua: 3/11
4. 7 bí đỏ → 4 hành tây: 3/11
5. 12 ớt → 1 cà chua: 3/13
6. 13 khổ qua → 6 dưa leo: 3/14
7. 14 bầu → 24 đu đủ: 3/14
8. 15 củ cải trắng → 6 dưa leo: 3/11
9. 3 khoai tây → 1 cà chua: 2/11
10. 3 khoai tây → 29 nhãn: 2/11

### 2c. 5 nhóm dễ nhầm (quy tắc 11, chỉ số đo được)

Tỉ lệ nhầm trong nhóm = ảnh của nhóm bị đoán sang lớp khác TRONG nhóm / tổng ảnh nhóm.

| Nhóm | test_ext | dev_ext |
|---|---|---|
| bông cải xanh–súp lơ | 1/24 = 4.2% | 0/10 = 0.0% |
| bầu–dưa leo | 1/26 = 3.8% | 1/13 = 7.7% |
| chôm chôm–vải | 0/30 = 0.0% | 0/15 = 0.0% |
| mít–sầu riêng | 1/34 = 2.9% | 1/17 = 5.9% |
| nhãn–vải | 1/24 = 4.2% | 0/14 = 0.0% |

#### Cặp dễ nhầm — test_ext

Hàng = nhãn thật, cột = dự đoán trong nhóm + 'khác'. Chỉ số đo được.

### bông cải xanh–súp lơ

| thật \ dự đoán | súp lơ xanh | súp lơ trắng | khác | n |
|---|---|---|---|---|
| súp lơ xanh | 13 | 0 | 0 | 13 |
| súp lơ trắng | 1 | 9 | 1 | 11 |

Tỉ lệ nhầm trong nhóm: 1/24 = 4.17%

### bầu–dưa leo

| thật \ dự đoán | dưa leo | bầu | khác | n |
|---|---|---|---|---|
| dưa leo | 10 | 0 | 2 | 12 |
| bầu | 1 | 2 | 11 | 14 |

Tỉ lệ nhầm trong nhóm: 1/26 = 3.85%

### chôm chôm–vải

| thật \ dự đoán | chôm chôm | vải | khác | n |
|---|---|---|---|---|
| chôm chôm | 15 | 0 | 1 | 16 |
| vải | 0 | 12 | 2 | 14 |

Tỉ lệ nhầm trong nhóm: 0/30 = 0.00%

### mít–sầu riêng

| thật \ dự đoán | mít | sầu riêng | khác | n |
|---|---|---|---|---|
| mít | 14 | 0 | 2 | 16 |
| sầu riêng | 1 | 8 | 9 | 18 |

Tỉ lệ nhầm trong nhóm: 1/34 = 2.94%

### nhãn–vải

| thật \ dự đoán | nhãn | vải | khác | n |
|---|---|---|---|---|
| nhãn | 9 | 1 | 0 | 10 |
| vải | 0 | 12 | 2 | 14 |

Tỉ lệ nhầm trong nhóm: 1/24 = 4.17%


### 2d. Mít / sầu riêng theo dạng ảnh (dang_anh)

| | test_ext | dev_ext |
|---|---|---|
| Mít nguyên quả | 12/14 [0.643; 1.000] | 2/3 |
| Mít múi | 2/2 [1.000; 1.000] | 5/5 |
| Sầu riêng nguyên quả | 8/15 [0.267; 0.800] | 5/6 |
| Sầu riêng múi | 0/3 [0.000; 0.000] | 1/3 |

## 3. Hiệu chỉnh và từ chối trên test_ext

- ECE (15 bin) trước / sau T: 0.1026 / 0.1224; NLL 1.0693 / 1.1497.

| Điểm | AUROC | AUROC nhóm gần / xa | FPR@TPR95 |
|---|---|---|---|
| msp | 0.7635 | 0.7592 / 0.7796 | 84.6% |
| energy | 0.6753 | 0.6970 / 0.5938 | 96.0% |
| margin | 0.7612 | 0.7581 / 0.7731 | 88.1% |

## 4. Chế độ 3 mức trên test_ext (ngưỡng cố định từ thresholds.json)

Trong phạm vi (397 ảnh): (a) nhận đúng 37.3% (148), (a') nhận sai 0.5% (2), (b) có thể là + đúng trong top-3 36.8% (146), (b') có thể là + không trong top-3 4.8% (19), (c) từ chối 20.7% (82).

Ngoài phạm vi (91 ảnh, 19 nhóm, mỗi nhóm trọng số 1): nhận thẳng 4.4%, "có thể là" 41.5%, từ chối 54.1% (theo số ảnh: 4 / 39 / 48). Ràng buộc khi chọn ngưỡng trên dev_ext là nhận thẳng ≤ 15%, lọt (nhận + có thể là) ≤ 50%; trên test_ext đây là số đo, không được chỉnh lại.

## 5. Tệp

runs/b1-aug-manh/test_ext/: logits.npz, rows.csv, metrics.json, per_class.csv, confusion_matrix.csv, confusable.md, predictions.csv, so_sanh.json.
