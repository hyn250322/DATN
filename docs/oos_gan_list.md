# Danh sách tên ngoài phạm vi "gần" (muc_gan = gan) — chờ người dùng duyệt

Dùng cho cột `muc_gan` trong data_meta/out_of_scope.csv (gan | xa), khai báo ở `GAN` trong src/out_of_scope.py.
Tên là tên chuẩn hóa (`ten_chuan`: chữ thường, chỉ a-z, bỏ tiền tố fresh, đổi số nhiều theo bảng PLURAL).
Số ảnh: xem bảng ở cuối (sinh lại sau mỗi lần chạy out_of_scope.py — số trong file này ghi tay từ lần chạy 2026-10-26).

## 1. Danh sách người dùng đưa (đã áp dụng)

| ten_chuan | Tên gốc | Bộ | Gần với lớp |
|---|---|---|---|
| cempedak | cempedak | S9 | 27 mít |
| sugarapple | sugar_apple | S9 | (na) |
| custardapple | Custard Apple, custard_apple | S6, S9 | (na) |
| chico | chico | S9 | (hồng xiêm) |
| sapodilla | sapodilla | S9 | (hồng xiêm) |
| strawberryguava | strawberry_guava | S9 | 25 ổi |
| mandarine | mandarine | S9 | 19 cam |
| grapefruit | grapefruit | S9 | 19 cam |
| uglifruit | ugli_fruit | S9 | 19 cam |
| langsat | langsat | S9 | 29 nhãn |
| jambul | jambul | S9 | — |
| ridgegourd | Ridge Gourd | S6 | 14 bầu / 6 dưa leo |
| waxgourd | Wax Gourd | S6 | 14 bầu |
| mangosteen | Mangosteen, mangosteen | S7, S9 | — |
| javaapple | JavaApple | S7 | — |
| salak | Salak, salak | S7, S9 | — |
| cherimoya | cherimoya | S9 | (na) |
| hogplum | hog_plum | S9 | — |

Cả 18 tên đều có trong dữ liệu. Cột "Gần với lớp" là ghi chú của tôi để tham khảo, không dùng trong code.

## 2. Đề xuất thêm (CHƯA áp dụng — bạn quyết)

| ten_chuan | Tên gốc (bộ) | Lý do |
|---|---|---|
| chikoo | Chikoo (S6) | cùng loại với chico/sapodilla (hồng xiêm) nhưng khác tên gốc |
| shallot | Shallots (S7) | hành tím, dễ nhầm 4 hành tây |
| turnip | Turnip (S6) | củ cải tròn, gần 15 củ cải trắng |
| zucchini | Zucchini (S6) | bí ngòi, gần 6 dưa leo / 14 bầu |
| tinda | Tinda (S6) | bí Ấn Độ, gần 14 bầu |
| bellpepper, capsicum, rottenbellpepper | Bell Pepper, FreshBellpepper (S6, S12), Capsicum (S4, S6), RottenBellpepper (S12) | ớt chuông, gần 12 ớt |
| thaieggplant, peaeggplant | ThaiEggplant, PeaEggplant (S7) | gần 11 cà tím |
| corn, cornkernel | Corn (S6), corn_kernel (S9) | lớp bắp ngô đã bỏ |
| taroroot, yam | Taro Roots, Yam (S6) | củ, gần 16 khoai lang / 3 khoai tây |
| kumquat, lemon, kaffirlime, fingerlime | (S6, S9) | họ cam |
| spinach, amaranth | Spinach, Amaranth (S6) | rau lá, gần 17 rau muống |
| longbean | LongBean (S7) | đậu đũa |
| muskmelon | Muskmelon (S6) | dưa lưới, gần 21 dưa hấu (vỏ khác, ruột khác) |
| pawpaw | pawpaw (S9) | tên tiếng Anh đôi khi dùng cho đu đủ (24); ở S9 có thể là Asimina — cần xem ảnh |
| malayapple, otaheiteapple | malay_apple, otaheite_apple (S9) | cùng nhóm với javaapple (mận/roi) |
| mountainsoursop | mountain_soursop (S9) | gần na/mãng cầu |
| santol | santol (S9) | quả tròn vàng nâu, có thể gần nhãn/ổi |

## 3. Số ảnh theo tên trong danh sách 1 (lần chạy 2026-10-26)

Từ `python -I src/out_of_scope.py --run-name oos-20261026`. Tổng muc_gan: gan 10221 ảnh, xa 64414 ảnh.
oos_val: gan 1800 (18 tên × 100), xa 9988.

| ten_chuan | oos_val | de_danh | trung_oos | trung_30_lop | invalid |
|---|---|---|---|---|---|
| cempedak | 100 | 302 | 37 | 9 | 2 |
| cherimoya | 100 | 307 | 39 | 4 | 0 |
| chico | 100 | 324 | 26 | 0 | 0 |
| custardapple | 100 | 507 | 385 | 7 | 1 |
| grapefruit | 100 | 316 | 33 | 1 | 0 |
| hogplum | 100 | 296 | 48 | 5 | 1 |
| jambul | 100 | 300 | 47 | 2 | 1 |
| javaapple | 100 | 155 | 6 | 1 | 0 |
| langsat | 100 | 299 | 46 | 5 | 0 |
| mandarine | 100 | 287 | 57 | 3 | 3 |
| mangosteen | 100 | 541 | 73 | 1 | 0 |
| ridgegourd | 100 | 839 | 111 | 9 | 0 |
| salak | 100 | 525 | 100 | 2 | 0 |
| sapodilla | 100 | 254 | 96 | 0 | 0 |
| strawberryguava | 100 | 215 | 113 | 21 | 1 |
| sugarapple | 100 | 319 | 30 | 1 | 0 |
| uglifruit | 100 | 215 | 129 | 5 | 1 |
| waxgourd | 100 | 603 | 348 | 7 | 0 |

Ghi chú: strawberryguava có 21 ảnh trùng/gần trùng với ảnh 30 lớp (nhiều nhất), cempedak và ridgegourd 9 —
đáng xem các ảnh này có bị gán nhầm vào lớp trong phạm vi (ổi, mít, bầu) ở bộ khác không.
