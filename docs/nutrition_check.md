# Kiểm tra số liệu dinh dưỡng (30 tệp nutrition_raw)

Sinh bởi `src/check_nutrition.py` từ `data_meta/nutrition_raw/*.txt` (đọc bằng `parse_nutrition_txt.py`). **Chỉ kiểm tra, không sửa số.** Quy tắc đọc: dấu chấm = hàng nghìn ("6.597" → 6597), dấu phẩy = thập phân; trang ghi 0 / 0,0 → lưu 0; trang không có dòng → NULL (app hiện "–"). Mục đánh dấu ⚠ là để soát lại với trang gốc, không có nghĩa là số sai.

Tóm tắt: 30 tệp; đầu tệp cảnh báo 4; mã số trùng 0; năng lượng lệch > 20%: 0; tổng khối lượng (không xơ) > 100,5 g: 0; giá trị > 10× trung vị: 12; lệch so với đợt 1: 0 ô, 1 lớp lệch mã/tên.

## 1. Đầu tệp, tên, mã số

Tệp: 30; class_id thiếu tệp: không có.

| class_id | tệp | ten_viet (classes_v3) | Tên trên trang | Mã số | Năng lượng | Ngày truy cập | Kiểm |
|---|---|---|---|---|---|---|---|
| 1 | 01_ca_chua.txt | cà chua | Quả cà chua, tươi | 4005 | 24 Kcal | 2026-11-12 | ok |
| 2 | 02_ca_rot.txt | cà rốt | Củ cà rốt, tươi | 4007 | 44 Kcal | 2026-11-12 | ok |
| 3 | 03_khoai_tay.txt | khoai tây | Khoai tây, tươi | 2014 | 96 Kcal | 2026-11-12 | ok |
| 4 | 04_hanh_tay.txt | hành tây | Hành tây, tươi | 4039 | 45 Kcal | 2026-11-12 | ok |
| 5 | 05_toi.txt | tỏi | Tỏi ta, tươi | 4103 | 126 Kcal | 2026-11-12 | ok |
| 6 | 06_dua_leo.txt | dưa leo | Dưa chuột, tươi | 4027 | 18 Kcal | 2026-11-12 | ⚠ tên không chứa đủ từ của ten_viet, soát lại |
| 7 | 07_bi_do.txt | bí đỏ | Quả bí ngô, tươi | 4003 | 29 Kcal | 2026-11-12 | ⚠ tên không chứa đủ từ của ten_viet, soát lại |
| 8 | 08_bap_cai.txt | bắp cải | Cải bắp trắng, tươi | 4010 | 36 Kcal | 2026-11-12 | ok |
| 9 | 09_sup_lo_xanh.txt | bông cải xanh | Súp lơ xanh, tươi | 4100 | 39 Kcal | 2026-11-12 | ⚠ tên không chứa đủ từ của ten_viet, soát lại |
| 10 | 10_sup_lo_trang.txt | súp lơ | Súp lơ trắng, tươi | 4099 | 34 Kcal | 2026-11-13 | ok |
| 11 | 11_ca_tim.txt | cà tím | Quả cà tím, tươi | 4009 | 28 Kcal | 2026-11-13 | ok |
| 12 | 12_ot.txt | ớt | Ớt tươi | 13039 | 18 Kcal | 2026-11-14 | ok |
| 13 | 13_kho_qua.txt | khổ qua | Mướp đắng, tươi | 4055 | 20 Kcal | 2026-11-14 | ⚠ tên không chứa đủ từ của ten_viet, soát lại |
| 14 | 14_bau.txt | bầu | Quả bầu, tươi | 4001 | 18 Kcal | 2026-11-14 | ok |
| 15 | 15_cu_cai_trang.txt | củ cải trắng | Củ cải trắng, tươi | 4021 | 27 Kcal | 2026-11-14 | ok |
| 16 | 16_khoai_lang.txt | khoai lang | Khoai lang, tươi | 2008 | 124 Kcal | 2026-11-14 | ok |
| 17 | 17_rau_muong.txt | rau muống | Rau muống, tươi | 4083 | 28 Kcal | 2026-11-14 | ok |
| 18 | 18_chuoi.txt | chuối | Chuối tiêu, tươi | 5007 | 100 Kcal | 2026-11-14 | ok |
| 19 | 19_cam.txt | cam | Cam, tươi | 5002 | 43 Kcal | 2026-11-14 | ok |
| 20 | 20_xoai.txt | xoài | Xoài chín, tươi | 5055 | 69 Kcal | 2026-11-14 | ok |
| 21 | 21_dua_hau.txt | dưa hấu | Dưa hấu, tươi | 5011 | 18 Kcal | 2026-11-14 | ok |
| 22 | 22_thanh_long.txt | thanh long | Quả thanh long, tươi | 5044 | 47 Kcal | 2026-11-14 | ok |
| 23 | 23_dua.txt | dứa | Dứa ta, tươi | 5014 | 32 Kcal | 2026-11-14 | ok |
| 24 | 24_du_du.txt | đu đủ | Đu đủ chín, tươi | 5017 | 38 Kcal | 2026-11-14 | ok |
| 25 | 25_oi.txt | ổi | Ổi, quả chín, tươi | 5040 | 61 Kcal | 2026-11-14 | ok |
| 26 | 26_chom_chom.txt | chôm chôm | Chôm chôm, tươi | 5004 | 77 Kcal | 2026-11-14 | ok |
| 27 | 27_mit.txt | mít | Mít dai, tươi | 5028 | 54 Kcal | 2026-11-14 | ok |
| 28 | 28_sau_rieng.txt | sầu riêng | Sầu riêng, tươi | 5048 | 138 Kcal | 2026-11-14 | ok |
| 29 | 29_nhan.txt | nhãn | Nhãn, tươi | 5035 | 52 Kcal | 2026-11-14 | ok |
| 30 | 30_vai.txt | vải | Vải, tươi | 5052 | 49 Kcal | 2026-11-14 | ok |

Mã số trùng giữa hai lớp: không có.

## 2. Đủ 21 chất / chất trống (NULL)

Đã kiểm: không có tên chất nào trong tệp bị bỏ sót do viết khác (các dòng không thuộc 21 chất là axit amin, axit béo, B1/B2/B3/B5, Folate food, Ash, ...), và mọi tệp được đọc đến khối cuối. Vậy NULL = trang không có dòng đó.

| class_id | ten_viet | số chất có | chất NULL |
|---|---|---|---|
| 1 | cà chua | 21/21 | — |
| 2 | cà rốt | 19/21 | Vitamin E, Vitamin K |
| 3 | khoai tây | 21/21 | — |
| 4 | hành tây | 21/21 | — |
| 5 | tỏi | 19/21 | Vitamin A (RAE), Beta-caroten |
| 6 | dưa leo | 21/21 | — |
| 7 | bí đỏ | 21/21 | — |
| 8 | bắp cải | 21/21 | — |
| 9 | bông cải xanh | 21/21 | — |
| 10 | súp lơ | 21/21 | — |
| 11 | cà tím | 10/21 | Chất béo, Vitamin B6, Folat, Vitamin E, Vitamin K, Kali, Magie, Kẽm, Mangan, Đồng, Natri |
| 12 | ớt | 13/21 | Chất xơ, Vitamin A (RAE), Vitamin B6, Folat, Vitamin E, Vitamin K, Magie, Mangan |
| 13 | khổ qua | 18/21 | Chất béo, Vitamin E, Vitamin K |
| 14 | bầu | 19/21 | Vitamin E, Vitamin K |
| 15 | củ cải trắng | 18/21 | Vitamin A (RAE), Beta-caroten, Vitamin E |
| 16 | khoai lang | 21/21 | — |
| 17 | rau muống | 21/21 | — |
| 18 | chuối | 17/21 | Vitamin B6, Folat, Vitamin E, Vitamin K |
| 19 | cam | 20/21 | Vitamin K |
| 20 | xoài | 20/21 | Chất xơ |
| 21 | dưa hấu | 21/21 | — |
| 22 | thanh long | 8/21 | Chất béo, Vitamin A (RAE), Beta-caroten, Vitamin B6, Folat, Vitamin E, Vitamin K, Kali, Magie, Kẽm, Mangan, Đồng, Natri |
| 23 | dứa | 16/21 | Chất béo, Vitamin B6, Folat, Vitamin E, Vitamin K |
| 24 | đu đủ | 21/21 | — |
| 25 | ổi | 21/21 | — |
| 26 | chôm chôm | 10/21 | Chất béo, Vitamin A (RAE), Beta-caroten, Vitamin B6, Folat, Vitamin C, Vitamin E, Vitamin K, Kẽm, Mangan, Đồng |
| 27 | mít | 19/21 | Vitamin E, Vitamin K |
| 28 | sầu riêng | 19/21 | Vitamin E, Vitamin K |
| 29 | nhãn | 14/21 | Chất béo, Vitamin A (RAE), Beta-caroten, Vitamin B6, Folat, Vitamin E, Vitamin K |
| 30 | vải | 19/21 | Vitamin A (RAE), Beta-caroten |

Theo chất (số lớp NULL / 30: các class_id):

- Năng lượng: 0/30
- Chất đạm: 0/30
- Chất béo: 6/30: 11, 13, 22, 23, 26, 29
- Chất bột đường: 0/30
- Chất xơ: 2/30: 12, 20
- Vitamin A (RAE): 7/30: 5, 12, 15, 22, 26, 29, 30
- Beta-caroten: 6/30: 5, 15, 22, 26, 29, 30
- Vitamin B6: 7/30: 11, 12, 18, 22, 23, 26, 29
- Folat: 7/30: 11, 12, 18, 22, 23, 26, 29
- Vitamin C: 1/30: 26
- Vitamin E: 13/30: 2, 11, 12, 13, 14, 15, 18, 22, 23, 26, 27, 28, 29
- Vitamin K: 13/30: 2, 11, 12, 13, 14, 18, 19, 22, 23, 26, 27, 28, 29
- Kali: 2/30: 11, 22
- Magie: 3/30: 11, 12, 22
- Sắt: 0/30
- Canxi: 0/30
- Kẽm: 3/30: 11, 22, 26
- Mangan: 4/30: 11, 12, 22, 26
- Đồng: 3/30: 11, 22, 26
- Natri: 2/30: 11, 22
- Nước: 0/30

## 3. Kiểm tra hợp lý

### 3a. Năng lượng so với 4×đạm + 4×bột đường + 9×béo

Lệch = (tính − trang) / trang; |lệch| > 20% → ⚠. Chưa rõ "Chất bột đường" trên trang có gồm xơ hay không, và trang có thể dùng hệ số Atwater riêng cho từng thực phẩm, nên lệch vừa phải là bình thường. Lớp thiếu chất béo: tính với béo = 0 (ghi chú).

| class_id | ten_viet | kcal trang | đạm | béo | bột đường | kcal tính | lệch | |
|---|---|---|---|---|---|---|---|---|
| 1 | cà chua | 24 | 0,6 | 0,2 | 4,7 | 23 | -4% |  |
| 2 | cà rốt | 44 | 1,5 | 0,1 | 9 | 42,9 | -3% |  |
| 3 | khoai tây | 96 | 2 | 0 | 21,9 | 95,6 | -0% |  |
| 4 | hành tây | 45 | 1,8 | 0,1 | 9,2 | 44,9 | -0% |  |
| 5 | tỏi | 126 | 6 | 0,3 | 24,6 | 125,1 | -1% |  |
| 6 | dưa leo | 18 | 0,8 | 0 | 3,6 | 17,6 | -2% |  |
| 7 | bí đỏ | 29 | 0,3 | 0 | 6,8 | 28,4 | -2% |  |
| 8 | bắp cải | 36 | 1,8 | 0 | 6,9 | 34,8 | -3% |  |
| 9 | bông cải xanh | 39 | 2,9 | 0,3 | 6 | 38,3 | -2% |  |
| 10 | súp lơ | 34 | 2,5 | 0,1 | 5,6 | 33,3 | -2% |  |
| 11 | cà tím | 28 | 1 | – | 6 | 28 | +0% | béo NULL → 0 |
| 12 | ớt | 18 | 1,4 | 0,2 | 2,6 | 17,8 | -1% |  |
| 13 | khổ qua | 20 | 0,9 | – | 4,1 | 20 | +0% | béo NULL → 0 |
| 14 | bầu | 18 | 0,6 | 0 | 3,8 | 17,6 | -2% |  |
| 15 | củ cải trắng | 27 | 1,5 | 0 | 5,1 | 26,4 | -2% |  |
| 16 | khoai lang | 124 | 0,8 | 0,2 | 29,8 | 124,2 | +0% |  |
| 17 | rau muống | 28 | 3,2 | 0,2 | 3,2 | 27,4 | -2% |  |
| 18 | chuối | 100 | 1,5 | 0,2 | 23 | 99,8 | -0% |  |
| 19 | cam | 43 | 0,9 | 0 | 9,7 | 42,4 | -1% |  |
| 20 | xoài | 69 | 0,6 | 0,3 | 15,9 | 68,7 | -0% |  |
| 21 | dưa hấu | 18 | 1,2 | 0,2 | 2,8 | 17,8 | -1% |  |
| 22 | thanh long | 47 | 1,3 | – | 10,5 | 47,2 | +0% | béo NULL → 0 |
| 23 | dứa | 32 | 0,8 | – | 7,3 | 32,4 | +1% | béo NULL → 0 |
| 24 | đu đủ | 38 | 1 | 0,1 | 8,1 | 37,3 | -2% |  |
| 25 | ổi | 61 | 0,6 | 0,7 | 12,9 | 60,3 | -1% |  |
| 26 | chôm chôm | 77 | 1,5 | – | 17,7 | 76,8 | -0% | béo NULL → 0 |
| 27 | mít | 54 | 0,6 | 0,1 | 12,4 | 52,9 | -2% |  |
| 28 | sầu riêng | 138 | 2,5 | 1,6 | 28,3 | 137,6 | -0% |  |
| 29 | nhãn | 52 | 0,9 | – | 12 | 51,6 | -1% | béo NULL → 0 |
| 30 | vải | 49 | 0,7 | 0,3 | 10,7 | 48,3 | -1% |  |

### 3b. Nước + đạm + béo + bột đường + xơ + tro (g / 100 g)

Thành phần NULL không cộng (ghi ra). **Nhận xét từ số đo:** tổng KHÔNG gồm xơ nằm trong 99,7–100 g ở mọi lớp, còn tổng có xơ luôn vượt 100 g → "Chất bột đường" trên trang nhiều khả năng là glucid tổng tính theo hiệu (đã gồm xơ); cộng thêm xơ là đếm hai lần. Đây là suy luận từ số, trang không ghi rõ. Vì vậy ⚠ đặt theo **tổng không xơ > 100.5 g** (0,5 g cho làm tròn).

| class_id | ten_viet | nước | đạm | béo | bột đường | xơ | tro | tổng | tổng không xơ | thành phần NULL | |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | cà chua | 94 | 0,6 | 0,2 | 4,7 | 0,8 | 0,4 | 100,7 | 99,9 | — |  |
| 2 | cà rốt | 88,5 | 1,5 | 0,1 | 9 | 1,2 | 0,8 | 101,1 | 99,9 | — |  |
| 3 | khoai tây | 75 | 2 | 0 | 21,9 | 1 | 1 | 100,9 | 99,9 | — |  |
| 4 | hành tây | 88 | 1,8 | 0,1 | 9,2 | 1,1 | 0,8 | 101 | 99,9 | — |  |
| 5 | tỏi | 67,7 | 6 | 0,3 | 24,6 | 1,5 | 1,3 | 101,4 | 99,9 | — |  |
| 6 | dưa leo | 95 | 0,8 | 0 | 3,6 | 0,7 | 0,5 | 100,6 | 99,9 | — |  |
| 7 | bí đỏ | 92 | 0,3 | 0 | 6,8 | 0,7 | 0,8 | 100,6 | 99,9 | — |  |
| 8 | bắp cải | 90 | 1,8 | 0 | 6,9 | 1,6 | 1,2 | 101,5 | 99,9 | — |  |
| 9 | bông cải xanh | 89,7 | 2,9 | 0,3 | 6 | 3,2 | 0,8 | 102,9 | 99,7 | — |  |
| 10 | súp lơ | 90,9 | 2,5 | 0,1 | 5,6 | 0,9 | 0,8 | 100,8 | 99,9 | — |  |
| 11 | cà tím | 92,5 | 1 | – | 6 | 1,5 | 0,5 | 101,5 | 100 | béo |  |
| 12 | ớt | 92 | 1,4 | 0,2 | 2,6 | – | 0,6 | 96,8 | 96,8 | xơ |  |
| 13 | khổ qua | 94,4 | 0,9 | – | 4,1 | 1,1 | 0,6 | 101,1 | 100 | béo |  |
| 14 | bầu | 95,1 | 0,6 | 0 | 3,8 | 1 | 0,4 | 100,9 | 99,9 | — |  |
| 15 | củ cải trắng | 92,1 | 1,5 | 0 | 5,1 | 1,5 | 1,2 | 101,4 | 99,9 | — |  |
| 16 | khoai lang | 68 | 0,8 | 0,2 | 29,8 | 1,3 | 1,2 | 101,3 | 100 | — |  |
| 17 | rau muống | 92 | 3,2 | 0,2 | 3,2 | 1 | 1,3 | 100,9 | 99,9 | — |  |
| 18 | chuối | 74,4 | 1,5 | 0,2 | 23 | 0,8 | 0,9 | 100,8 | 100 | — |  |
| 19 | cam | 88,8 | 0,9 | 0 | 9,7 | 1,4 | 0,5 | 101,3 | 99,9 | — |  |
| 20 | xoài | 82,6 | 0,6 | 0,3 | 15,9 | – | 0,6 | 100 | 100 | xơ |  |
| 21 | dưa hấu | 95,5 | 1,2 | 0,2 | 2,8 | 0,5 | 0,3 | 100,5 | 100 | — |  |
| 22 | thanh long | 87,6 | 1,3 | – | 10,5 | 1,8 | 0,6 | 101,8 | 100 | béo |  |
| 23 | dứa | 91,5 | 0,8 | – | 7,3 | 0,8 | 0,4 | 100,8 | 100 | béo |  |
| 24 | đu đủ | 90,1 | 1 | 0,1 | 8,1 | 0,6 | 0,6 | 100,5 | 99,9 | — |  |
| 25 | ổi | 85 | 0,6 | 0,7 | 12,9 | 6 | 0,7 | 105,9 | 99,9 | — |  |
| 26 | chôm chôm | 80,3 | 1,5 | – | 17,7 | 1,3 | 0,5 | 101,3 | 100 | béo |  |
| 27 | mít | 85,4 | 0,6 | 0,1 | 12,4 | 1,2 | 1,4 | 101,1 | 99,9 | — |  |
| 28 | sầu riêng | 66,8 | 2,5 | 1,6 | 28,3 | 1,4 | 0,8 | 101,4 | 100 | — |  |
| 29 | nhãn | 86,3 | 0,9 | – | 12 | 1 | 0,8 | 101 | 100 | béo |  |
| 30 | vải | 87,8 | 0,7 | 0,3 | 10,7 | 1,1 | 0,4 | 101 | 99,9 | — |  |

### 3c. Giá trị > 10 × trung vị của chất đó (các lớp có số > 0)

| chất | trung vị (n lớp) | class_id | ten_viet | giá trị | bội số | |
|---|---|---|---|---|---|---|
| Vitamin A (RAE) (mcg) | 12 (22) | 2 | cà rốt | 681,4 | 56.8× |  |
| Vitamin A (RAE) (mcg) | 12 (22) | 7 | bí đỏ | 236,8 | 19.7× |  |
| Vitamin A (RAE) (mcg) | 12 (22) | 17 | rau muống | 141,7 | 11.8× |  |
| Beta-caroten (mcg) | 115,5 (24) | 2 | cà rốt | 6 597,0 | 57.1× |  |
| Beta-caroten (mcg) | 115,5 (24) | 7 | bí đỏ | 1 512,0 | 13.1× |  |
| Beta-caroten (mcg) | 115,5 (24) | 17 | rau muống | 1 701,0 | 14.7× |  |
| Folat (mcg) | 19 (23) | 17 | rau muống | 194 | 10.2× |  |
| Vitamin C (mg) | 23 (29) | 12 | ớt | 250 | 10.9× |  |
| Vitamin K (mcg) | 2,6 (17) | 8 | bắp cải | 60 | 23.1× |  |
| Vitamin K (mcg) | 2,6 (17) | 17 | rau muống | 482,9 | 185.7× |  |
| Magie (mg) | 15 (27) | 16 | khoai lang | 201 | 13.4× | đã thay (mục 5) |
| Mangan (mg) | 0,2 (21) | 7 | bí đỏ | 16 | 80.0× | đã thay (mục 5) |

Người dùng soát (2026-12-08): 2 giá trị đánh dấu "đã thay" xem mục 5; các giá trị còn lại giữ nguyên, hợp lý.

- Rau muống (17): folat 194 mcg và vitamin K 482,9 mcg trùng khớp số liệu cải bó xôi (spinach) của USDA, nhiều khả năng nguồn mượn số liệu; độ lớn hợp lý với rau lá nên giữ nguyên.

## 4. Đối chiếu 10 lớp đợt 1 (data_meta/nutrition_source.csv, chép tay 2026-10-26) với tệp txt mới

So số (bản cũ viết dấu chấm thập phân), mã số, tên trên trang. Ô trống bản cũ = "không có dòng này trên trang".

| class_id | chất | bản cũ | txt mới | |
|---|---|---|---|---|
| — | | | | không lệch (90 ô so) |

Mã số / tên trên trang: lệch:
- ⚠ lớp 28: bản cũ 5048 "Sầu riêng (giá trị bạn dán ở đầu cuộc trò chuyện)" / txt 5048 "Sầu riêng, tươi"

## 5. Giá trị đã thay thế

Ô nghi lỗi trong nguồn gốc, người dùng quyết định thay (data_meta/nutrition_thay_the.csv). Tệp txt và nutrition_raw.csv giữ nguyên số của Viện; chỉ CSDL app (nutrition.sqlite) dùng số mới, cột `nguon` ghi nguồn thay, cột `gia_tri_goc_vdd` giữ số Viện, cột `ghi_chu` ghi lý do; log: data_meta/nutrition_thay_the_log.csv. Số USDA và AFCD do người dùng cung cấp. App hiện dấu * ở các ô này.

| class_id | loại | chất | VN 2007 (mã số) | USDA | AFCD | app dùng | nguồn thay | ghi chú |
|---|---|---|---|---|---|---|---|---|
| 7 | bí đỏ | Mangan | 16 mg (4003) | 0,125 mg | 0,06 mg | USDA | USDA FoodData Central, FDC 168448 (Pumpkin, raw) | Bảng TPTP VN 2007 (mã 4003) ghi 16 mg, cao ~100 lần các bảng quốc tế, nghi lỗi nhập liệu |
| 16 | khoai lang | Magie | 201 mg (2008) | 25 mg | chưa có | USDA | USDA FoodData Central, SR Legacy (Sweet potato, raw, unprepared) | Bảng TPTP VN 2007 (mã 2008) ghi 201 mg, ≈ 559 × 32/89 quy từ khoai lang khô (mã 2022), cao ~8 lần các bảng quốc tế |

Ghi chú nguồn: mã FDC 168448 (bí đỏ) do người dùng cung cấp. Mã FDC của mục "Sweet potato, raw, unprepared" (SR Legacy) chưa tra được: ngày 2026-12-08 máy không truy cập được fdc.nal.usda.gov / api.nal.usda.gov (lỗi DNS), nên ghi tên mục thay cho mã.
