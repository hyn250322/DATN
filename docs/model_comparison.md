# So sánh mô hình (Phần B / Việc 7)

Sinh bởi `src/model_comparison_b.py`. **Không dùng test_ext, không dùng ảnh test tự chụp, không dùng de_danh của OOS.**
Hai nhóm số: (1) val_sạch + OOS_val công khai (cùng nguồn với train); (2) **dev_ext** — ảnh công khai bên ngoài đã
duyệt (Wikimedia / iNaturalist), khác nguồn với train: 182 ảnh của 30 lớp + 51 ảnh ngoài phạm vi (19 nhóm). dev_ext nhỏ → sai số lớn (1 ảnh ≈ 0,5 điểm % top-1; 1 ảnh ngoài phạm vi ≈ 2 điểm % FPR).

Cấu hình huấn luyện chung (train.py mặc định, như baseline): 10 epoch, early stopping patience 3 theo top-1 val, seed 42, cap 800 ảnh/lớp/epoch, 224 px, batch 64, AdamW lr 5e-4 wd 0.05, cosine (eta_min 1e-6), không label smoothing, không class_weight, AMP. baseline-mnv3 chạy trước đó (Kaggle T4); cmp-effl0, cmp-mnv3s chạy bằng `kaggle kernels push` (kaggle/compare_b.ipynb, GPU T4, Private).

## 1. Huấn luyện

| Run | Mô hình timm | epoch tốt nhất / đã chạy | thời gian GPU |
|---|---|---|---|
| baseline-mnv3 | mobilenetv3_large_100.ra_in1k | 8 / 10 | trước đó (không đo lại) |
| cmp-effl0 | tf_efficientnet_lite0.in1k | 10 / 10 | 38 phút (thời gian cả kernel, Tesla T4 ×2 được cấp, train.py dùng 1) |
| cmp-mnv3s | mobilenetv3_small_100.lamb_in1k | 10 / 10 | 35 phút (thời gian cả kernel, Tesla T4 ×2 được cấp, train.py dùng 1) |

## 2. Phân loại

Khoảng tin cậy 95% của top-1 dev_ext: bootstrap percentile (2000 lần lấy lại ảnh có hoàn lại, seed 42).

| Run | val_sạch top-1 | top-3 | macro-F1 | dev_ext top-1 [CI 95%] | top-3 | macro-F1 |
|---|---|---|---|---|---|---|
| baseline-mnv3 | 0.9758 | 0.9934 | 0.9730 | 0.7692 [0.709; 0.830] | 0.9011 | 0.7605 |
| cmp-effl0 | 0.9734 | 0.9916 | 0.9682 | 0.7582 [0.698; 0.819] | 0.8681 | 0.7411 |
| cmp-mnv3s | 0.9619 | 0.9882 | 0.9589 | 0.6813 [0.615; 0.747] | 0.8462 | 0.6696 |

dev_ext theo nguồn ảnh (top-1, n):

- baseline-mnv3: wikimedia 0.7740 (n=177), inaturalist 0.6000 (n=5)
- cmp-effl0: wikimedia 0.7627 (n=177), inaturalist 0.6000 (n=5)
- cmp-mnv3s: wikimedia 0.6893 (n=177), inaturalist 0.4000 (n=5)

### 2a. Độ chính xác từng lớp trên dev_ext

Mỗi lớp chỉ 4–9 ảnh dev_ext (~6) → một ảnh đổi 11–25 điểm %; CI 95% bootstrap theo lớp rất rộng, chỉ để thấy mức bất định. "tụt" = top-1 val_sạch − top-1 dev_ext (điểm %). Bảng xếp theo mức tụt trung bình của các mô hình (giảm dần).

| lớp | n dev | baseline-mnv3: dev_ext [CI 95%] / val_sạch / tụt | cmp-effl0: dev_ext [CI 95%] / val_sạch / tụt | cmp-mnv3s: dev_ext [CI 95%] / val_sạch / tụt | tụt TB |
|---|---|---|---|---|---|
| 14 bầu | 8 | 0.25 [0.00; 0.50] / 1.000 / +75 | 0.12 [0.00; 0.38] / 1.000 / +88 | 0.12 [0.00; 0.38] / 0.968 / +84 | +82 |
| 7 bí đỏ | 5 | 0.40 [0.00; 0.80] / 1.000 / +60 | 0.20 [0.00; 0.60] / 1.000 / +80 | 0.40 [0.00; 0.80] / 1.000 / +60 | +67 |
| 15 củ cải trắng | 4 | 0.25 [0.00; 0.75] / 1.000 / +75 | 0.50 [0.00; 1.00] / 1.000 / +50 | 0.50 [0.00; 1.00] / 1.000 / +50 | +58 |
| 8 bắp cải | 6 | 0.67 [0.33; 1.00] / 0.989 / +32 | 0.33 [0.00; 0.67] / 1.000 / +67 | 0.50 [0.17; 0.83] / 0.989 / +49 | +49 |
| 28 sầu riêng | 9 | 0.56 [0.22; 0.89] / 0.961 / +41 | 0.67 [0.33; 0.89] / 0.987 / +32 | 0.33 [0.00; 0.67] / 0.961 / +63 | +45 |
| 3 khoai tây | 5 | 0.60 [0.20; 1.00] / 0.984 / +38 | 0.60 [0.20; 1.00] / 0.951 / +35 | 0.40 [0.00; 0.80] / 0.973 / +57 | +44 |
| 27 mít | 8 | 0.62 [0.25; 0.88] / 0.973 / +35 | 0.75 [0.38; 1.00] / 0.947 / +20 | 0.50 [0.12; 0.88] / 0.960 / +46 | +33 |
| 21 dưa hấu | 8 | 0.88 [0.62; 1.00] / 0.985 / +11 | 0.50 [0.12; 0.88] / 0.941 / +44 | 0.50 [0.12; 0.88] / 0.926 / +43 | +33 |
| 2 cà rốt | 5 | 0.80 [0.40; 1.00] / 0.984 / +18 | 0.60 [0.20; 1.00] / 0.995 / +39 | 0.60 [0.20; 1.00] / 0.974 / +37 | +32 |
| 29 nhãn | 6 | 0.83 [0.50; 1.00] / 0.990 / +16 | 0.83 [0.50; 1.00] / 0.995 / +16 | 0.50 [0.17; 0.83] / 0.970 / +47 | +26 |
| 20 xoài | 8 | 0.75 [0.50; 1.00] / 0.944 / +19 | 0.88 [0.62; 1.00] / 0.974 / +10 | 0.50 [0.12; 0.88] / 0.931 / +43 | +24 |
| 23 dứa | 5 | 0.80 [0.40; 1.00] / 0.976 / +18 | 0.80 [0.40; 1.00] / 0.976 / +18 | 0.60 [0.20; 1.00] / 0.919 / +32 | +22 |
| 4 hành tây | 5 | 0.60 [0.20; 1.00] / 0.912 / +31 | 0.80 [0.40; 1.00] / 0.882 / +8 | 0.60 [0.20; 1.00] / 0.838 / +24 | +21 |
| 17 rau muống | 4 | 1.00 [1.00; 1.00] / 0.952 / -5 | 1.00 [1.00; 1.00] / 0.952 / -5 | 0.25 [0.00; 0.75] / 0.976 / +73 | +21 |
| 22 thanh long | 7 | 0.71 [0.29; 1.00] / 0.975 / +26 | 0.86 [0.57; 1.00] / 0.966 / +11 | 0.71 [0.43; 1.00] / 0.975 / +26 | +21 |
| 12 ớt | 5 | 0.80 [0.40; 1.00] / 0.955 / +15 | 0.80 [0.40; 1.00] / 0.948 / +15 | 0.60 [0.20; 1.00] / 0.922 / +32 | +21 |
| 11 cà tím | 5 | 0.60 [0.20; 1.00] / 0.975 / +37 | 0.80 [0.40; 1.00] / 0.945 / +14 | 1.00 [1.00; 1.00] / 0.945 / -6 | +15 |
| 16 khoai lang | 6 | 0.67 [0.33; 1.00] / 0.875 / +21 | 0.50 [0.17; 0.83] / 0.850 / +35 | 1.00 [1.00; 1.00] / 0.875 / -12 | +14 |
| 1 cà chua | 9 | 1.00 [1.00; 1.00] / 1.000 / +0 | 0.89 [0.67; 1.00] / 0.997 / +11 | 0.78 [0.44; 1.00] / 0.989 / +21 | +11 |
| 24 đu đủ | 6 | 0.83 [0.50; 1.00] / 0.928 / +9 | 1.00 [1.00; 1.00] / 0.924 / -8 | 0.67 [0.33; 1.00] / 0.897 / +23 | +8 |
| 5 tỏi | 6 | 0.83 [0.50; 1.00] / 0.973 / +14 | 0.83 [0.50; 1.00] / 0.973 / +14 | 1.00 [1.00; 1.00] / 0.945 / -5 | +7 |
| 9 bông cải xanh | 5 | 0.80 [0.40; 1.00] / 0.988 / +19 | 1.00 [1.00; 1.00] / 0.988 / -1 | 1.00 [1.00; 1.00] / 0.982 / -2 | +5 |
| 6 dưa leo | 5 | 1.00 [1.00; 1.00] / 0.979 / -2 | 0.80 [0.40; 1.00] / 0.975 / +18 | 1.00 [1.00; 1.00] / 0.979 / -2 | +4 |
| 13 khổ qua | 6 | 1.00 [1.00; 1.00] / 0.994 / -1 | 0.83 [0.50; 1.00] / 0.989 / +16 | 1.00 [1.00; 1.00] / 0.978 / -2 | +4 |
| 26 chôm chôm | 7 | 0.86 [0.57; 1.00] / 0.992 / +13 | 1.00 [1.00; 1.00] / 1.000 / +0 | 1.00 [1.00; 1.00] / 0.992 / -1 | +4 |
| 19 cam | 5 | 1.00 [1.00; 1.00] / 0.968 / -3 | 1.00 [1.00; 1.00] / 0.974 / -3 | 0.80 [0.40; 1.00] / 0.949 / +15 | +3 |
| 30 vải | 8 | 1.00 [1.00; 1.00] / 0.967 / -3 | 1.00 [1.00; 1.00] / 0.972 / -3 | 0.88 [0.62; 1.00] / 0.949 / +7 | +0 |
| 10 súp lơ | 5 | 1.00 [1.00; 1.00] / 0.988 / -1 | 1.00 [1.00; 1.00] / 0.988 / -1 | 1.00 [1.00; 1.00] / 0.988 / -1 | -1 |
| 25 ổi | 6 | 1.00 [1.00; 1.00] / 0.984 / -2 | 1.00 [1.00; 1.00] / 0.989 / -1 | 1.00 [1.00; 1.00] / 0.978 / -2 | -2 |
| 18 chuối | 5 | 1.00 [1.00; 1.00] / 0.987 / -1 | 1.00 [1.00; 1.00] / 0.979 / -2 | 1.00 [1.00; 1.00] / 0.977 / -2 | -2 |

### 2b. 10 cặp nhầm nhiều nhất trên dev_ext

(thật → dự đoán: số ảnh / số ảnh dev_ext của lớp thật). Nhiều cặp chỉ 1 ảnh nên bằng điểm; bằng điểm thì xếp theo mã lớp thật rồi mã lớp đoán — thứ tự trong nhóm bằng điểm không có ý nghĩa.

- **baseline-mnv3**: 7 bí đỏ → 19 cam: 2/5; 14 bầu → 6 dưa leo: 2/8; 27 mít → 23 dứa: 2/8; 2 cà rốt → 7 bí đỏ: 1/5; 3 khoai tây → 20 xoài: 1/5; 3 khoai tây → 29 nhãn: 1/5; 4 hành tây → 1 cà chua: 1/5; 4 hành tây → 18 chuối: 1/5; 5 tỏi → 4 hành tây: 1/6; 7 bí đỏ → 20 xoài: 1/5
- **cmp-effl0**: 8 bắp cải → 10 súp lơ: 2/6; 16 khoai lang → 3 khoai tây: 2/6; 21 dưa hấu → 2 cà rốt: 2/8; 28 sầu riêng → 27 mít: 2/9; 1 cà chua → 20 xoài: 1/9; 2 cà rốt → 1 cà chua: 1/5; 2 cà rốt → 29 nhãn: 1/5; 3 khoai tây → 20 xoài: 1/5; 3 khoai tây → 29 nhãn: 1/5; 4 hành tây → 9 bông cải xanh: 1/5
- **cmp-mnv3s**: 3 khoai tây → 29 nhãn: 2/5; 14 bầu → 1 cà chua: 2/8; 17 rau muống → 12 ớt: 2/4; 20 xoài → 27 mít: 2/8; 21 dưa hấu → 2 cà rốt: 2/8; 24 đu đủ → 20 xoài: 2/6; 1 cà chua → 2 cà rốt: 1/9; 1 cà chua → 19 cam: 1/9; 2 cà rốt → 7 bí đỏ: 1/5; 2 cà rốt → 24 đu đủ: 1/5

### 2c. Mít / sầu riêng theo dạng ảnh trên dev_ext

dang_anh do người dùng gán (data_meta/dang_anh_27_28.csv, gộp vào external_metadata.csv): nguyen_qua (gồm cả quả bổ đôi còn vỏ) / mui. Rất ít ảnh mỗi ô → CI 95% bootstrap rất rộng.

| Run | 27 mít nguyên quả | 27 mít múi | 28 sầu riêng nguyên quả | 28 sầu riêng múi |
|---|---|---|---|---|
| baseline-mnv3 | 1/3 = 0.33 [0.00; 1.00] | 4/5 = 0.80 [0.40; 1.00] | 5/6 = 0.83 [0.50; 1.00] | 0/3 = 0.00 [0.00; 0.00] |
| cmp-effl0 | 2/3 = 0.67 [0.00; 1.00] | 4/5 = 0.80 [0.40; 1.00] | 5/6 = 0.83 [0.50; 1.00] | 1/3 = 0.33 [0.00; 1.00] |
| cmp-mnv3s | 1/3 = 0.33 [0.00; 1.00] | 3/5 = 0.60 [0.20; 1.00] | 3/6 = 0.50 [0.17; 0.84] | 0/3 = 0.00 [0.00; 0.00] |

## 3. Hiệu chỉnh (temperature scaling)

T khớp trên **toàn bộ val_sạch** (eval_dev_ext.py); ECE 15 bin / NLL đo trên ảnh trong phạm vi của dev_ext. Cột val_B_sạch: số của compare_eval.py (T khớp trên val_A_sạch), để tham khảo.

| Run | T (val_sạch) | ECE dev_ext trước → sau | NLL dev_ext trước → sau | ECE val_B_sạch trước → sau |
|---|---|---|---|---|
| baseline-mnv3 | 1.4851 | 0.1391 → 0.0900 | 1.0979 → 0.8846 | 0.0130 → 0.0084 |
| cmp-effl0 | 1.3705 | 0.1248 → 0.0828 | 1.2753 → 1.0746 | 0.0134 → 0.0100 |
| cmp-mnv3s | 1.4251 | 0.1824 → 0.1197 | 1.4198 → 1.1663 | 0.0161 → 0.0068 |

## 4. Từ chối ảnh ngoài phạm vi

dev_ext: ảnh trong phạm vi vs ảnh ngoài phạm vi của dev_ext, mỗi nhóm ngoài phạm vi tổng trọng số 1. val: val_B_sạch vs OOS_B (compare_eval.py).

| Run | AUROC dev_ext msp | energy | margin | msp gần / xa | FPR@TPR95 dev_ext (msp) | AUROC val msp | energy | margin |
|---|---|---|---|---|---|---|---|---|
| baseline-mnv3 | 0.6602 | 0.6733 | 0.6573 | 0.6297 / 0.7745 | 86.4% | 0.9415 | 0.9382 | 0.9393 |
| cmp-effl0 | 0.6885 | 0.6791 | 0.6760 | 0.6687 / 0.7628 | 79.4% | 0.9417 | 0.9358 | 0.9391 |
| cmp-mnv3s | 0.6515 | 0.6633 | 0.6484 | 0.6335 / 0.7189 | 96.1% | 0.9225 | 0.9192 | 0.9191 |

## 5. Ngưỡng từ chối chọn trên dev_ext

Ba quy tắc như data_meta/thresholds.json; chọn và đo trên CÙNG dev_ext → số tại ngưỡng lạc quan. Chưa ghi vào thresholds.json (chờ duyệt). TPR = tỉ lệ ảnh trong phạm vi được chấp nhận; FPR = tỉ lệ (trọng số) ảnh ngoài phạm vi bị chấp nhận; acc = top-1 trên ảnh được chấp nhận.

**Điểm msp**

| Run | quy tắc | ngưỡng | TPR | FPR | acc chấp nhận | n chấp nhận |
|---|---|---|---|---|---|---|
| baseline-mnv3 | can_bang | 0.625836 | 80.8% | 54.4% | 87.1% | 147 |
| baseline-mnv3 | uu_tien_khong_nhan_nham | 1 | 1.6% | 0.0% | 100.0% | 3 |
| baseline-mnv3 | uu_tien_khong_bo_sot | 0.35489 | 94.5% | 86.4% | 80.2% | 172 |
| cmp-effl0 | can_bang | 0.612595 | 75.8% | 39.5% | 86.2% | 138 |
| cmp-effl0 | uu_tien_khong_nhan_nham | 0.999879 | 8.8% | 0.0% | 100.0% | 16 |
| cmp-effl0 | uu_tien_khong_bo_sot | 0.375239 | 94.5% | 79.4% | 78.5% | 172 |
| cmp-mnv3s | can_bang | 0.848723 | 58.8% | 28.5% | 95.3% | 107 |
| cmp-mnv3s | uu_tien_khong_nhan_nham | 0.999949 | 7.1% | 0.0% | 100.0% | 13 |
| cmp-mnv3s | uu_tien_khong_bo_sot | 0.321869 | 94.5% | 96.1% | 69.8% | 172 |

**Điểm energy**

| Run | quy tắc | ngưỡng | TPR | FPR | acc chấp nhận | n chấp nhận |
|---|---|---|---|---|---|---|
| baseline-mnv3 | can_bang | 10.406 | 74.2% | 46.1% | 88.1% | 135 |
| baseline-mnv3 | uu_tien_khong_nhan_nham | 33.0203 | 0.5% | 0.0% | 100.0% | 1 |
| baseline-mnv3 | uu_tien_khong_bo_sot | 6.87995 | 94.5% | 89.0% | 79.7% | 172 |
| cmp-effl0 | can_bang | 8.54885 | 65.9% | 32.5% | 90.0% | 120 |
| cmp-effl0 | uu_tien_khong_nhan_nham | 17.0325 | 14.8% | 0.0% | 100.0% | 27 |
| cmp-effl0 | uu_tien_khong_bo_sot | 5.18595 | 94.5% | 82.0% | 79.1% | 172 |
| cmp-mnv3s | can_bang | 12.9256 | 53.8% | 22.8% | 93.9% | 98 |
| cmp-mnv3s | uu_tien_khong_nhan_nham | 22.1473 | 12.1% | 0.0% | 100.0% | 22 |
| cmp-mnv3s | uu_tien_khong_bo_sot | 6.83467 | 94.5% | 93.4% | 71.5% | 172 |

**Điểm margin**

| Run | quy tắc | ngưỡng | TPR | FPR | acc chấp nhận | n chấp nhận |
|---|---|---|---|---|---|---|
| baseline-mnv3 | can_bang | 0.400919 | 83.0% | 56.1% | 86.1% | 151 |
| baseline-mnv3 | uu_tien_khong_nhan_nham | 1 | 1.6% | 0.0% | 100.0% | 3 |
| baseline-mnv3 | uu_tien_khong_bo_sot | 0.0774299 | 94.5% | 87.3% | 79.1% | 172 |
| cmp-effl0 | can_bang | 0.804759 | 61.5% | 26.3% | 92.9% | 112 |
| cmp-effl0 | uu_tien_khong_nhan_nham | 0.999814 | 8.8% | 0.0% | 100.0% | 16 |
| cmp-effl0 | uu_tien_khong_bo_sot | 0.0489237 | 94.5% | 95.6% | 78.5% | 172 |
| cmp-mnv3s | can_bang | 0.883155 | 48.4% | 19.3% | 96.6% | 88 |
| cmp-mnv3s | uu_tien_khong_nhan_nham | 0.999934 | 7.1% | 0.0% | 100.0% | 13 |
| cmp-mnv3s | uu_tien_khong_bo_sot | 0.0533037 | 94.5% | 97.4% | 69.8% | 172 |

## 6. Cặp dễ nhầm (quy tắc 11, chỉ số đo được)

Tỉ lệ nhầm trong nhóm = ảnh của nhóm bị đoán sang lớp khác TRONG nhóm / tổng ảnh nhóm. Ma trận con: runs/<run>/dev_ext/confusable.md.

| Run | tập | bông cải xanh–súp lơ | bầu–dưa leo | chôm chôm–vải | mít–sầu riêng | nhãn–vải |
|---|---|---|---|---|---|---|
| baseline-mnv3 | val_sạch | 2/415 | 0/273 | 5/452 | 1/227 | 3/413 |
| baseline-mnv3 | dev_ext | 0/10 | 2/13 | 0/15 | 1/17 | 0/14 |
| cmp-effl0 | val_sạch | 5/415 | 0/273 | 1/452 | 2/227 | 3/413 |
| cmp-effl0 | dev_ext | 0/10 | 1/13 | 0/15 | 2/17 | 0/14 |
| cmp-mnv3s | val_sạch | 2/415 | 2/273 | 4/452 | 1/227 | 6/413 |
| cmp-mnv3s | dev_ext | 0/10 | 1/13 | 0/15 | 1/17 | 0/14 |

## 7. Kích thước và tốc độ suy luận CPU

`src/bench_cpu.py --run_dir ...` (best.pt của từng run), {"python": "3.12.10", "torch": "2.9.1+cpu", "platform": "Windows-10-10.0.19045-SP0", "processor": "Intel64 Family 6 Model 61 Stepping 4, GenuineIntel", "threads": 1, "thoi_gian": "2026-12-07 08:05:41", "timm": "1.0.30"}. PyTorch eager, 1 luồng, đầu vào 1×3×224×224 — chưa phải LiteRT trên điện thoại.

| Run | tham số (M) | FP32 (MB) | trễ TB ± lệch chuẩn (ms) | trung vị (ms) | p90 (ms) |
|---|---|---|---|---|---|
| baseline-mnv3 | 4.24 | 17.1 | 32.7 ± 3.4 | 32.2 | 33.5 |
| cmp-effl0 | 3.41 | 13.9 | 51.2 ± 11.2 | 48.2 | 53.7 |
| cmp-mnv3s | 1.55 | 6.3 | 15.9 ± 1.3 | 15.8 | 16.6 |

## 8. Đề xuất

**Đề xuất mô hình chốt: baseline-mnv3 (mobilenetv3_large_100.ra_in1k).** Chờ người dùng duyệt; chưa export, chưa ghi thresholds.json.

Lý do (chỉ dựa trên số đo ở trên):

1. **Độ chính xác dev_ext ngang cmp-effl0, hơn rõ cmp-mnv3s.** So sánh theo cặp trên cùng 182 ảnh (bootstrap 2000 lần, seed 42):
   - baseline − cmp-effl0 = +1,1 điểm %, CI 95% [−5,0; +6,6]. Không phân biệt được: 15 ảnh chỉ baseline đúng, 13 ảnh chỉ effl0 đúng.
   - baseline − cmp-mnv3s = +8,8 điểm %, CI 95% [+2,2; +15,4]. Có 29 ảnh chỉ baseline đúng và 13 ảnh chỉ mnv3s đúng.
   - top-3 trên dev_ext: baseline 0,901, effl0 0,868, mnv3s 0,846.
2. **Nhanh hơn cmp-effl0 trên CPU** (PyTorch, 1 luồng): trung vị 32,2 ms so với 48,2 ms. File FP32 của baseline lớn hơn (17,1 MB so với 13,9 MB), nhưng vẫn nhỏ so với dung lượng ứng dụng.
3. **Ưu thế từ chối của cmp-effl0 nhỏ và nằm trong sai số.** AUROC msp 0,689 so với 0,660, chênh khoảng 0,03. AUROC energy gần như bằng nhau: 0,679 so với 0,673. dev_ext chỉ có 51 ảnh ngoài phạm vi (19 nhóm). ECE sau hiệu chỉnh cũng gần nhau: 0,083 so với 0,090.
4. **cmp-mnv3s nhanh nhất** (15,8 ms; 6,3 MB) nhưng kém nhất ở mọi chỉ số dev_ext:
   - top-1 0,681;
   - AUROC msp 0,652;
   - ECE sau hiệu chỉnh 0,120;
   - FPR@TPR95 96%.

   Tốc độ của baseline (~32 ms trên CPU máy tính) chưa phải điểm nghẽn nên không cần đổi độ chính xác lấy tốc độ.

Nhận xét lớp tụt mạnh nhất so với val_sạch (mục 2a). Mỗi lớp chỉ 4–9 ảnh nên đây là dấu hiệu, chưa phải kết luận.

- **14 bầu** tụt nhiều nhất ở cả 3 mô hình: 0,12–0,25 trên dev_ext, so với ~1,0 trên val_sạch. Baseline nhầm sang dưa leo 2/8, mnv3s nhầm sang cà chua 2/8.
- **7 bí đỏ** tụt 60–80 điểm. Baseline nhầm sang cam 2/5.
- **15 củ cải trắng** tụt 50–75 điểm, nhưng chỉ có 4 ảnh.
- Tiếp theo là **8 bắp cải**, **28 sầu riêng**, **3 khoai tây**.
- Các lớp tụt mạnh đều ở mức ≥ 0,95 trên val_sạch. Điều này gợi ý ảnh train/val của các lớp này ít đa dạng (cùng nguồn, cùng kiểu chụp) hơn ảnh Wikimedia/iNaturalist. Chưa kiểm chứng giả thuyết này.
- Chuối, ổi, súp lơ trắng không tụt ở cả 3 mô hình.

Lưu ý:

- **Từ chối ảnh ngoài phạm vi trên ảnh khác nguồn yếu ở cả 3 mô hình.** AUROC dev_ext chỉ 0,65–0,69, so với 0,92–0,94 trên OOS_val cùng nguồn. Với baseline, ngưỡng msp can_bang vẫn chấp nhận khoảng 54% ảnh ngoài phạm vi (trọng số theo nhóm). Chọn mô hình nào cũng không giải quyết được việc này; cần xem lại cách từ chối trước khi chốt ngưỡng cho ứng dụng.
- **Ngưỡng ở mục 5 là lạc quan** vì được chọn và đo trên cùng dev_ext. Quy tắc uu_tien_khong_nhan_nham (FPR ≤ 1%) chỉ chấp nhận 0,5–15% ảnh trong phạm vi, nên không dùng được trong thực tế.
- **cmp-effl0 và cmp-mnv3s có epoch tốt nhất là epoch cuối (10/10)**, tức có thể chưa hội tụ hẳn. Baseline dừng ở epoch tốt nhất 8/10. Ba mô hình dùng cùng cấu hình, nên so sánh vẫn công bằng theo ngân sách huấn luyện.
- Ở epoch 1 của cmp-mnv3s, val_loss = nan (val_top1 vẫn 0,838). Từ epoch 2 trở đi bình thường. Nguyên nhân có thể là tràn số khi dùng AMP fp16; chưa kiểm tra thêm.
- Tốc độ đo bằng PyTorch trên CPU máy tính, chưa phải LiteRT trên điện thoại. Thứ tự tốc độ cần đo lại sau khi export.
- dev_ext có 5 ảnh iNaturalist, trong đó có ảnh CC BY-NC. Các ảnh này chỉ dùng để đánh giá trong đồ án.
- Thời gian GPU ở mục 1 là thời gian chạy cả kernel (cài đặt, tải trọng số, train, đánh giá val), đo bằng đồng hồ trong notebook. Chưa đối chiếu với số giờ quota hiển thị trên Kaggle. Mỗi kernel được cấp 2 × T4 nhưng train.py chỉ dùng 1.
