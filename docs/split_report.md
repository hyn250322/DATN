# Báo cáo chia tập (Việc 4) — chỉ dữ liệu công khai

Sinh bởi `python -I src/split_data.py`; tham số ở data_meta/data_config.json (seed=42, val_ratio=0.2, min_val_per_class=50). Bỏ split gốc của các bộ; chỉ ảnh trang_thai = ok; chia theo đơn vị dup_group / group_id / ảnh, stratify theo class_id. **Không có tập test** từ dữ liệu công khai (test = ảnh tự chụp, chưa đụng tới).

Lưu ý: dedupe giữ đúng 1 ảnh ok mỗi dup_group, nên mỗi đơn vị chia hiện chỉ có 1 ảnh; group_id của ảnh công khai đang trống.

## 1. Số ảnh theo lớp × tập

| class_id | Tên | train | val | Tổng | % val | Ghi chú | class_weight | train bị cắt nếu cap=800 |
|---|---|---|---|---|---|---|---|---|
| 1 | cà chua | 1746 | 436 | 2182 | 20.0% |  | 0.475 | 946 |
| 2 | cà rốt | 962 | 240 | 1202 | 20.0% |  | 0.861 | 162 |
| 3 | khoai tây | 1026 | 256 | 1282 | 20.0% |  | 0.808 | 226 |
| 4 | hành tây | 284 | 71 | 355 | 20.0% |  | 2.917 | 0 |
| 5 | tỏi | 296 | 74 | 370 | 20.0% |  | 2.799 | 0 |
| 6 | dưa leo | 1338 | 334 | 1672 | 20.0% |  | 0.619 | 538 |
| 7 | bí đỏ | 797 | 199 | 996 | 20.0% |  | 1.040 | 0 |
| 8 | bắp cải | 903 | 226 | 1129 | 20.0% |  | 0.918 | 103 |
| 9 | bông cải xanh | 1034 | 259 | 1293 | 20.0% |  | 0.801 | 234 |
| 10 | súp lơ | 1177 | 294 | 1471 | 20.0% |  | 0.704 | 377 |
| 11 | cà tím | 1212 | 303 | 1515 | 20.0% |  | 0.684 | 412 |
| 12 | ớt | 653 | 163 | 816 | 20.0% |  | 1.269 | 0 |
| 13 | khổ qua | 836 | 209 | 1045 | 20.0% |  | 0.991 | 36 |
| 14 | bầu | 500 | 125 | 625 | 20.0% |  | 1.657 | 0 |
| 15 | củ cải trắng | 730 | 182 | 912 | 20.0% |  | 1.135 | 0 |
| 16 | khoai lang | 322 | 80 | 402 | 19.9% |  | 2.573 | 0 |
| 17 | rau muống | 196 | 50 | 246 | 20.3% | val nâng từ 49 lên 50 để đạt tối thiểu | 4.227 | 0 |
| 18 | chuối | 1786 | 446 | 2232 | 20.0% |  | 0.464 | 986 |
| 19 | cam | 713 | 178 | 891 | 20.0% |  | 1.162 | 0 |
| 20 | xoài | 1378 | 344 | 1722 | 20.0% |  | 0.601 | 578 |
| 21 | dưa hấu | 304 | 76 | 380 | 20.0% |  | 2.725 | 0 |
| 22 | thanh long | 479 | 120 | 599 | 20.0% |  | 1.730 | 0 |
| 23 | dứa | 512 | 128 | 640 | 20.0% |  | 1.618 | 0 |
| 24 | đu đủ | 1119 | 280 | 1399 | 20.0% |  | 0.740 | 319 |
| 25 | ổi | 826 | 206 | 1032 | 20.0% |  | 1.003 | 26 |
| 26 | chôm chôm | 1001 | 250 | 1251 | 20.0% |  | 0.828 | 201 |
| 27 | mít | 610 | 152 | 762 | 19.9% |  | 1.358 | 0 |
| 28 | sầu riêng | 328 | 82 | 410 | 20.0% |  | 2.526 | 0 |
| 29 | nhãn | 858 | 215 | 1073 | 20.0% |  | 0.966 | 58 |
| 30 | vải | 930 | 232 | 1162 | 20.0% |  | 0.891 | 130 |
| | **Tổng** | 24856 | 6210 | 31066 | 20.0% | | | 5332 |

class_weight ghi ở data_meta/class_weights.csv (N_train / (K · n_lớp), K=30). Cap 800 ảnh train/lớp: CHƯA áp dụng.

## 2. Tỉ lệ nguồn trong train và val

| Bộ | train | % train | val | % val |
|---|---|---|---|---|
| S4 | 6901 | 27.8% | 1749 | 28.2% |
| S6 | 9021 | 36.3% | 2210 | 35.6% |
| S7 | 2671 | 10.7% | 652 | 10.5% |
| S9 | 3539 | 14.2% | 873 | 14.1% |
| S12 | 2724 | 11.0% | 726 | 11.7% |

## 3. Lớp có val < 50

Không có.

Lớp phải nâng số ảnh val so với tỉ lệ 20% (không hạ ngưỡng): 17 rau muống (49 → 50).

## 4. Kiểm tra rò rỉ train–val

- dup_group xuất hiện ở cả train và val (xét mọi ảnh có split): **0**
- đơn vị chia (dup_group/group_id/ảnh) ở cả hai tập: **0**
- sha256 xuất hiện ở cả hai tập: **0**
- cặp ảnh cùng lớp, một train một val, pHash Hamming ≤ 6 (kiểm tra lại trực tiếp): **0**

Kết luận: không phát hiện rò rỉ theo các tiêu chí trên.
Giới hạn: chỉ phát hiện trùng/gần trùng theo pHash ≤ 6; ảnh cùng vật thể/cùng cảnh nhưng khác góc (vd. S4 chụp liên tiếp ở một chợ) có thể vẫn chia ở hai tập.

## 5. Tập ngoài phạm vi (data_meta/out_of_scope.csv, src/out_of_scope.py)

Tổng 74635 ảnh: ok 52527, trung_oos 21446, trung_30_lop 609, invalid 53. oos_val 11788, de_danh 40739, 129 tên chuẩn hóa. oos_val dùng chọn ngưỡng từ chối; tách hẳn khỏi tập test ngoài phạm vi sẽ tự chụp.

| Tên chuẩn hóa | Tên gốc | Bộ | oos_val | de_danh |
|---|---|---|---|---|
| abiu | abiu | S9 | 100 | 178 |
| acai | acai | S9 | 100 | 274 |
| acerola | acerola | S9 | 100 | 311 |
| ackee | ackee | S9 | 100 | 196 |
| amaranth | Amaranth | S6 | 9 | 0 |
| ambarella | ambarella | S9 | 100 | 239 |
| apple | Apple, FreshApple, apple | S6, S9, S12 | 100 | 1193 |
| apricot | Apricot, apricot | S6, S9 | 100 | 323 |
| asparagus | Asparagus | S6 | 27 | 0 |
| avocado | Avocado, avocado | S6, S9 | 100 | 536 |
| barbadine | barbadine | S9 | 100 | 248 |
| barberry | barberry | S9 | 100 | 299 |
| basil | Basil | S7 | 100 | 140 |
| bean | Bean, Beans | S4, S6 | 100 | 898 |
| beetroot | Beetroot | S6 | 78 | 0 |
| bellpepper | Bell Pepper, FreshBellpepper | S6, S12 | 100 | 402 |
| betelnut | betel_nut | S9 | 100 | 323 |
| blackberry | Black Berry, black_berry | S6, S9 | 100 | 902 |
| blackcurrent | Black Current | S6 | 100 | 765 |
| blackmullberry | black_mullberry | S9 | 100 | 327 |
| blueberry | Blueberry | S6 | 2 | 0 |
| brazilnut | brazil_nut | S9 | 100 | 332 |
| camucamu | camu_camu | S9 | 100 | 215 |
| capsicum | Capsicum | S4, S6 | 100 | 820 |
| cashew | Cashew, cashew | S6, S9 | 100 | 847 |
| cempedak | cempedak | S9 | 100 | 302 |
| chenet | chenet | S9 | 100 | 252 |
| cherimoya | cherimoya | S9 | 100 | 307 |
| chico | chico | S9 | 100 | 324 |
| chikoo | Chikoo | S6 | 22 | 0 |
| chokeberry | chokeberry | S9 | 100 | 326 |
| clusterfig | cluster_fig | S9 | 100 | 291 |
| coconut | Coconut, coconut | S6, S9 | 100 | 635 |
| corn | Corn | S6 | 100 | 52 |
| cornkernel | corn_kernel | S9 | 100 | 342 |
| cranberry | Cranberry, cranberry | S6, S9 | 100 | 836 |
| cupuacu | cupuacu | S9 | 100 | 244 |
| custardapple | Custard Apple, custard_apple | S6, S9 | 100 | 507 |
| damson | damson | S9 | 100 | 280 |
| date | Dates | S6 | 100 | 312 |
| dewberry | dewberry | S9 | 100 | 329 |
| elderberry | Elderberry, elderberry | S6, S9 | 100 | 779 |
| emblic | emblic | S9 | 100 | 272 |
| feijoa | feijoa | S9 | 100 | 312 |
| fig | Fig, fig | S6, S9 | 100 | 792 |
| fingerlime | finger_lime | S9 | 100 | 224 |
| ginger | Ginger | S6 | 65 | 0 |
| gooseberry | Gooseberry, gooseberry | S6, S9 | 100 | 851 |
| goumi | goumi | S9 | 100 | 255 |
| grape | Grapes, grape | S6, S9 | 100 | 595 |
| grapefruit | grapefruit | S9 | 100 | 316 |
| greengage | greengage | S9 | 100 | 278 |
| grenadilla | grenadilla | S9 | 100 | 317 |
| hardkiwi | hard_kiwi | S9 | 100 | 287 |
| hawthorn | hawthorn | S9 | 100 | 322 |
| hogplum | hog_plum | S9 | 100 | 296 |
| hornedmelon | horned_melon | S9 | 100 | 312 |
| indianstrawberry | indian_strawberry | S9 | 100 | 256 |
| jaboticaba | jaboticaba | S9 | 100 | 278 |
| jamaicacherry | jamaica_cherry | S9 | 100 | 300 |
| jambul | jambul | S9 | 100 | 300 |
| javaapple | JavaApple | S7 | 100 | 155 |
| jocote | jocote | S9 | 100 | 245 |
| jujube | jujube | S9 | 100 | 335 |
| kaffirlime | kaffir_lime | S9 | 100 | 275 |
| kiwi | Kiwi | S6 | 100 | 322 |
| kumquat | kumquat | S9 | 100 | 312 |
| lablab | lablab | S9 | 100 | 283 |
| langsat | langsat | S9 | 100 | 299 |
| lemon | Lemon | S6 | 100 | 291 |
| lemongrass | Lemongrass | S7 | 100 | 180 |
| lettuce | Lettuce | S6 | 92 | 0 |
| longbean | LongBean | S7 | 100 | 138 |
| mabolo | mabolo | S9 | 100 | 202 |
| malayapple | malay_apple | S9 | 100 | 271 |
| mandarine | mandarine | S9 | 100 | 287 |
| mangosteen | Mangosteen, mangosteen | S7, S9 | 100 | 541 |
| medlar | medlar | S9 | 100 | 312 |
| mockstrawberry | mock_strawberry | S9 | 100 | 248 |
| morinda | morinda | S9 | 100 | 308 |
| mountainsoursop | mountain_soursop | S9 | 100 | 276 |
| mushroom | Mushroom | S6 | 100 | 155 |
| muskmelon | Muskmelon | S6 | 100 | 694 |
| oilpalm | oil_palm | S9 | 100 | 323 |
| okra | Okra | S6 | 100 | 112 |
| olive | Olive, olive | S6, S9 | 100 | 837 |
| otaheiteapple | otaheite_apple | S9 | 100 | 269 |
| passionfruit | Passion Fruit, passion_fruit | S6, S9 | 100 | 323 |
| pawpaw | pawpaw | S9 | 100 | 223 |
| pea | Peas, pea | S6, S9 | 100 | 403 |
| peach | Peach | S6 | 4 | 0 |
| peaeggplant | PeaEggplant | S7 | 100 | 191 |
| pear | Pear | S6 | 88 | 0 |
| plum | Plum | S6 | 5 | 0 |
| plumcot | plumcot | S9 | 100 | 302 |
| pomegranate | Pomegranate, pomegranate | S6, S9 | 100 | 611 |
| priklypear | prikly_pear | S9 | 100 | 327 |
| quince | quince | S9 | 100 | 288 |
| raspberry | Raspberry, raspberry | S6, S9 | 100 | 317 |
| redcurrant | redcurrant | S9 | 100 | 312 |
| ridgegourd | Ridge Gourd | S6 | 100 | 839 |
| rosehip | rose_hip | S9 | 100 | 272 |
| roseleafbramble | rose_leaf_bramble | S9 | 100 | 214 |
| rottenapple | RottenApple | S12 | 100 | 444 |
| rottenbellpepper | RottenBellpepper | S12 | 100 | 372 |
| rottenstrawberry | RottenStrawberry | S12 | 100 | 414 |
| salak | Salak, salak | S7, S9 | 100 | 525 |
| santol | santol | S9 | 100 | 299 |
| sapodilla | sapodilla | S9 | 100 | 254 |
| seabuckthorn | sea_buckthorn | S9 | 100 | 275 |
| shallot | Shallots | S7 | 100 | 147 |
| spinach | Spinach | S6 | 90 | 0 |
| strawberry | FreshStrawberry, Strawberry | S6, S12 | 100 | 692 |
| strawberryguava | strawberry_guava | S9 | 100 | 215 |
| sugarapple | sugar_apple | S9 | 100 | 319 |
| tamarind | Tamarind | S6 | 31 | 0 |
| taroroot | Taro Roots | S6 | 18 | 0 |
| taxusbaccata | taxus_baccata | S9 | 100 | 280 |
| thaieggplant | ThaiEggplant | S7 | 100 | 128 |
| tinda | Tinda | S6 | 16 | 0 |
| turnip | Turnip | S6 | 91 | 0 |
| uglifruit | ugli_fruit | S9 | 100 | 215 |
| waxgourd | Wax Gourd | S6 | 100 | 603 |
| whitecurrant | white_currant | S9 | 100 | 263 |
| woodapple | Wood Apple | S6 | 15 | 0 |
| yalipear | yali_pear | S9 | 100 | 287 |
| yam | Yam | S6 | 14 | 0 |
| yellowplum | yellow_plum | S9 | 100 | 266 |
| zucchini | Zucchini | S6 | 21 | 0 |

