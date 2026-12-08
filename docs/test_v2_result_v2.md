# Kết quả kiểm thử cuối trên test_v2 — v2-aug-manh-bo-sung

Chạy **một lần** lúc 2026-12-09T03:04:21 bằng `src/eval_test.py --tap test_v2 --confirm-final` (log: data_meta/test_runs.csv). Checkpoint SHA-256 `d8b926ce39aebc4a978a2e44917b982e45f9ed2e588ace2dd044f7d1660f31b8` (như docs/freeze_v2.md). Không chỉnh gì sau lần chạy: T = 0.609796371769193, t_cao = 0.9927839854064561, t_thap = 0.8597313822648258 lấy nguyên từ data_meta/thresholds_v2.json. Logits lưu tại `runs/v2-aug-manh-bo-sung/test_v2/logits.npz` (SHA-256 `be323fba7ef08bc4…`); mọi số dưới đây tính lại được từ tệp đó bằng `--tu_logits`, không cần đọc lại ảnh.

test_v2: 402 ảnh trong phạm vi (30 lớp) + 69 ảnh ngoài phạm vi (19 nhóm), ảnh công khai Open Images V7 + Openverse/Flickr (CC), tác giả không có trong mọi tập khác, lọc trùng pHash/cosine với mọi tập, duyệt tay; khóa docs/test_v2_lock.md (SHA-256 f3bf724a…). **Không phải ảnh tự chụp** (tập test tự chụp theo quy tắc 4 là phần riêng). Bootstrap: percentile, 2000 lần lấy lại ảnh, seed 42.

## 1. So sánh test_v2 / dev_ext / val_sạch

dev_ext đã dùng để chọn mô hình, T và ngưỡng → số dev_ext lạc quan; val_sạch cùng nguồn với train và T khớp trên chính val_sạch → lạc quan hơn nữa. test_v2 là con số không thiên lệch duy nhất.

| Chỉ số | test_v2 | dev_ext | val_sạch |
|---|---|---|---|
| n trong / ngoài phạm vi | 402 / 69 | 182 / 51 | 5007 / 11788 (oos_val) |
| top-1 [CI 95%] | **0.878** [0.846; 0.908] | 0.835 [0.780; 0.885] | 0.978 |
| top-3 [CI 95%] | **0.960** [0.940; 0.980] | 0.929 [0.890; 0.962] | 0.994 |
| macro-F1 [CI 95%] | **0.861** [0.816; 0.893] | 0.831 [0.757; 0.871] | 0.976 |
| ECE trước → sau T | 0.112 → 0.049 | 0.121 → 0.071 | 0.110 → 0.005 |
| AUROC từ chối msp / energy / margin | 0.856 / 0.810 / 0.854 | 0.726 / 0.700 / 0.723 | 0.935 / 0.857 / 0.937 |
| 3 mức, trong phạm vi: (a) nhận đúng | 45.0% | 39.0% | 78.2% |
| (a') nhận sai | 0.5% | 0.0% | 0.2% |
| (b) có thể là, lớp đúng trong top-3 | 35.6% | 35.7% | 18.3% |
| (b') có thể là, không trong top-3 | 0.7% | 0.5% | 0.0% |
| (c) từ chối | 18.2% | 24.7% | 3.3% |
| (a)+(b) | **80.6%** | 74.7% | 96.5% |
| 3 mức, ngoài phạm vi (trọng số nhóm): nhận thẳng | **1.3%** | 9.2% | 6.4% |
| vào "có thể là" | 29.7% | 39.0% | 33.5% |
| từ chối | 68.9% | 51.8% | 60.1% |

val_sạch: ngoài phạm vi = toàn bộ oos_val, trọng số mỗi tên = 1; dev_ext/test_v2: trọng số mỗi nhóm tu_khoa = 1.

## 2. Phân loại trên test_v2

- top-1 0.8781 [0.846; 0.908], top-3 0.9602 [0.940; 0.980], macro-F1 0.8607 [0.816; 0.893].
- Theo nguồn ảnh: .

### 2a. Từng lớp (top-1, CI 95% bootstrap trong lớp; ma trận đầy đủ: runs/.../test_v2/confusion_matrix.csv)

| class_id | lớp | n | đúng | top-1 [CI 95%] | dev_ext top-1 |
|---|---|---|---|---|---|
| 1 | cà chua | 15 | 14 | 0.93 [0.800; 1.000] | 1.00 (9) |
| 2 | cà rốt | 15 | 15 | 1.00 [1.000; 1.000] | 0.60 (5) |
| 3 | khoai tây | 15 | 14 | 0.93 [0.800; 1.000] | 1.00 (5) |
| 4 | hành tây | 15 | 14 | 0.93 [0.800; 1.000] | 0.80 (5) |
| 5 | tỏi | 15 | 15 | 1.00 [1.000; 1.000] | 0.83 (6) |
| 6 | dưa leo | 15 | 15 | 1.00 [1.000; 1.000] | 1.00 (5) |
| 7 | bí đỏ | 15 | 14 | 0.93 [0.800; 1.000] | 1.00 (5) |
| 8 | bắp cải | 15 | 14 | 0.93 [0.800; 1.000] | 0.83 (6) |
| 9 | súp lơ xanh | 15 | 15 | 1.00 [1.000; 1.000] | 1.00 (5) |
| 10 | súp lơ trắng | 11 | 9 | 0.82 [0.545; 1.000] | 1.00 (5) |
| 11 | cà tím | 15 | 15 | 1.00 [1.000; 1.000] | 1.00 (5) |
| 12 | ớt | 15 | 15 | 1.00 [1.000; 1.000] | 0.80 (5) |
| 13 | khổ qua | 15 | 12 | 0.80 [0.600; 1.000] | 1.00 (6) |
| 14 | bầu | 9 | 4 | 0.44 [0.111; 0.778] | 0.25 (8) |
| 15 | củ cải trắng | 13 | 11 | 0.85 [0.615; 1.000] | 0.50 (4) |
| 16 | khoai lang | 12 | 5 | 0.42 [0.167; 0.667] | 0.50 (6) |
| 17 | rau muống | 6 | 2 | 0.33 [0.000; 0.667] | 1.00 (4) |
| 18 | chuối | 15 | 13 | 0.87 [0.667; 1.000] | 1.00 (5) |
| 19 | cam | 15 | 13 | 0.87 [0.667; 1.000] | 1.00 (5) |
| 20 | xoài | 15 | 13 | 0.87 [0.667; 1.000] | 0.62 (8) |
| 21 | dưa hấu | 15 | 10 | 0.67 [0.400; 0.867] | 0.62 (8) |
| 22 | thanh long | 14 | 14 | 1.00 [1.000; 1.000] | 0.86 (7) |
| 23 | dứa | 15 | 15 | 1.00 [1.000; 1.000] | 1.00 (5) |
| 24 | đu đủ | 15 | 14 | 0.93 [0.800; 1.000] | 1.00 (6) |
| 25 | ổi | 10 | 6 | 0.60 [0.300; 0.900] | 1.00 (6) |
| 26 | chôm chôm | 14 | 13 | 0.93 [0.786; 1.000] | 1.00 (7) |
| 27 | mít | 14 | 13 | 0.93 [0.786; 1.000] | 0.75 (8) |
| 28 | sầu riêng | 15 | 13 | 0.87 [0.667; 1.000] | 0.89 (9) |
| 29 | nhãn | 8 | 7 | 0.88 [0.625; 1.000] | 0.50 (6) |
| 30 | vải | 6 | 6 | 1.00 [1.000; 1.000] | 1.00 (8) |

### 2b. 10 cặp nhầm nhiều nhất (thật → dự đoán: số ảnh / n lớp thật)

1. 16 khoai lang → 3 khoai tây: 6/12
2. 13 khổ qua → 6 dưa leo: 3/15
3. 14 bầu → 7 bí đỏ: 2/9
4. 14 bầu → 20 xoài: 2/9
5. 1 cà chua → 11 cà tím: 1/15
6. 3 khoai tây → 29 nhãn: 1/15
7. 4 hành tây → 5 tỏi: 1/15
8. 7 bí đỏ → 2 cà rốt: 1/15
9. 8 bắp cải → 6 dưa leo: 1/15
10. 10 súp lơ trắng → 8 bắp cải: 1/11

### 2c. 5 nhóm dễ nhầm (quy tắc 11, chỉ số đo được)

Tỉ lệ nhầm trong nhóm = ảnh của nhóm bị đoán sang lớp khác TRONG nhóm / tổng ảnh nhóm.

| Nhóm | test_v2 | dev_ext |
|---|---|---|
| bông cải xanh–súp lơ | 0/26 = 0.0% | 0/10 = 0.0% |
| bầu–dưa leo | 0/24 = 0.0% | 0/13 = 0.0% |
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
| dưa leo | 15 | 0 | 0 | 15 |
| bầu | 0 | 4 | 5 | 9 |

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
| Mít múi | 1/2 [0.000; 1.000] | 4/5 |
| Sầu riêng nguyên quả | 5/6 [0.500; 1.000] | 6/6 |
| Sầu riêng múi | 8/9 [0.667; 1.000] | 2/3 |

## 3. Hiệu chỉnh và từ chối trên test_v2

- ECE (15 bin) trước / sau T: 0.1124 / 0.0494; NLL 0.5496 / 0.4820.

| Điểm | AUROC | AUROC nhóm gần / xa | FPR@TPR95 |
|---|---|---|---|
| msp | 0.8561 | 0.8430 / 0.9051 | 73.2% |
| energy | 0.8096 | 0.8026 / 0.8361 | 74.1% |
| margin | 0.8536 | 0.8412 / 0.9002 | 80.8% |

## 4. Chế độ 3 mức trên test_v2 (ngưỡng cố định từ thresholds_v2.json)

Trong phạm vi (402 ảnh): (a) nhận đúng 45.0% (181), (a') nhận sai 0.5% (2), (b) có thể là + đúng trong top-3 35.6% (143), (b') có thể là + không trong top-3 0.7% (3), (c) từ chối 18.2% (73).

Ngoài phạm vi (69 ảnh, 19 nhóm, mỗi nhóm trọng số 1): nhận thẳng 1.3%, "có thể là" 29.7%, từ chối 68.9% (theo số ảnh: 1 / 21 / 47). Ràng buộc khi chọn ngưỡng trên dev_ext là nhận thẳng ≤ 15%, lọt (nhận + có thể là) ≤ 50%; trên test_v2 đây là số đo, không được chỉnh lại.

## 5. Tệp

runs/v2-aug-manh-bo-sung/test_v2/: logits.npz, rows.csv, metrics.json, per_class.csv, confusion_matrix.csv, confusable.md, predictions.csv, so_sanh.json.
