# Khảo sát dữ liệu Kaggle (Việc 1)

Sinh tự động bởi `python src/survey_kaggle.py report`. Số ảnh = số file ảnh trong danh sách file của Kaggle (`kaggle datasets files`), gộp train/val/test, CHƯA lọc trùng và CHƯA xem nội dung ảnh.

## Nguồn

| Mã | ref | Giấy phép | Số ảnh | Số lớp | Đếm đủ |
|---|---|---|---|---|---|
| S1 | moltean/fruits | CC-BY-SA-4.0 | 11998 | 70 | khong (gioi han trang) |
| S2 | kritikseth/fruit-and-vegetable-image-recognition | CC0-1.0 | 3825 | 36 | co |
| S3 | aelchimminut/fruits262 | CC0-1.0 | 12000 | 11 | khong (gioi han trang) |
| S4 | misrakahmed/vegetable-image-dataset | CC-BY-SA-4.0 | 12000 | 15 | khong (gioi han trang) |
| S5 | chrisfilo/fruit-recognition | Attribution 4.0 International (CC BY 4.0) | 12000 | 8 | khong (gioi han trang) |
| S6 | abhisheksubhashswami/fruits-and-vegetables | CC0-1.0 | 11999 | 77 | khong (gioi han trang) |
| S7 | jingyazhang97/native-southeast-asian-produce-22-classes-v2 | CC0-1.0 | 5763 | 22 | co |
| S8 | youssefsalahzakria/fruit-and-vegetables-classification | CC0-1.0 | 12000 | 45 | khong (gioi han trang) |
| S9 | marquis03/fruits-100 | apache-2.0 | 11997 | 118 | khong (gioi han trang) |
| S10 | henningheyen/lvis-fruits-and-vegetables-dataset | MIT | 8401 | 3 | khong (gioi han trang) |
| S11 | shashwatwork/fruitnet-indian-fruits-dataset-with-quality | CC-BY-SA-4.0 | 12000 | 11 | khong (gioi han trang) |
| S12 | muhriddinmuxiddinov/fruits-and-vegetables-dataset | CC0-1.0 | 12000 | 20 | co |
| S13 | moohsassin/fruits-vegetables-wo-360 | unknown | 12000 | 3 | khong (gioi han trang) |
| S14 | traneblow/food-items-fruits-berries-vegetables | other | 12000 | 21 | khong (gioi han trang) |
| S15 | validmodel/grocery-store-dataset | other | 5522 | 83 | co |
| S16 | yash161101/even-more-fruitssssss | other | 876 | 8 | co |
| S17 | jocelyndumlao/a-dataset-for-vegetable-identification | CC0-1.0 | 12000 | 3 | khong (gioi han trang) |
| S18 | marquis03/plants-classification | apache-2.0 | 11996 | 30 | khong (gioi han trang) |
| S19 | amiraamalia/plants-dataset-v2 | unknown | 183 | 9 | co |
| S20 | waibing/durianimage | unknown | 2411 | 8 | co |
| S21 | tankejie/duriansclassification | unknown | 999 | 3 | co |
| S22 | hoanghung2004/durian | unknown | 5451 | 10 | co |
| S23 | phihngtrnnguyn/durian | apache-2.0 | 2595 | 6 | co |
| S24 | fayazazeem/mangojackfruit | unknown | 2056 | 2 | co |
| S25 | darshanchaithram/jackfruit-images | unknown | 63 | 1 | co |
| S26 | nurfitriandini/rambutan | CC0-1.0 | 300 | 2 | co |
| S27 | ct0206181197/rambutan-v3 | unknown | 2811 | 6 | co |
| S28 | giantristiangapostol/magallanes-pomelo | apache-2.0 | 1425 | 34 | co |
| S29 | noamaanabdulazeem/guava-dataset | unknown | 527 | 5 | co |
| S30 | riharahaman/bitter-gourd | unknown | 2094 | 4 | co |
| S31 | leewanhung/mustard-greens-vegetable | unknown | 328 | 1 | co |
| S32 | phanhongho/sweet-potato | unknown | 498 | 5 | co |
| S33 | nguynphancminh/dragonfruitdataset-qma | apache-2.0 | 3505 | 11 | co |

## Số ảnh mỗi loại theo nguồn

Chỉ tính nguồn có giấy phép rõ ràng ở cột 'Tổng (giấy phép rõ)'; ngưỡng thiếu: < 150 ảnh.

| class_id | Loại | Dạng | Tổng | Tổng (giấy phép rõ) | Theo nguồn | Thiếu? |
|---|---|---|---|---|---|---|
| 1 | cà chua | - | 1231 | 973 | S12=604, S7=257, S15=238, S2=112, S19=20 |  |
| 2 | cà rốt | - | 812 | 721 | S12=620, S2=101, S15=91 |  |
| 3 | khoai tây | - | 808 | 712 | S12=615, S2=97, S15=96 |  |
| 4 | hành tây | - | 195 | 114 | S2=114, S15=81 | THIẾU |
| 5 | tỏi | - | 163 | 112 | S2=112, S15=51 | THIẾU |
| 6 | gừng | - | 127 | 88 | S2=88, S15=39 | THIẾU |
| 7 | dưa leo | - | 1031 | 970 | S12=608, S7=248, S2=114, S15=61 |  |
| 8 | bí đỏ | - | 0 | 0 | — | THIẾU |
| 9 | bắp cải | - | 156 | 112 | S2=112, S15=44 | THIẾU |
| 10 | bông cải xanh | - | 0 | 0 | — | THIẾU |
| 11 | cà tím | - | 153 | 104 | S2=104, S15=49 | THIẾU |
| 12 | ớt | - | 463 | 443 | S7=230, S2=213, S19=20 |  |
| 13 | bắp ngô | - | 128 | 107 | S2=107, S19=21 | THIẾU |
| 14 | khổ qua | - | 0 | 0 | — | THIẾU |
| 15 | khoai lang | - | 649 | 89 | S32=498, S2=89, S15=62 | THIẾU |
| 16 | rau muống | - | 271 | 251 | S7=251, S19=20 |  |
| 17 | cải xanh | - | 328 | 0 | S31=328 | THIẾU |
| 18 | xà lách | - | 116 | 116 | S2=116 | THIẾU |
| 19 | chuối | - | 1756 | 1520 | S7=803, S12=624, S16=119, S15=96, S2=93, S19=21 |  |
| 20 | cam | - | 956 | 697 | S12=609, S15=119, S16=119, S2=88, S19=21 |  |
| 21 | xoài | - | 2406 | 1223 | S24=1025, S12=605, S7=512, S2=106, S16=91, S15=67 |  |
| 22 | dưa hấu | - | 202 | 104 | S2=104, S15=98 | THIẾU |
| 23 | thanh long | - | 131 | 0 | S16=131 | THIẾU |
| 24 | dứa | - | 296 | 119 | S16=120, S2=119, S15=57 | THIẾU |
| 25 | đu đủ | - | 122 | 0 | S16=59, S15=43, S19=20 | THIẾU |
| 26 | ổi | - | 262 | 262 | S7=262 |  |
| 27 | bưởi | - | 0 | 0 | — | THIẾU |
| 28 | chôm chôm | - | 557 | 557 | S26=300, S7=257 |  |
| 29 | mít | chua_phan_dang | 1094 | 0 | S24=1031, S25=63 | THIẾU |
| 29 | mít | mui | 0 | 0 | — | THIẾU |
| 29 | mít | nguyen_qua | 0 | 0 | — | THIẾU |
| 30 | sầu riêng | chua_phan_dang | 3410 | 0 | S20=2411, S21=999 | THIẾU |
| 30 | sầu riêng | mui | 0 | 0 | — | THIẾU |
| 30 | sầu riêng | nguyen_qua | 0 | 0 | — | THIẾU |

## Loại/dạng thiếu (< 150 ảnh từ nguồn có giấy phép rõ)

- hành tây: 114
- tỏi: 112
- gừng: 88
- bí đỏ: 0
- bắp cải: 112
- bông cải xanh: 0
- cà tím: 104
- bắp ngô: 107
- khổ qua: 0
- khoai lang: 89
- cải xanh: 0
- xà lách: 116
- dưa hấu: 104
- thanh long: 0
- dứa: 119
- đu đủ: 0
- bưởi: 0
- mít (chua_phan_dang): 0
- mít (mui): 0
- mít (nguyen_qua): 0
- sầu riêng (chua_phan_dang): 0
- sầu riêng (mui): 0
- sầu riêng (nguyen_qua): 0
