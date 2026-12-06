# Báo cáo CSDL dinh dưỡng (21 chất)

Sinh bởi `src/build_nutrition_db.py`. Nguồn: `data_meta/nutrition_raw.csv` (dán từ trang Viện Dinh dưỡng, đọc bằng `src/parse_nutrition_txt.py`) cho lớp có tệp; `data_meta/nutrition_source.csv` (bản cũ, 9 chất) cho lớp chưa có tệp. Không có số nào ngoài hai tệp này.

- Lớp có số liệu: **25/30** (20 từ tệp dán, 5 từ bản cũ). Chưa có (5): app hiện "chưa có dữ liệu".
- Dòng sai (không vào CSDL): 0.

## Theo lớp

| class_id | loại | nguồn | mã số | số chất | thiếu (app hiện "–") |
|---|---|---|---|---|---|
| 1 | cà chua | tệp dán | 4005 | 21/21 | — |
| 2 | cà rốt | tệp dán | 4007 | 19/21 | vit_e, vit_k |
| 3 | khoai tây | tệp dán | 2014 | 21/21 | — |
| 4 | hành tây | tệp dán | 4039 | 21/21 | — |
| 5 | tỏi | tệp dán | 4103 | 19/21 | vit_a_rae, beta_caroten |
| 6 | dưa leo | tệp dán | 4027 | 21/21 | — |
| 7 | bí đỏ | tệp dán | 4003 | 21/21 | — |
| 8 | bắp cải | tệp dán | 4010 | 21/21 | — |
| 9 | súp lơ xanh | tệp dán | 4100 | 21/21 | — |
| 10 | súp lơ trắng | tệp dán | 4099 | 21/21 | — |
| 11 | cà tím | tệp dán | 4009 | 10/21 | chat_beo, vit_b6, folat, vit_e, vit_k, kali, magie, kem, mangan, dong, natri |
| 12 | ớt | tệp dán | 13039 | 13/21 | chat_xo, vit_a_rae, vit_b6, folat, vit_e, vit_k, magie, mangan |
| 13 | khổ qua | tệp dán | 4055 | 18/21 | chat_beo, vit_e, vit_k |
| 14 | bầu | tệp dán | 4001 | 19/21 | vit_e, vit_k |
| 15 | củ cải trắng | tệp dán | 4021 | 18/21 | vit_a_rae, beta_caroten, vit_e |
| 16 | khoai lang | tệp dán | 2008 | 21/21 | — |
| 17 | rau muống | tệp dán | 4083 | 21/21 | — |
| 18 | chuối | tệp dán | 5007 | 17/21 | vit_b6, folat, vit_e, vit_k |
| 19 | cam | tệp dán | 5002 | 20/21 | vit_k |
| 20 | xoài | tệp dán | 5055 | 1/21 | chat_dam, chat_beo, chat_bot_duong, chat_xo, vit_a_rae, beta_caroten, vit_b6, folat, vit_c, vit_e, vit_k, kali, magie, sat, canxi, kem, mangan, dong, natri, nuoc |
| 22 | thanh long | bản cũ (9 chất) | 5044 | 7/21 | chat_beo, vit_a_rae, beta_caroten, vit_b6, folat, vit_e, vit_k, kali, magie, kem, mangan, dong, natri, nuoc |
| 26 | chôm chôm | bản cũ (9 chất) | 5004 | 7/21 | chat_beo, vit_a_rae, beta_caroten, vit_b6, folat, vit_c, vit_e, vit_k, magie, kem, mangan, dong, natri, nuoc |
| 28 | sầu riêng | bản cũ (9 chất) | 5048 | 9/21 | vit_a_rae, beta_caroten, vit_b6, folat, vit_e, vit_k, magie, kem, mangan, dong, natri, nuoc |
| 29 | nhãn | bản cũ (9 chất) | 5035 | 8/21 | chat_beo, vit_a_rae, beta_caroten, vit_b6, folat, vit_e, vit_k, magie, kem, mangan, dong, natri, nuoc |
| 30 | vải | bản cũ (9 chất) | 5052 | 9/21 | vit_a_rae, beta_caroten, vit_b6, folat, vit_e, vit_k, magie, kem, mangan, dong, natri, nuoc |

## Lớp chưa có số liệu

21 dưa hấu, 23 dứa, 24 đu đủ, 25 ổi, 27 mít

## Đối chiếu bản cũ với tệp dán (lớp có cả hai)

(không lệch)

## Dòng sai

(không)

## Cần người dùng xem

- 28 sầu riêng: `ten_tren_trang` = "Sầu riêng (giá trị bạn dán ở đầu cuộc trò chuyện)" không phải tên thực phẩm trên trang (chờ PDF gốc); app không hiển thị.
- 2 cà rốt: beta_caroten = "6.597" được hiểu là 6597 (dấu chấm = hàng nghìn); kiểm lại trên trang.
- 7 bí đỏ: beta_caroten = "1.512" được hiểu là 1512 (dấu chấm = hàng nghìn); kiểm lại trên trang.
- 17 rau muống: beta_caroten = "1.701" được hiểu là 1701 (dấu chấm = hàng nghìn); kiểm lại trên trang.
- Khuyến nghị WHO ≥ 400 g: nguồn https://www.who.int/publications/i/item/9789240073593 (WHO guideline 2023); nguồn phụ https://www.who.int/news-room/fact-sheets/detail/healthy-diet.
- Không cộng vào mốc 400 g: 3 khoai tây, 16 khoai lang (củ giàu tinh bột, theo quyết định người dùng).
