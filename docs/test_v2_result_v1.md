# Kết quả kiểm thử cuối trên test_v2 — b1-aug-manh

Chạy **một lần** lúc 2026-12-09T03:03:26 bằng `src/eval_test.py --tap test_v2 --confirm-final` (log: data_meta/test_runs.csv). Checkpoint SHA-256 `ce1e066f4a06f516689c5377940adadd3a733db6bd71105ed0fe794bd8b73c8e` (như docs/freeze.md). Không chỉnh gì sau lần chạy: T = 0.5753902475650094, t_cao = 0.9909754256877116, t_thap = 0.7278133294702177 lấy nguyên từ data_meta/thresholds.json. Logits lưu tại `runs/b1-aug-manh/test_v2/logits.npz` (SHA-256 `027a662fd18ab706…`); mọi số dưới đây tính lại được từ tệp đó bằng `--tu_logits`, không cần đọc lại ảnh.

test_v2: 402 ảnh trong phạm vi (30 lớp) + 69 ảnh ngoài phạm vi (19 nhóm), ảnh công khai Open Images V7 + Openverse/Flickr (CC), tác giả không có trong mọi tập khác, lọc trùng pHash/cosine với mọi tập, duyệt tay; khóa docs/test_v2_lock.md (SHA-256 f3bf724a…). **Không phải ảnh tự chụp** (tập test tự chụp theo quy tắc 4 là phần riêng). Bootstrap: percentile, 2000 lần lấy lại ảnh, seed 42.

## 1. So sánh test_v2 / dev_ext / val_sạch

dev_ext đã dùng để chọn mô hình, T và ngưỡng → số dev_ext lạc quan; val_sạch cùng nguồn với train và T khớp trên chính val_sạch → lạc quan hơn nữa. test_v2 là con số không thiên lệch duy nhất.

| Chỉ số | test_v2 | dev_ext | val_sạch |
|---|---|---|---|
| n trong / ngoài phạm vi | 402 / 69 | 182 / 51 | 5007 / 11788 (oos_val) |
| top-1 [CI 95%] | **0.841** [0.803; 0.876] | 0.797 [0.736; 0.852] | 0.978 |
| top-3 [CI 95%] | **0.893** [0.863; 0.923] | 0.912 [0.868; 0.951] | 0.994 |
| macro-F1 [CI 95%] | **0.807** [0.765; 0.835] | 0.776 [0.700; 0.815] | 0.977 |
| ECE trước → sau T | 0.143 → 0.073 | 0.159 → 0.092 | 0.133 → 0.005 |
| AUROC từ chối msp / energy / margin | 0.796 / 0.768 / 0.791 | 0.731 / 0.706 / 0.732 | 0.938 / 0.878 / 0.939 |
| 3 mức, trong phạm vi: (a) nhận đúng | 50.5% | 36.8% | 85.2% |
| (a') nhận sai | 0.2% | 0.5% | 0.1% |
| (b) có thể là, lớp đúng trong top-3 | 31.1% | 41.8% | 12.2% |
| (b') có thể là, không trong top-3 | 3.0% | 3.3% | 0.2% |
| (c) từ chối | 15.2% | 17.6% | 2.3% |
| (a)+(b) | **81.6%** | 78.6% | 97.4% |
| 3 mức, ngoài phạm vi (trọng số nhóm): nhận thẳng | **9.4%** | 13.6% | 7.9% |
| vào "có thể là" | 48.5% | 36.4% | 45.8% |
| từ chối | 42.1% | 50.0% | 46.3% |

val_sạch: ngoài phạm vi = toàn bộ oos_val, trọng số mỗi tên = 1; dev_ext/test_v2: trọng số mỗi nhóm tu_khoa = 1.

## 2. Phân loại trên test_v2

- top-1 0.8408 [0.803; 0.876], top-3 0.8930 [0.863; 0.923], macro-F1 0.8071 [0.765; 0.835].
- Theo nguồn ảnh: .

### 2a. Từng lớp (top-1, CI 95% bootstrap trong lớp; ma trận đầy đủ: runs/.../test_v2/confusion_matrix.csv)

| class_id | lớp | n | đúng | top-1 [CI 95%] | dev_ext top-1 |
|---|---|---|---|---|---|
| 1 | cà chua | 15 | 13 | 0.87 [0.667; 1.000] | 1.00 (9) |
| 2 | cà rốt | 15 | 15 | 1.00 [1.000; 1.000] | 0.80 (5) |
| 3 | khoai tây | 15 | 9 | 0.60 [0.333; 0.800] | 0.60 (5) |
| 4 | hành tây | 15 | 14 | 0.93 [0.800; 1.000] | 0.60 (5) |
| 5 | tỏi | 15 | 15 | 1.00 [1.000; 1.000] | 0.83 (6) |
| 6 | dưa leo | 15 | 14 | 0.93 [0.800; 1.000] | 1.00 (5) |
| 7 | bí đỏ | 15 | 1 | 0.07 [0.000; 0.200] | 0.00 (5) |
| 8 | bắp cải | 15 | 13 | 0.87 [0.667; 1.000] | 0.83 (6) |
| 9 | súp lơ xanh | 15 | 15 | 1.00 [1.000; 1.000] | 1.00 (5) |
| 10 | súp lơ trắng | 11 | 9 | 0.82 [0.545; 1.000] | 1.00 (5) |
| 11 | cà tím | 15 | 15 | 1.00 [1.000; 1.000] | 1.00 (5) |
| 12 | ớt | 15 | 14 | 0.93 [0.800; 1.000] | 0.80 (5) |
| 13 | khổ qua | 15 | 14 | 0.93 [0.800; 1.000] | 0.83 (6) |
| 14 | bầu | 9 | 0 | 0.00 [0.000; 0.000] | 0.12 (8) |
| 15 | củ cải trắng | 13 | 9 | 0.69 [0.462; 0.923] | 0.25 (4) |
| 16 | khoai lang | 12 | 8 | 0.67 [0.417; 0.917] | 0.83 (6) |
| 17 | rau muống | 6 | 4 | 0.67 [0.333; 1.000] | 1.00 (4) |
| 18 | chuối | 15 | 14 | 0.93 [0.800; 1.000] | 1.00 (5) |
| 19 | cam | 15 | 15 | 1.00 [1.000; 1.000] | 1.00 (5) |
| 20 | xoài | 15 | 14 | 0.93 [0.800; 1.000] | 0.75 (8) |
| 21 | dưa hấu | 15 | 13 | 0.87 [0.667; 1.000] | 0.62 (8) |
| 22 | thanh long | 14 | 13 | 0.93 [0.786; 1.000] | 0.86 (7) |
| 23 | dứa | 15 | 15 | 1.00 [1.000; 1.000] | 1.00 (5) |
| 24 | đu đủ | 15 | 14 | 0.93 [0.800; 1.000] | 0.83 (6) |
| 25 | ổi | 10 | 6 | 0.60 [0.300; 0.900] | 1.00 (6) |
| 26 | chôm chôm | 14 | 13 | 0.93 [0.786; 1.000] | 1.00 (7) |
| 27 | mít | 14 | 13 | 0.93 [0.786; 1.000] | 0.88 (8) |
| 28 | sầu riêng | 15 | 13 | 0.87 [0.667; 1.000] | 0.67 (9) |
| 29 | nhãn | 8 | 7 | 0.88 [0.625; 1.000] | 0.83 (6) |
| 30 | vải | 6 | 6 | 1.00 [1.000; 1.000] | 1.00 (8) |

### 2b. 10 cặp nhầm nhiều nhất (thật → dự đoán: số ảnh / n lớp thật)

1. 7 bí đỏ → 4 hành tây: 5/15
2. 3 khoai tây → 20 xoài: 3/15
3. 7 bí đỏ → 1 cà chua: 3/15
4. 7 bí đỏ → 19 cam: 3/15
5. 16 khoai lang → 3 khoai tây: 3/12
6. 3 khoai tây → 29 nhãn: 2/15
7. 14 bầu → 18 chuối: 2/9
8. 14 bầu → 24 đu đủ: 2/9
9. 15 củ cải trắng → 6 dưa leo: 2/13
10. 1 cà chua → 6 dưa leo: 1/15

### 2c. 5 nhóm dễ nhầm (quy tắc 11, chỉ số đo được)

Tỉ lệ nhầm trong nhóm = ảnh của nhóm bị đoán sang lớp khác TRONG nhóm / tổng ảnh nhóm.

| Nhóm | test_v2 | dev_ext |
|---|---|---|
| bông cải xanh–súp lơ | 0/26 = 0.0% | 0/10 = 0.0% |
| bầu–dưa leo | 0/24 = 0.0% | 1/13 = 7.7% |
| chôm chôm–vải | 0/20 = 0.0% | 0/15 = 0.0% |
| mít–sầu riêng | 1/29 = 3.4% | 1/17 = 5.9% |
| nhãn–vải | 0/14 = 0.0% | 0/14 = 0.0% |

#### Cặp dễ nhầm — test_v2

Hàng = nhãn thật, cột = dự đoán trong nhóm + 'khác'. Chỉ số đo được.

### bông cải xanh–súp lơ

| thật \ dự đoán | súp lơ xanh | súp lơ trắng | khác | n |
|---|---|---|---|---|
| súp lơ xanh | 15 | 0 | 0 | 15 |
| súp lơ trắng | 0 | 9 | 2 | 11 |

Tỉ lệ nhầm trong nhóm: 0/26 = 0.00%

### bầu–dưa leo

| thật \ dự đoán | dưa leo | bầu | khác | n |
|---|---|---|---|---|
| dưa leo | 14 | 0 | 1 | 15 |
| bầu | 0 | 0 | 9 | 9 |

Tỉ lệ nhầm trong nhóm: 0/24 = 0.00%

### chôm chôm–vải

| thật \ dự đoán | chôm chôm | vải | khác | n |
|---|---|---|---|---|
| chôm chôm | 13 | 0 | 1 | 14 |
| vải | 0 | 6 | 0 | 6 |

Tỉ lệ nhầm trong nhóm: 0/20 = 0.00%

### mít–sầu riêng

| thật \ dự đoán | mít | sầu riêng | khác | n |
|---|---|---|---|---|
| mít | 13 | 0 | 1 | 14 |
| sầu riêng | 1 | 13 | 1 | 15 |

Tỉ lệ nhầm trong nhóm: 1/29 = 3.45%

### nhãn–vải

| thật \ dự đoán | nhãn | vải | khác | n |
|---|---|---|---|---|
| nhãn | 7 | 0 | 1 | 8 |
| vải | 0 | 6 | 0 | 6 |

Tỉ lệ nhầm trong nhóm: 0/14 = 0.00%


### 2d. Mít / sầu riêng theo dạng ảnh (dang_anh)

| | test_v2 | dev_ext |
|---|---|---|
| Mít nguyên quả | 12/12 [1.000; 1.000] | 2/3 |
| Mít múi | 1/2 [0.000; 1.000] | 5/5 |
| Sầu riêng nguyên quả | 5/6 [0.500; 1.000] | 5/6 |
| Sầu riêng múi | 8/9 [0.667; 1.000] | 1/3 |

## 3. Hiệu chỉnh và từ chối trên test_v2

- ECE (15 bin) trước / sau T: 0.1428 / 0.0726; NLL 0.7511 / 0.7299.

| Điểm | AUROC | AUROC nhóm gần / xa | FPR@TPR95 |
|---|---|---|---|
| msp | 0.7958 | 0.7724 / 0.8833 | 79.1% |
| energy | 0.7675 | 0.7568 / 0.8077 | 83.0% |
| margin | 0.7907 | 0.7675 / 0.8779 | 76.3% |

## 4. Chế độ 3 mức trên test_v2 (ngưỡng cố định từ thresholds.json)

Trong phạm vi (402 ảnh): (a) nhận đúng 50.5% (203), (a') nhận sai 0.2% (1), (b) có thể là + đúng trong top-3 31.1% (125), (b') có thể là + không trong top-3 3.0% (12), (c) từ chối 15.2% (61).

Ngoài phạm vi (69 ảnh, 19 nhóm, mỗi nhóm trọng số 1): nhận thẳng 9.4%, "có thể là" 48.5%, từ chối 42.1% (theo số ảnh: 6 / 34 / 29). Ràng buộc khi chọn ngưỡng trên dev_ext là nhận thẳng ≤ 15%, lọt (nhận + có thể là) ≤ 50%; trên test_v2 đây là số đo, không được chỉnh lại.

## 5. Tệp

runs/b1-aug-manh/test_v2/: logits.npz, rows.csv, metrics.json, per_class.csv, confusion_matrix.csv, confusable.md, predictions.csv, so_sanh.json.
