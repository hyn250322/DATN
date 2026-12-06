# Báo cáo loại ảnh trùng (Việc 3)

Sinh bởi `python -I src/dedupe.py --run-name dedupe-20261020-v2` (log/thời gian ở runs/dedupe-20261020-v2/). Không xóa file nào; chỉ ghi trang_thai trong data_meta/images_metadata.csv.

Tham số: pHash 64 bit, gần trùng nếu Hamming ≤ 6 (chỉ so trong cùng lớp); invalid nếu không mở được hoặc cạnh ngắn < 100 px. Nhóm trùng gom bắc cầu (A~B, B~C → một nhóm); giữ 1 ảnh/nhóm.

Tổng: 51926 ảnh; ok 31071; duplicate_removed 20851; invalid 4.

## 1. Số ảnh trước → sau dedupe theo lớp × bộ

Cột "Sau (không bắc cầu)" chỉ để so sánh: giữ mọi ảnh không nằm trong ngưỡng của một ảnh đã giữ (không ghi vào metadata).

| class_id | Tên | S4 | S6 | S7 | S9 | S12 | Tổng trước | Tổng sau | Giảm | < 500 sau | Sau (không bắc cầu) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | cà chua | 1400 → 1330 | 880 → 10 | 257 → 256 | 0 | 604 → 586 | 3141 | 2182 | 31% |  | 2239 |
| 2 | cà rốt | 1400 → 345 | 631 → 484 | 0 | 0 | 620 → 373 | 2651 | 1202 | 55% |  | 1364 |
| 3 | khoai tây | 1400 → 830 | 127 → 19 | 0 | 0 | 615 → 433 | 2142 | 1282 | 40% |  | 1337 |
| 4 | hành tây | 0 | 644 → 355 | 0 | 0 | 0 | 644 | 355 | 45% | **YẾU** | 355 |
| 5 | tỏi | 0 | 642 → 370 | 0 | 0 | 0 | 642 | 370 | 42% | **YẾU** | 370 |
| 6 | dưa leo | 1400 → 655 | 644 → 466 | 248 → 243 | 0 | 608 → 308 | 2900 | 1672 | 42% |  | 1822 |
| 7 | bí đỏ | 1400 → 244 | 1050 → 752 | 0 | 0 | 0 | 2450 | 996 | 59% |  | 1087 |
| 8 | bắp cải | 1400 → 1047 | 142 → 82 | 0 | 0 | 0 | 1542 | 1129 | 27% |  | 1196 |
| 9 | bông cải xanh | 1400 → 895 | 550 → 400 | 0 | 0 | 0 | 1950 | 1295 | 34% |  | 1395 |
| 10 | súp lơ | 1400 → 1144 | 632 → 329 | 0 | 0 | 0 | 2032 | 1473 | 28% |  | 1526 |
| 11 | cà tím | 1400 → 1062 | 134 → 67 | 0 | 450 → 386 | 0 | 1984 | 1515 | 24% |  | 1585 |
| 12 | ớt | 0 | 637 → 164 | 230 → 228 | 450 → 424 | 0 | 1317 | 816 | 38% |  | 816 |
| 13 | khổ qua | 1400 → 132 | 1050 → 493 | 0 | 450 → 420 | 0 | 2900 | 1045 | 64% |  | 1201 |
| 14 | bầu | 1400 → 135 | 1050 → 490 | 0 | 0 | 0 | 2450 | 625 | 74% |  | 813 |
| 15 | củ cải trắng | 1400 → 223 | 1050 → 689 | 0 | 0 | 0 | 2450 | 912 | 63% |  | 1010 |
| 16 | khoai lang | 0 | 619 → 403 | 0 | 0 | 0 | 619 | 403 | 35% | **YẾU** | 403 |
| 17 | rau muống | 0 | 0 | 251 → 246 | 0 | 0 | 251 | 246 | 2% | **YẾU** | 246 |
| 18 | chuối | 0 | 1040 → 474 | 803 → 782 | 450 → 382 | 624 → 594 | 2917 | 2232 | 23% |  | 2304 |
| 19 | cam | 0 | 636 → 319 | 0 | 0 | 609 → 572 | 1245 | 891 | 28% |  | 904 |
| 20 | xoài | 0 | 650 → 264 | 512 → 490 | 450 → 384 | 605 → 584 | 2217 | 1722 | 22% |  | 1726 |
| 21 | dưa hấu | 0 | 687 → 380 | 0 | 0 | 0 | 687 | 380 | 45% | **YẾU** | 387 |
| 22 | thanh long | 0 | 550 → 179 | 0 | 450 → 420 | 0 | 1000 | 599 | 40% |  | 599 |
| 23 | dứa | 0 | 691 → 230 | 0 | 450 → 410 | 0 | 1141 | 640 | 44% |  | 643 |
| 24 | đu đủ | 1400 → 608 | 550 → 431 | 0 | 450 → 360 | 0 | 2400 | 1399 | 42% |  | 1577 |
| 25 | ổi | 0 | 1074 → 639 | 262 → 257 | 450 → 136 | 0 | 1786 | 1032 | 42% |  | 1035 |
| 26 | chôm chôm | 0 | 1167 → 754 | 257 → 255 | 450 → 242 | 0 | 1874 | 1251 | 33% |  | 1254 |
| 27 | mít | 0 | 549 → 351 | 0 | 450 → 411 | 0 | 999 | 762 | 24% |  | 763 |
| 28 | sầu riêng | 0 | 0 | 0 | 450 → 410 | 0 | 450 | 410 | 9% | **YẾU** | 412 |
| 29 | nhãn | 0 | 1068 → 756 | 293 → 290 | 450 → 27 | 0 | 1811 | 1073 | 41% |  | 1078 |
| 30 | vải | 0 | 1058 → 886 | 276 → 276 | 0 | 0 | 1334 | 1162 | 13% |  | 1162 |

## 2. Cặp trùng giữa các bộ

Đếm cạnh trực tiếp (cặp ảnh có cùng sha256 hoặc Hamming ≤ ngưỡng), cùng lớp, khác bộ.

| Cặp bộ | Số cặp | Theo khoảng cách Hamming (d: số cặp) |
|---|---|---|
| S4–S6 | 11861 | 0: 4363, 2: 1805, 4: 2503, 6: 3190 |
| S4–S12 | 3249 | 0: 1072, 2: 558, 4: 764, 6: 855 |
| S6–S9 | 2514 | 0: 1876, 2: 356, 4: 131, 6: 151 |
| S6–S12 | 731 | 0: 581, 2: 113, 4: 15, 6: 22 |
| S6–S7 | 151 | 0: 76, 2: 36, 4: 17, 6: 22 |
| S7–S9 | 51 | 0: 21, 2: 13, 4: 7, 6: 10 |
| S9–S12 | 12 | 0: 9, 2: 3 |
| S7–S12 | 8 | 0: 2, 2: 2, 4: 1, 6: 3 |

### S4–S6 theo lớp

| class_id | Tên | Ảnh S6 trùng ≥1 ảnh S4 | Tổng ảnh S6 của lớp | Tỉ lệ |
|---|---|---|---|---|
| 7 | bí đỏ | 1050 | 1050 | 100% |
| 8 | bắp cải | 26 | 142 | 18% |
| 9 | bông cải xanh | 8 | 550 | 1% |
| 10 | súp lơ | 13 | 632 | 2% |
| 13 | khổ qua | 1050 | 1050 | 100% |
| 14 | bầu | 1050 | 1050 | 100% |
| 15 | củ cải trắng | 1050 | 1050 | 100% |

## 3. Rò rỉ giữa train gốc và val/test gốc trong cùng bộ

Số ảnh val/test gốc nằm chung nhóm trùng với ít nhất 1 ảnh train gốc của cùng bộ.

| Bộ | Split gốc có trong bộ | Nhóm rò rỉ | Ảnh val gốc bị rò | Ảnh test gốc bị rò |
|---|---|---|---|---|
| S4 | test: 2600, train: 13000, val: 2600 | 1069 | 1102 (42%) | 1090 (42%) |
| S6 | test: 1400, train: 18802 | 1219 | 0 (0%) | 1400 (100%) |
| S7 | test: 356, train: 2424, val: 609 | 20 | 20 (3%) | 0 (0%) |
| S9 | train: 5200, val: 650 | 89 | 90 (14%) | 0 (0%) |
| S12 | none: 4285 | 0 | 0 (0%) | 0 (0%) |

## 4. Cùng sha256 nhưng khác lớp (mâu thuẫn nhãn, chỉ báo)

Số nhóm: 3.

- S6-001090 (lớp 3, data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/test/Potato/Potato7.jpg); S6-015039 (lớp 3, data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Potato/Potato7.jpg); S6-018389 (lớp 16, data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Sweet Potato/Sweet Potato3.jpg); S6-018702 (lớp 16, data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Sweet Potato/Sweet Potato69.jpg)
- S6-004575 (lớp 9, data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Broccoli/Broccoli19.jpg); S6-004810 (lớp 9, data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Broccoli/Broccoli400.jpg); S6-006005 (lớp 10, data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Cauliflower/Cauliflower420.jpg)
- S6-004649 (lớp 9, data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Broccoli/Broccoli256.jpg); S6-006059 (lớp 10, data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Cauliflower/Cauliflower47.jpg)

## 5. Nhóm trùng và ảnh invalid

Số nhóm trùng: 8770. Phân bố cỡ nhóm (cỡ: số nhóm): 2: 5893, 3: 1195, 4: 657, 5: 251, 6: 213, 7: 91, 8: 106, 9: 67, 10: 55, 11: 40, 12: 28, 13: 20, 14: 16, 15: 16, 16: 12, 17: 5, 18: 3, 19: 6, 20: 8, 21: 6, 22: 3, 23: 3, 24: 6, 25: 6, 26: 5, 27: 6, 28: 1, 29: 2, 30: 1, 31: 2, 32: 2, 33: 3, 34: 1, 35: 3, 36: 3, 39: 2, 42: 1, 43: 1, 44: 1, 45: 1, 46: 2, 48: 1, 49: 1, 50: 1, 51: 1, 53: 1, 55: 1, 57: 2, 60: 1, 61: 1, 62: 1, 68: 1, 69: 1, 71: 1, 75: 1, 78: 2, 87: 1, 102: 1, 128: 2, 129: 1, 132: 1, 137: 1, 160: 1, 259: 1, 263: 1.

Nhóm có ảnh cách ảnh đại diện > 6 (do bắc cầu): 781; số ảnh như vậy: 5421. Kiểm tra bằng mắt: nhóm lớn nhất (263 ảnh cà chua S6) là một quả cà chua chụp xoay nhiều góc; nhóm 160 ảnh cà rốt S4–S12 là ảnh chụp liên tiếp cùng cảnh, cùng tay cầm.

Ảnh invalid: 4 (cạnh ngắn 70: 2, cạnh ngắn 53: 1, cạnh ngắn 93: 1).

Invalid theo bộ, lớp: S7/lớp 18: 1, S9/lớp 23: 1, S9/lớp 25: 1, S9/lớp 29: 1.

## 6. Lớp yếu (< 500 ảnh sau dedupe)

| class_id | Tên | Sau dedupe | Theo bộ |
|---|---|---|---|
| 4 | hành tây | 355 | S6: 355 |
| 5 | tỏi | 370 | S6: 370 |
| 16 | khoai lang | 403 | S6: 403 |
| 17 | rau muống | 246 | S7: 246 |
| 21 | dưa hấu | 380 | S6: 380 |
| 28 | sầu riêng | 410 | S9: 410 |

## 7. Thời gian chạy

| Bước | Giây |
|---|---|
| 1_liet_ke | 46.9 |
| 2_bam | 271.2 |
| 3_so_trung | 2.6 |
| 4_gan_nhom | 0.3 |

## 8. Nhãn mâu thuẫn (label_conflict)

Theo quyết định người dùng: mọi ảnh trong 3 nhóm cùng sha256 khác lớp (mục 4) -> trang_thai = label_conflict: 9 ảnh. Không xóa file.

Hệ quả: 2 dup_group mất ảnh đại diện (ảnh ok cũ nay là label_conflict) và không còn ảnh nào ok — không chọn lại đại diện (chờ người dùng quyết nếu cần): D05114, D08112.

## 9. Kiểm tra cà chua S6

S6 cà chua: 880 ảnh; duplicate_removed 870; ok 10. Không đổi trạng thái ở bước này.

| Bộ của ảnh đại diện | Số ảnh S6 bị loại |
|---|---|
| S6 | 783 |
| S12 | 85 |
| S7 | 2 |

Số dup_group chứa các ảnh bị loại: 90; 5 nhóm lớn nhất (số ảnh S6 bị loại): D04976: 262 (cỡ nhóm 263), D04977: 258 (cỡ nhóm 259), D04978: 135 (cỡ nhóm 137), D04975: 127 (cỡ nhóm 129), D08160: 2 (cỡ nhóm 4).

Cùng sha256 với đại diện: 4. Khoảng cách pHash tới ảnh đại diện (khoảng: số ảnh): 0–3: 118, 4–7: 80, 8–11: 122, 12–15: 225, 16–19: 207, 20–23: 76, 24–64: 42.

Contact sheet 20 cặp (seed=42): docs/samples/check_tomato_S6_1.jpg, docs/samples/check_tomato_S6_2.jpg. Ô lẻ = ảnh bị loại, ô chẵn ngay sau = ảnh đại diện.

Nhận xét bằng mắt (2026-10-20, 20 cặp seed=42): 18/20 cặp là các khung hình của cùng một quả cà chua (hoặc vài quả rất giống nhau) chụp xoay nhiều góc trên nền trắng, kiểu Fruits-360 — nằm trong 4 nhóm lớn D04975–D04978; vài cặp (vd. tấm 1 ô 3/4) không phân biệt được là cùng quả ở góc khác hay hai quả khác. 2/20 cặp (đại diện ở S12) là cùng một ảnh. Kết luận: phần lớn ảnh cà chua S6 là khung hình xoay của rất ít quả; S6 đóng góp ít ảnh độc lập cho lớp này.

| Cặp | Tấm/ô | Ảnh bị loại | Tấm/ô | Ảnh đại diện (bộ) | Hamming tới đại diện | Cỡ nhóm |
|---|---|---|---|---|---|---|
| 1 | 1/1 | S6-019345 | 1/2 | S6-001304 (S6) | 8 | 259 |
| 2 | 1/3 | S6-018804 | 1/4 | S6-001302 (S6) | 12 | 263 |
| 3 | 1/5 | S6-001330 | 1/6 | S6-001301 (S6) | 4 | 129 |
| 4 | 1/7 | S6-019450 | 1/8 | S12-004218 (S12) | 0 | 2 |
| 5 | 1/9 | S6-018972 | 1/10 | S6-001302 (S6) | 16 | 263 |
| 6 | 1/11 | S6-018941 | 1/12 | S6-001302 (S6) | 12 | 263 |
| 7 | 1/13 | S6-018919 | 1/14 | S6-001302 (S6) | 12 | 263 |
| 8 | 1/15 | S6-018832 | 1/16 | S6-001302 (S6) | 2 | 263 |
| 9 | 1/17 | S6-019445 | 1/18 | S6-001301 (S6) | 4 | 129 |
| 10 | 1/19 | S6-018794 | 1/20 | S6-001302 (S6) | 16 | 263 |
| 11 | 2/1 | S6-019383 | 2/2 | S6-001302 (S6) | 14 | 263 |
| 12 | 2/3 | S6-019449 | 2/4 | S12-003797 (S12) | 0 | 4 |
| 13 | 2/5 | S6-019249 | 2/6 | S6-001302 (S6) | 20 | 263 |
| 14 | 2/7 | S6-018779 | 2/8 | S6-001305 (S6) | 4 | 137 |
| 15 | 2/9 | S6-019295 | 2/10 | S6-001301 (S6) | 16 | 129 |
| 16 | 2/11 | S6-019123 | 2/12 | S6-001302 (S6) | 24 | 263 |
| 17 | 2/13 | S6-001337 | 2/14 | S6-001305 (S6) | 16 | 137 |
| 18 | 2/15 | S6-001335 | 2/16 | S6-001302 (S6) | 10 | 263 |
| 19 | 2/17 | S6-018785 | 2/18 | S6-001302 (S6) | 4 | 263 |
| 20 | 2/19 | S6-018914 | 2/20 | S6-001302 (S6) | 10 | 263 |

