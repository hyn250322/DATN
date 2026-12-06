# Kiểm tra rò rỉ val bằng đặc trưng

Run `baseline-mnv3`, checkpoint epoch 8. Train 24856 ảnh, val 6210 ảnh.
Đặc trưng = lớp trước phân loại (1280 chiều), chuẩn hóa L2; cosine tới ảnh train (cùng lớp / khác lớp).
Lưu ý: mô hình đã được huấn luyện trên chính ảnh train, nên ảnh train nằm sát nhau trong không gian đặc trưng hơn bình thường; cos cao nghĩa là 'giống ảnh đã thấy khi train', không nhất thiết là ảnh trùng.
Lưu ý 2: cách chia theo cos cùng lớp **tương quan với đúng/sai theo cách xây dựng** (ảnh có hàng xóm train cùng lớp rất gần thì mô hình thường đoán đúng), nên top-1 cao ở val_de không tự nó chứng minh rò rỉ. Ngưỡng cố định cao (vd. 0.95) gần nghĩa 'gần trùng' hơn; nên xem cả ảnh ghép cặp ở mục 6.

## 1. Chọn ngưỡng tau

- Cách mặc định (`p90_khac_lop`): tau = bách phân vị 90 của cos_max_khac_lop (cosine lớn nhất của mỗi ảnh val tới ảnh train **khác lớp**) = **0.6275**.
- Cách thay thế: tau cố định = 0.95.
- Đang dùng: **p90_khac_lop → tau = 0.6275**. val_de = cos_max ≥ tau: 6011 ảnh (96.8%); val_kho: 199 ảnh.

## 2. Phân bố cos_max theo bộ nguồn

| Bộ | n | cos cùng lớp p10 / p25 / p50 / p75 / p90 | cos khác lớp p10 / p25 / p50 / p75 / p90 | ≥ tau p90 (0.628) | ≥ 0.95 | cùng lớp > khác lớp |
|---|---|---|---|---|---|---|
| S4 | 1749 | 0.858 / 0.897 / 0.933 / 0.960 / 0.972 | 0.403 / 0.456 / 0.507 / 0.558 / 0.602 | 99.9% | 37.0% | 99.8% |
| S6 | 2210 | 0.676 / 0.760 / 0.841 / 0.911 / 0.955 | 0.448 / 0.481 / 0.528 / 0.586 / 0.642 | 94.5% | 12.4% | 96.2% |
| S7 | 652 | 0.727 / 0.793 / 0.849 / 0.896 / 0.950 | 0.443 / 0.479 / 0.519 / 0.571 / 0.619 | 97.9% | 10.1% | 99.7% |
| S9 | 873 | 0.662 / 0.750 / 0.816 / 0.866 / 0.912 | 0.451 / 0.484 / 0.525 / 0.570 / 0.625 | 93.5% | 3.1% | 96.1% |
| S12 | 726 | 0.830 / 0.883 / 0.924 / 0.951 / 0.967 | 0.467 / 0.508 / 0.550 / 0.595 / 0.637 | 99.3% | 25.8% | 99.6% |
| Tất cả | 6210 | 0.721 / 0.806 / 0.883 / 0.938 / 0.965 | 0.438 / 0.477 / 0.524 / 0.576 / 0.628 | 96.8% | 19.4% | 98.0% |

Hình: `audit/cos_hist.png`.

## 3. Chỉ số trên val_kho / val_de (tau đang dùng)

| Phần | n | top-1 | top-3 | macro-F1 |
|---|---|---|---|---|
| val_kho | 199 | 0.6533 | 0.8492 | 0.5748 |
| val_de | 6011 | 0.9913 | 0.9995 | 0.9896 |
| toàn bộ val | 6210 | 0.9805 | 0.9947 | 0.9760 |

macro-F1 tính trên các lớp có mặt trong từng phần.

### Theo bộ nguồn

| Bộ | val_kho n | val_kho top-1 | val_de n | val_de top-1 | toàn bộ top-1 |
|---|---|---|---|---|---|
| S4 | 1 | 1.0000 | 1748 | 0.9983 | 0.9983 |
| S6 | 122 | 0.6148 | 2088 | 0.9842 | 0.9638 |
| S7 | 14 | 0.9286 | 638 | 0.9953 | 0.9939 |
| S9 | 57 | 0.6316 | 816 | 0.9853 | 0.9622 |
| S12 | 5 | 1.0000 | 721 | 0.9986 | 0.9986 |

## 4. So sánh hai cách chọn tau

| Cách | tau | val_kho n | val_kho top-1 | val_kho macro-F1 | val_de n | val_de top-1 |
|---|---|---|---|---|---|---|
| p90_khac_lop | 0.6275 | 199 | 0.6533 | 0.5748 | 6011 | 0.9913 |
| fixed 0.95 | 0.9500 | 5008 | 0.9758 | 0.9730 | 1202 | 1.0000 |

## 5. Theo lớp: tỉ lệ val_de

| lớp | n val | val_de | % |
|---|---|---|---|
| cà chua | 436 | 435 | 99.8% |
| cà rốt | 240 | 236 | 98.3% |
| khoai tây | 256 | 251 | 98.0% |
| hành tây | 71 | 60 | 84.5% |
| tỏi | 74 | 68 | 91.9% |
| dưa leo | 334 | 313 | 93.7% |
| bí đỏ | 199 | 199 | 100.0% |
| bắp cải | 226 | 225 | 99.6% |
| bông cải xanh | 259 | 253 | 97.7% |
| súp lơ | 294 | 290 | 98.6% |
| cà tím | 303 | 294 | 97.0% |
| ớt | 163 | 152 | 93.3% |
| khổ qua | 209 | 205 | 98.1% |
| bầu | 125 | 125 | 100.0% |
| củ cải trắng | 182 | 182 | 100.0% |
| khoai lang | 80 | 68 | 85.0% |
| rau muống | 50 | 49 | 98.0% |
| chuối | 446 | 423 | 94.8% |
| cam | 178 | 174 | 97.8% |
| xoài | 344 | 320 | 93.0% |
| dưa hấu | 76 | 74 | 97.4% |
| thanh long | 120 | 115 | 95.8% |
| dứa | 128 | 120 | 93.8% |
| đu đủ | 280 | 265 | 94.6% |
| ổi | 206 | 202 | 98.1% |
| chôm chôm | 250 | 250 | 100.0% |
| mít | 152 | 146 | 96.1% |
| sầu riêng | 82 | 79 | 96.3% |
| nhãn | 215 | 213 | 99.1% |
| vải | 232 | 225 | 97.0% |

## 6. Ảnh ghép để xem bằng mắt

`audit/pairs_de.jpg`, `audit/pairs_kho.jpg`: 10 cặp ngẫu nhiên (seed 42) mỗi phần; ô lẻ = ảnh val, ô chẵn kế tiếp = ảnh train cùng lớp gần nhất. Danh sách + cosine ở file .txt cùng tên.

Danh sách đầy đủ: `data_meta/val_audit.csv` (image_id, cos_max, anh_train_gan_nhat, phan, ...).
