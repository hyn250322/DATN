# Kết quả kiểm thử cuối trên test_v2 — v3-aug-manh-bo-sung

**test_v2 đã dùng một lần để so v1–v2; v3 được thiết kế dựa trên kiểm tra thành phần train và ảnh tự chụp, không dựa trên lỗi test_v2.** Model v3 được chọn cho app theo quy tắc chốt trước trên dev_ext (docs/v3_log.md mục 4) TRƯỚC lần chạy này; kết quả test_v2 không dùng để chọn.

Chạy **một lần** lúc 2026-12-09T17:10:13 bằng `src/eval_test.py --tap test_v2 --confirm-final` (log: data_meta/test_runs.csv). Checkpoint SHA-256 `380c32c8fbac15bd3f30c9fb4e8b96f625984f6365687d1894964849031d3ed6` (như docs/freeze_v3.md). Không chỉnh gì sau lần chạy: T = 0.5920504356133724, t_cao = 0.9906945836700846, t_thap = 0.873337004208445 lấy nguyên từ data_meta/thresholds_v3.json. Logits lưu tại `runs/v3-aug-manh-bo-sung/test_v2/logits.npz` (SHA-256 `c524d84c338754e1…`); mọi số dưới đây tính lại được từ tệp đó bằng `--tu_logits`, không cần đọc lại ảnh.

test_v2: 402 ảnh trong phạm vi (30 lớp) + 69 ảnh ngoài phạm vi (19 nhóm), ảnh công khai Open Images V7 + Openverse/Flickr (CC), tác giả không có trong mọi tập khác, lọc trùng pHash/cosine với mọi tập, duyệt tay; khóa docs/test_v2_lock.md (SHA-256 f3bf724a…). **Không phải ảnh tự chụp** (tập test tự chụp theo quy tắc 4 là phần riêng). Bootstrap: percentile, 2000 lần lấy lại ảnh, seed 42.

## 1. So sánh test_v2 / dev_ext / val_sạch

dev_ext đã dùng để chọn mô hình, T và ngưỡng → số dev_ext lạc quan; val_sạch cùng nguồn với train và T khớp trên chính val_sạch → lạc quan hơn nữa. test_v2 là con số không thiên lệch duy nhất.

| Chỉ số | test_v2 | dev_ext | val_sạch |
|---|---|---|---|
| n trong / ngoài phạm vi | 402 / 69 | 182 / 51 | 5007 / 11788 (oos_val) |
| top-1 [CI 95%] | **0.893** [0.861; 0.923] | 0.852 [0.797; 0.896] | 0.978 |
| top-3 [CI 95%] | **0.963** [0.943; 0.980] | 0.929 [0.890; 0.962] | 0.993 |
| macro-F1 [CI 95%] | **0.874** [0.833; 0.902] | 0.845 [0.777; 0.883] | 0.975 |
| ECE trước → sau T | 0.151 → 0.038 | 0.143 → 0.071 | 0.123 → 0.008 |
| AUROC từ chối msp / energy / margin | 0.823 / 0.757 / 0.821 | 0.783 / 0.771 / 0.775 | 0.937 / 0.862 / 0.939 |
| 3 mức, trong phạm vi: (a) nhận đúng | 52.2% | 47.8% | 83.3% |
| (a') nhận sai | 0.0% | 0.0% | 0.1% |
| (b) có thể là, lớp đúng trong top-3 | 27.6% | 27.5% | 12.8% |
| (b') có thể là, không trong top-3 | 0.7% | 0.5% | 0.1% |
| (c) từ chối | 19.4% | 24.2% | 3.6% |
| (a)+(b) | **79.9%** | 75.3% | 96.2% |
| 3 mức, ngoài phạm vi (trọng số nhóm): nhận thẳng | **2.6%** | 4.4% | 7.9% |
| vào "có thể là" | 39.1% | 44.7% | 27.6% |
| từ chối | 58.2% | 50.9% | 64.5% |

val_sạch: ngoài phạm vi = toàn bộ oos_val, trọng số mỗi tên = 1; dev_ext/test_v2: trọng số mỗi nhóm tu_khoa = 1.

## 2. Phân loại trên test_v2

- top-1 0.8930 [0.861; 0.923], top-3 0.9627 [0.943; 0.980], macro-F1 0.8742 [0.833; 0.902].
- Theo nguồn ảnh: .

### 2a. Từng lớp (top-1, CI 95% bootstrap trong lớp; ma trận đầy đủ: runs/.../test_v2/confusion_matrix.csv)

| class_id | lớp | n | đúng | top-1 [CI 95%] | dev_ext top-1 |
|---|---|---|---|---|---|
| 1 | cà chua | 15 | 13 | 0.87 [0.667; 1.000] | 1.00 (9) |
| 2 | cà rốt | 15 | 15 | 1.00 [1.000; 1.000] | 0.80 (5) |
| 3 | khoai tây | 15 | 12 | 0.80 [0.600; 1.000] | 1.00 (5) |
| 4 | hành tây | 15 | 15 | 1.00 [1.000; 1.000] | 0.60 (5) |
| 5 | tỏi | 15 | 15 | 1.00 [1.000; 1.000] | 1.00 (6) |
| 6 | dưa leo | 15 | 14 | 0.93 [0.800; 1.000] | 0.80 (5) |
| 7 | bí đỏ | 15 | 14 | 0.93 [0.800; 1.000] | 1.00 (5) |
| 8 | bắp cải | 15 | 13 | 0.87 [0.667; 1.000] | 0.83 (6) |
| 9 | súp lơ xanh | 15 | 15 | 1.00 [1.000; 1.000] | 1.00 (5) |
| 10 | súp lơ trắng | 11 | 9 | 0.82 [0.545; 1.000] | 1.00 (5) |
| 11 | cà tím | 15 | 15 | 1.00 [1.000; 1.000] | 1.00 (5) |
| 12 | ớt | 15 | 15 | 1.00 [1.000; 1.000] | 1.00 (5) |
| 13 | khổ qua | 15 | 11 | 0.73 [0.533; 0.933] | 0.83 (6) |
| 14 | bầu | 9 | 1 | 0.11 [0.000; 0.333] | 0.12 (8) |
| 15 | củ cải trắng | 13 | 12 | 0.92 [0.769; 1.000] | 0.50 (4) |
| 16 | khoai lang | 12 | 11 | 0.92 [0.750; 1.000] | 1.00 (6) |
| 17 | rau muống | 6 | 4 | 0.67 [0.333; 1.000] | 1.00 (4) |
| 18 | chuối | 15 | 14 | 0.93 [0.800; 1.000] | 1.00 (5) |
| 19 | cam | 15 | 14 | 0.93 [0.800; 1.000] | 1.00 (5) |
| 20 | xoài | 15 | 15 | 1.00 [1.000; 1.000] | 0.38 (8) |
| 21 | dưa hấu | 15 | 12 | 0.80 [0.600; 1.000] | 0.62 (8) |
| 22 | thanh long | 14 | 13 | 0.93 [0.786; 1.000] | 0.86 (7) |
| 23 | dứa | 15 | 14 | 0.93 [0.800; 1.000] | 1.00 (5) |
| 24 | đu đủ | 15 | 14 | 0.93 [0.800; 1.000] | 1.00 (6) |
| 25 | ổi | 10 | 6 | 0.60 [0.300; 0.900] | 1.00 (6) |
| 26 | chôm chôm | 14 | 13 | 0.93 [0.786; 1.000] | 1.00 (7) |
| 27 | mít | 14 | 13 | 0.93 [0.786; 1.000] | 0.88 (8) |
| 28 | sầu riêng | 15 | 13 | 0.87 [0.667; 1.000] | 0.78 (9) |
| 29 | nhãn | 8 | 8 | 1.00 [1.000; 1.000] | 1.00 (6) |
| 30 | vải | 6 | 6 | 1.00 [1.000; 1.000] | 1.00 (8) |

### 2b. 10 cặp nhầm nhiều nhất (thật → dự đoán: số ảnh / n lớp thật)

1. 13 khổ qua → 6 dưa leo: 3/15
2. 14 bầu → 15 củ cải trắng: 3/9
3. 14 bầu → 20 xoài: 3/9
4. 1 cà chua → 11 cà tím: 2/15
5. 3 khoai tây → 20 xoài: 2/15
6. 14 bầu → 18 chuối: 2/9
7. 3 khoai tây → 29 nhãn: 1/15
8. 6 dưa leo → 12 ớt: 1/15
9. 7 bí đỏ → 19 cam: 1/15
10. 8 bắp cải → 4 hành tây: 1/15

### 2c. 5 nhóm dễ nhầm (quy tắc 11, chỉ số đo được)

Tỉ lệ nhầm trong nhóm = ảnh của nhóm bị đoán sang lớp khác TRONG nhóm / tổng ảnh nhóm.

| Nhóm | test_v2 | dev_ext |
|---|---|---|
| bông cải xanh–súp lơ | 0/26 = 0.0% | 0/10 = 0.0% |
| bầu–dưa leo | 0/24 = 0.0% | 0/13 = 0.0% |
| chôm chôm–vải | 0/20 = 0.0% | 0/15 = 0.0% |
| mít–sầu riêng | 1/29 = 3.4% | 0/17 = 0.0% |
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
| bầu | 0 | 1 | 8 | 9 |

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
| nhãn | 8 | 0 | 0 | 8 |
| vải | 0 | 6 | 0 | 6 |

Tỉ lệ nhầm trong nhóm: 0/14 = 0.00%


### 2d. Mít / sầu riêng theo dạng ảnh (dang_anh)

| | test_v2 | dev_ext |
|---|---|---|
| Mít nguyên quả | 12/12 [1.000; 1.000] | 2/3 |
| Mít múi | 1/2 [0.000; 1.000] | 5/5 |
| Sầu riêng nguyên quả | 5/6 [0.500; 1.000] | 6/6 |
| Sầu riêng múi | 8/9 [0.667; 1.000] | 1/3 |

## 3. Hiệu chỉnh và từ chối trên test_v2

- ECE (15 bin) trước / sau T: 0.1505 / 0.0380; NLL 0.5309 / 0.4108.

| Điểm | AUROC | AUROC nhóm gần / xa | FPR@TPR95 |
|---|---|---|---|
| msp | 0.8228 | 0.8003 / 0.9072 | 76.0% |
| energy | 0.7573 | 0.7333 / 0.8475 | 77.1% |
| margin | 0.8209 | 0.8000 / 0.8994 | 77.0% |

## 4. Chế độ 3 mức trên test_v2 (ngưỡng cố định từ thresholds_v3.json)

Trong phạm vi (402 ảnh): (a) nhận đúng 52.2% (210), (a') nhận sai 0.0% (0), (b) có thể là + đúng trong top-3 27.6% (111), (b') có thể là + không trong top-3 0.7% (3), (c) từ chối 19.4% (78).

Ngoài phạm vi (69 ảnh, 19 nhóm, mỗi nhóm trọng số 1): nhận thẳng 2.6%, "có thể là" 39.1%, từ chối 58.2% (theo số ảnh: 2 / 26 / 41). Ràng buộc khi chọn ngưỡng trên dev_ext là nhận thẳng ≤ 15%, lọt (nhận + có thể là) ≤ 50%; trên test_v2 đây là số đo, không được chỉnh lại.

## 5. Tệp

runs/v3-aug-manh-bo-sung/test_v2/: logits.npz, rows.csv, metrics.json, per_class.csv, confusion_matrix.csv, confusable.md, predictions.csv, so_sanh.json.
