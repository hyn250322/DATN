# Kiểm kê lớp ảnh các bộ Kaggle đã tải

Sinh bởi `python -I src/inventory.py`. Số ảnh = số file ảnh đếm trên máy (theo đuôi file),
cộng mọi thư mục cha (train/test/val...); cột phân bố cho thấy bản sao trùng nếu có.
Nhãn theo data_meta/kaggle_class_map.csv (trang_thai: chac_chan | can_xac_nhan | out_of_scope).
Chưa loại ảnh trùng/hỏng (xem docs/dedupe_report.md).

## Tóm tắt các bộ

| Mã | Bộ | Giấy phép | Size (byte, search.json) | Số lớp | Ảnh | File khác |
|---|---|---|---|---|---|---|
| S6 | abhisheksubhashswami/fruits-and-vegetables | CC0-1.0 | 571642037 | 77 | 46912 | 1 |
| S7 | jingyazhang97/native-southeast-asian-produce-22-classes-v2 | CC0-1.0 | 1856548988 | 22 | 5763 | 0 |
| S9 | marquis03/fruits-100 | apache-2.0 | 657700914 | 101 | 50000 | 6 |
| S4 | misrakahmed/vegetable-image-dataset | CC-BY-SA-4.0 | 560031432 | 15 | 21000 | 0 |
| S12 | muhriddinmuxiddinov/fruits-and-vegetables-dataset | CC0-1.0 | 911969808 | 20 | 12000 | 0 |

## Số ảnh theo class_id × bộ (chỉ trang_thai = chac_chan, trước dedupe; YẾU = < 500)

| class_id | Tên | S6 | S7 | S9 | S4 | S12 | Tổng | < 500 |
|---|---|---|---|---|---|---|---|---|
| 1 | cà chua | 880 | 257 | 0 | 1400 | 604 | 3141 |  |
| 2 | cà rốt | 631 | 0 | 0 | 1400 | 620 | 2651 |  |
| 3 | khoai tây | 127 | 0 | 0 | 1400 | 615 | 2142 |  |
| 4 | hành tây | 644 | 0 | 0 | 0 | 0 | 644 |  |
| 5 | tỏi | 642 | 0 | 0 | 0 | 0 | 642 |  |
| 6 | dưa leo | 644 | 248 | 0 | 1400 | 608 | 2900 |  |
| 7 | bí đỏ | 1050 | 0 | 0 | 1400 | 0 | 2450 |  |
| 8 | bắp cải | 142 | 0 | 0 | 1400 | 0 | 1542 |  |
| 9 | bông cải xanh | 550 | 0 | 0 | 1400 | 0 | 1950 |  |
| 10 | súp lơ | 632 | 0 | 0 | 1400 | 0 | 2032 |  |
| 11 | cà tím | 134 | 0 | 450 | 1400 | 0 | 1984 |  |
| 12 | ớt | 637 | 230 | 450 | 0 | 0 | 1317 |  |
| 13 | khổ qua | 1050 | 0 | 450 | 1400 | 0 | 2900 |  |
| 14 | bầu | 1050 | 0 | 0 | 1400 | 0 | 2450 |  |
| 15 | củ cải trắng | 1050 | 0 | 0 | 1400 | 0 | 2450 |  |
| 16 | khoai lang | 619 | 0 | 0 | 0 | 0 | 619 |  |
| 17 | rau muống | 0 | 251 | 0 | 0 | 0 | 251 | **YẾU** |
| 18 | chuối | 1040 | 803 | 450 | 0 | 624 | 2917 |  |
| 19 | cam | 636 | 0 | 0 | 0 | 609 | 1245 |  |
| 20 | xoài | 650 | 512 | 450 | 0 | 605 | 2217 |  |
| 21 | dưa hấu | 687 | 0 | 0 | 0 | 0 | 687 |  |
| 22 | thanh long | 550 | 0 | 450 | 0 | 0 | 1000 |  |
| 23 | dứa | 691 | 0 | 450 | 0 | 0 | 1141 |  |
| 24 | đu đủ | 550 | 0 | 450 | 1400 | 0 | 2400 |  |
| 25 | ổi | 1074 | 262 | 450 | 0 | 0 | 1786 |  |
| 26 | chôm chôm | 1167 | 257 | 450 | 0 | 0 | 1874 |  |
| 27 | mít | 549 | 0 | 450 | 0 | 0 | 999 |  |
| 28 | sầu riêng | 0 | 0 | 450 | 0 | 0 | 450 | **YẾU** |
| 29 | nhãn | 1068 | 293 | 450 | 0 | 0 | 1811 |  |
| 30 | vải | 1058 | 276 | 0 | 0 | 0 | 1334 |  |

## S6 abhisheksubhashswami/fruits-and-vegetables

Giấy phép: CC0-1.0. Số lớp: 77. Ảnh: 46912. File khác: 1.

| Tên lớp gốc | Số ảnh | Phân bố theo thư mục cha | Bộ | Giấy phép | Nhãn |
|---|---|---|---|---|---|
| Amaranth | 18 | dataset/test: 9; dataset/train: 9 | S6 | CC0-1.0 | [out_of_scope] (không thuộc 30 lớp) |
| Apple | 715 | dataset/test: 50; dataset/train: 665 | S6 | CC0-1.0 | [out_of_scope] (không thuộc 30 lớp) |
| Apricot | 542 | dataset/test: 50; dataset/train: 492 | S6 | CC0-1.0 | [out_of_scope] (không thuộc 30 lớp) |
| Asparagus | 54 | dataset/test: 27; dataset/train: 27 | S6 | CC0-1.0 | [out_of_scope] (không thuộc 30 lớp) |
| Avocado | 280 | dataset/test: 50; dataset/train: 230 | S6 | CC0-1.0 | [out_of_scope] (không thuộc 30 lớp) |
| Banana | 1040 | dataset/test: 50; dataset/train: 990 | S6 | CC0-1.0 | 18: chuối [chac_chan] |
| Beans | 1050 | dataset/test: 50; dataset/train: 1000 | S6 | CC0-1.0 | [out_of_scope] (không thuộc 30 lớp) |
| Beetroot | 138 | dataset/test: 50; dataset/train: 88 | S6 | CC0-1.0 | [out_of_scope] (không thuộc 30 lớp) |
| Bell Pepper | 1250 | dataset/test: 50; dataset/train: 1200 | S6 | CC0-1.0 | [out_of_scope] (ớt chuông) |
| Bitter Gourd | 1050 | dataset/test: 50; dataset/train: 1000 | S6 | CC0-1.0 | 13: khổ qua [chac_chan] |
| Black Berry | 1179 | dataset/test: 50; dataset/train: 1129 | S6 | CC0-1.0 | [out_of_scope] (không thuộc 30 lớp) |
| Black Current | 1055 | dataset/test: 50; dataset/train: 1005 | S6 | CC0-1.0 | [out_of_scope] (không thuộc 30 lớp) |
| Blueberry | 512 | dataset/test: 50; dataset/train: 462 | S6 | CC0-1.0 | [out_of_scope] (không thuộc 30 lớp) |
| Bottle Gourd | 1050 | dataset/test: 50; dataset/train: 1000 | S6 | CC0-1.0 | 14: bầu [chac_chan] |
| Brinjal | 134 | dataset/test: 50; dataset/train: 84 | S6 | CC0-1.0 | 11: cà tím [chac_chan] |
| Broccoli | 550 | dataset/test: 50; dataset/train: 500 | S6 | CC0-1.0 | 9: bông cải xanh [chac_chan] |
| Cabbage | 142 | dataset/test: 50; dataset/train: 92 | S6 | CC0-1.0 | 8: bắp cải [chac_chan] |
| Capsicum | 139 | dataset/test: 50; dataset/train: 89 | S6 | CC0-1.0 | [out_of_scope] (ớt chuông) |
| Carrot | 631 | dataset/test: 50; dataset/train: 581 | S6 | CC0-1.0 | 2: cà rốt [chac_chan] |
| Cashew | 1074 | dataset/test: 50; dataset/train: 1024 | S6 | CC0-1.0 | [out_of_scope] (không thuộc 30 lớp) |
| Cauliflower | 632 | dataset/test: 50; dataset/train: 582 | S6 | CC0-1.0 | 10: súp lơ [chac_chan] |
| Chikoo | 44 | dataset/test: 22; dataset/train: 22 | S6 | CC0-1.0 | [out_of_scope] (không thuộc 30 lớp) |
| Chilli | 637 | dataset/test: 50; dataset/train: 587 | S6 | CC0-1.0 | 12: ớt [chac_chan] |
| Coconut | 550 | dataset/test: 50; dataset/train: 500 | S6 | CC0-1.0 | [out_of_scope] (không thuộc 30 lớp) |
| Corn | 228 | dataset/test: 50; dataset/train: 178 | S6 | CC0-1.0 | [out_of_scope] (bắp ngô - đã bỏ khỏi 30 lớp) |
| Cranberry | 1068 | dataset/test: 50; dataset/train: 1018 | S6 | CC0-1.0 | [out_of_scope] (không thuộc 30 lớp) |
| Cucumber | 644 | dataset/test: 50; dataset/train: 594 | S6 | CC0-1.0 | 6: dưa leo [chac_chan] |
| Custard Apple | 550 | dataset/test: 50; dataset/train: 500 | S6 | CC0-1.0 | [out_of_scope] (không thuộc 30 lớp) |
| Dates | 549 | dataset/test: 50; dataset/train: 499 | S6 | CC0-1.0 | [out_of_scope] (không thuộc 30 lớp) |
| Dragon Fruit | 550 | dataset/test: 50; dataset/train: 500 | S6 | CC0-1.0 | 22: thanh long [chac_chan] |
| Elderberry | 1063 | dataset/test: 50; dataset/train: 1013 | S6 | CC0-1.0 | [out_of_scope] (không thuộc 30 lớp) |
| Fig | 1062 | dataset/test: 50; dataset/train: 1012 | S6 | CC0-1.0 | [out_of_scope] (không thuộc 30 lớp) |
| Garlic | 642 | dataset/test: 50; dataset/train: 592 | S6 | CC0-1.0 | 5: tỏi [chac_chan] |
| Ginger | 118 | dataset/test: 50; dataset/train: 68 | S6 | CC0-1.0 | [out_of_scope] (gừng - đã bỏ khỏi 30 lớp) |
| Gooseberry | 1093 | dataset/test: 50; dataset/train: 1043 | S6 | CC0-1.0 | [out_of_scope] (không thuộc 30 lớp) |
| Grapes | 650 | dataset/test: 50; dataset/train: 600 | S6 | CC0-1.0 | [out_of_scope] (không thuộc 30 lớp) |
| Guava | 1074 | dataset/test: 50; dataset/train: 1024 | S6 | CC0-1.0 | 25: ổi [chac_chan] |
| Jackfruit | 549 | dataset/test: 50; dataset/train: 499 | S6 | CC0-1.0 | 27: mít [chac_chan] |
| Kiwi | 638 | dataset/test: 50; dataset/train: 588 | S6 | CC0-1.0 | [out_of_scope] (không thuộc 30 lớp) |
| Lemon | 663 | dataset/test: 50; dataset/train: 613 | S6 | CC0-1.0 | [out_of_scope] (không thuộc 30 lớp) |
| Lettuce | 147 | dataset/test: 50; dataset/train: 97 | S6 | CC0-1.0 | [out_of_scope] (xà lách - đã bỏ khỏi 30 lớp) |
| Litchi | 1058 | dataset/test: 50; dataset/train: 1008 | S6 | CC0-1.0 | 30: vải [chac_chan] |
| Longan | 1068 | dataset/test: 50; dataset/train: 1018 | S6 | CC0-1.0 | 29: nhãn [chac_chan] |
| Mango | 650 | dataset/test: 50; dataset/train: 600 | S6 | CC0-1.0 | 20: xoài [chac_chan] |
| Mushroom | 550 | dataset/test: 50; dataset/train: 500 | S6 | CC0-1.0 | [out_of_scope] (không thuộc 30 lớp) |
| Muskmelon | 898 | dataset/test: 50; dataset/train: 848 | S6 | CC0-1.0 | [out_of_scope] (không thuộc 30 lớp) |
| Okra | 578 | dataset/test: 50; dataset/train: 528 | S6 | CC0-1.0 | [out_of_scope] (không thuộc 30 lớp) |
| Olive | 1082 | dataset/test: 50; dataset/train: 1032 | S6 | CC0-1.0 | [out_of_scope] (không thuộc 30 lớp) |
| Onion | 644 | dataset/test: 50; dataset/train: 594 | S6 | CC0-1.0 | 4: hành tây [chac_chan] |
| Orange | 636 | dataset/test: 50; dataset/train: 586 | S6 | CC0-1.0 | 19: cam [chac_chan] |
| Papaya | 550 | dataset/test: 50; dataset/train: 500 | S6 | CC0-1.0 | 24: đu đủ [chac_chan] |
| Passion Fruit | 540 | dataset/test: 50; dataset/train: 490 | S6 | CC0-1.0 | [out_of_scope] (không thuộc 30 lớp) |
| Peach | 542 | dataset/test: 50; dataset/train: 492 | S6 | CC0-1.0 | [out_of_scope] (không thuộc 30 lớp) |
| Pear | 835 | dataset/test: 50; dataset/train: 785 | S6 | CC0-1.0 | [out_of_scope] (không thuộc 30 lớp) |
| Peas | 150 | dataset/test: 50; dataset/train: 100 | S6 | CC0-1.0 | [out_of_scope] (không thuộc 30 lớp) |
| Pineapple | 691 | dataset/test: 50; dataset/train: 641 | S6 | CC0-1.0 | 23: dứa [chac_chan] |
| Plum | 497 | dataset/test: 50; dataset/train: 447 | S6 | CC0-1.0 | [out_of_scope] (không thuộc 30 lớp) |
| Pomegranate | 673 | dataset/test: 50; dataset/train: 623 | S6 | CC0-1.0 | [out_of_scope] (không thuộc 30 lớp) |
| Potato | 127 | dataset/test: 50; dataset/train: 77 | S6 | CC0-1.0 | 3: khoai tây [chac_chan] |
| Pumpkin | 1050 | dataset/test: 50; dataset/train: 1000 | S6 | CC0-1.0 | 7: bí đỏ [chac_chan] |
| Radish | 1050 | dataset/test: 50; dataset/train: 1000 | S6 | CC0-1.0 | 15: củ cải trắng [chac_chan] |
| Rambutan | 1167 | dataset/test: 50; dataset/train: 1117 | S6 | CC0-1.0 | 26: chôm chôm [chac_chan] |
| Raspberry | 540 | dataset/test: 50; dataset/train: 490 | S6 | CC0-1.0 | [out_of_scope] (không thuộc 30 lớp) |
| Ridge Gourd | 1059 | dataset/test: 50; dataset/train: 1009 | S6 | CC0-1.0 | [out_of_scope] (không thuộc 30 lớp) |
| Spinach | 147 | dataset/test: 50; dataset/train: 97 | S6 | CC0-1.0 | [out_of_scope] (rau bina) |
| Strawberry | 746 | dataset/test: 50; dataset/train: 696 | S6 | CC0-1.0 | [out_of_scope] (không thuộc 30 lớp) |
| Sweet Potato | 619 | dataset/test: 50; dataset/train: 569 | S6 | CC0-1.0 | 16: khoai lang [chac_chan] |
| Tamarind | 62 | dataset/test: 31; dataset/train: 31 | S6 | CC0-1.0 | [out_of_scope] (không thuộc 30 lớp) |
| Taro Roots | 36 | dataset/test: 18; dataset/train: 18 | S6 | CC0-1.0 | [out_of_scope] (không thuộc 30 lớp) |
| Tinda | 32 | dataset/test: 16; dataset/train: 16 | S6 | CC0-1.0 | [out_of_scope] (không thuộc 30 lớp) |
| Tomato | 880 | dataset/test: 50; dataset/train: 830 | S6 | CC0-1.0 | 1: cà chua [chac_chan] |
| Turnip | 148 | dataset/test: 50; dataset/train: 98 | S6 | CC0-1.0 | [out_of_scope] (không thuộc 30 lớp) |
| Watermelon | 687 | dataset/test: 50; dataset/train: 637 | S6 | CC0-1.0 | 21: dưa hấu [chac_chan] |
| Wax Gourd | 1058 | dataset/test: 50; dataset/train: 1008 | S6 | CC0-1.0 | [out_of_scope] (không thuộc 30 lớp) |
| Wood Apple | 32 | dataset/test: 16; dataset/train: 16 | S6 | CC0-1.0 | [out_of_scope] (không thuộc 30 lớp) |
| Yam | 30 | dataset/test: 15; dataset/train: 15 | S6 | CC0-1.0 | [out_of_scope] (không thuộc 30 lớp) |
| Zucchini | 46 | dataset/test: 23; dataset/train: 23 | S6 | CC0-1.0 | [out_of_scope] (không thuộc 30 lớp) |

## S7 jingyazhang97/native-southeast-asian-produce-22-classes-v2

Giấy phép: CC0-1.0. Số lớp: 22. Ảnh: 5763. File khác: 0.

| Tên lớp gốc | Số ảnh | Phân bố theo thư mục cha | Bộ | Giấy phép | Nhãn |
|---|---|---|---|---|---|
| Basil | 245 | test/test: 20; train/train: 180; val/val: 45 | S7 | CC0-1.0 | [out_of_scope] (không thuộc 30 lớp) |
| CavendishBanana | 237 | test/test: 15; train/train: 177; val/val: 45 | S7 | CC0-1.0 | 18: chuối [chac_chan] |
| Cucumber | 248 | test/test: 32; train/train: 173; val/val: 43 | S7 | CC0-1.0 | 6: dưa leo [chac_chan] |
| GoldenMango | 264 | test/test: 29; train/train: 189; val/val: 46 | S7 | CC0-1.0 | 20: xoài [chac_chan] |
| GreenMango | 248 | test/test: 32; train/train: 173; val/val: 43 | S7 | CC0-1.0 | 20: xoài [chac_chan] |
| Guava | 262 | test/test: 27; train/train: 186; val/val: 49 | S7 | CC0-1.0 | 25: ổi [chac_chan] |
| JavaApple | 262 | test/test: 36; train/train: 177; val/val: 49 | S7 | CC0-1.0 | [out_of_scope] (không thuộc 30 lớp) |
| LadyFingerBanana | 294 | test/test: 20; train/train: 219; val/val: 55 | S7 | CC0-1.0 | 18: chuối [chac_chan] |
| Lemongrass | 292 | test/test: 38; train/train: 203; val/val: 51 | S7 | CC0-1.0 | [out_of_scope] (không thuộc 30 lớp) |
| Longan | 293 | test/test: 38; train/train: 204; val/val: 51 | S7 | CC0-1.0 | 29: nhãn [chac_chan] |
| LongBean | 240 | test/test: 28; train/train: 170; val/val: 42 | S7 | CC0-1.0 | [out_of_scope] (không thuộc 30 lớp) |
| Lychee | 276 | test/test: 22; train/train: 203; val/val: 51 | S7 | CC0-1.0 | 30: vải [chac_chan] |
| Mangosteen | 265 | test/test: 34; train/train: 182; val/val: 49 | S7 | CC0-1.0 | [out_of_scope] (măng cụt - không phải xoài) |
| PeaEggplant | 292 | test/test: 19; train/train: 218; val/val: 55 | S7 | CC0-1.0 | [out_of_scope] (cà pháo/cà dại - không thuộc cà tím) |
| PisangTanduk | 272 | test/test: 26; train/train: 197; val/val: 49 | S7 | CC0-1.0 | 18: chuối [chac_chan] |
| Rambutan | 257 | test/test: 39; train/train: 174; val/val: 44 | S7 | CC0-1.0 | 26: chôm chôm [chac_chan] |
| RedChiliPepper | 230 | test/test: 22; train/train: 166; val/val: 42 | S7 | CC0-1.0 | 12: ớt [chac_chan] |
| Salak | 277 | test/test: 30; train/train: 197; val/val: 50 | S7 | CC0-1.0 | [out_of_scope] (không thuộc 30 lớp) |
| Shallots | 267 | test/test: 18; train/train: 199; val/val: 50 | S7 | CC0-1.0 | [out_of_scope] (không thuộc 30 lớp) |
| ThaiEggplant | 234 | test/test: 30; train/train: 163; val/val: 41 | S7 | CC0-1.0 | [out_of_scope] (cà tím Thái - không thuộc cà tím) |
| Tomato | 257 | test/test: 29; train/train: 182; val/val: 46 | S7 | CC0-1.0 | 1: cà chua [chac_chan] |
| WaterSpinach | 251 | test/test: 25; train/train: 181; val/val: 45 | S7 | CC0-1.0 | 17: rau muống [chac_chan] |

## S9 marquis03/fruits-100

Giấy phép: apache-2.0. Số lớp: 101. Ảnh: 50000. File khác: 6.

| Tên lớp gốc | Số ảnh | Phân bố theo thư mục cha | Bộ | Giấy phép | Nhãn |
|---|---|---|---|---|---|
| (thư mục tên số, không nhãn) | 5000 | test/<số>: 5000 | S9 | apache-2.0 | [out_of_scope] (không có nhãn (test.csv category=-1)) |
| abiu | 450 | train: 400; val: 50 | S9 | apache-2.0 | [out_of_scope] (không thuộc 30 lớp) |
| acai | 450 | train: 400; val: 50 | S9 | apache-2.0 | [out_of_scope] (không thuộc 30 lớp) |
| acerola | 450 | train: 400; val: 50 | S9 | apache-2.0 | [out_of_scope] (không thuộc 30 lớp) |
| ackee | 450 | train: 400; val: 50 | S9 | apache-2.0 | [out_of_scope] (không thuộc 30 lớp) |
| ambarella | 450 | train: 400; val: 50 | S9 | apache-2.0 | [out_of_scope] (không thuộc 30 lớp) |
| apple | 450 | train: 400; val: 50 | S9 | apache-2.0 | [out_of_scope] (không thuộc 30 lớp) |
| apricot | 450 | train: 400; val: 50 | S9 | apache-2.0 | [out_of_scope] (không thuộc 30 lớp) |
| avocado | 450 | train: 400; val: 50 | S9 | apache-2.0 | [out_of_scope] (không thuộc 30 lớp) |
| banana | 450 | train: 400; val: 50 | S9 | apache-2.0 | 18: chuối [chac_chan] |
| barbadine | 450 | train: 400; val: 50 | S9 | apache-2.0 | [out_of_scope] (không thuộc 30 lớp) |
| barberry | 450 | train: 400; val: 50 | S9 | apache-2.0 | [out_of_scope] (không thuộc 30 lớp) |
| betel_nut | 450 | train: 400; val: 50 | S9 | apache-2.0 | [out_of_scope] (không thuộc 30 lớp) |
| bitter_gourd | 450 | train: 400; val: 50 | S9 | apache-2.0 | 13: khổ qua [chac_chan] |
| black_berry | 450 | train: 400; val: 50 | S9 | apache-2.0 | [out_of_scope] (không thuộc 30 lớp) |
| black_mullberry | 450 | train: 400; val: 50 | S9 | apache-2.0 | [out_of_scope] (không thuộc 30 lớp) |
| brazil_nut | 450 | train: 400; val: 50 | S9 | apache-2.0 | [out_of_scope] (không thuộc 30 lớp) |
| camu_camu | 450 | train: 400; val: 50 | S9 | apache-2.0 | [out_of_scope] (không thuộc 30 lớp) |
| cashew | 450 | train: 400; val: 50 | S9 | apache-2.0 | [out_of_scope] (không thuộc 30 lớp) |
| cempedak | 450 | train: 400; val: 50 | S9 | apache-2.0 | [out_of_scope] (không thuộc 30 lớp) |
| chenet | 450 | train: 400; val: 50 | S9 | apache-2.0 | [out_of_scope] (không thuộc 30 lớp) |
| cherimoya | 450 | train: 400; val: 50 | S9 | apache-2.0 | [out_of_scope] (không thuộc 30 lớp) |
| chico | 450 | train: 400; val: 50 | S9 | apache-2.0 | [out_of_scope] (không thuộc 30 lớp) |
| chokeberry | 450 | train: 400; val: 50 | S9 | apache-2.0 | [out_of_scope] (không thuộc 30 lớp) |
| cluster_fig | 450 | train: 400; val: 50 | S9 | apache-2.0 | [out_of_scope] (không thuộc 30 lớp) |
| coconut | 450 | train: 400; val: 50 | S9 | apache-2.0 | [out_of_scope] (không thuộc 30 lớp) |
| corn_kernel | 450 | train: 400; val: 50 | S9 | apache-2.0 | [out_of_scope] (hạt ngô) |
| cranberry | 450 | train: 400; val: 50 | S9 | apache-2.0 | [out_of_scope] (không thuộc 30 lớp) |
| cupuacu | 450 | train: 400; val: 50 | S9 | apache-2.0 | [out_of_scope] (không thuộc 30 lớp) |
| custard_apple | 450 | train: 400; val: 50 | S9 | apache-2.0 | [out_of_scope] (không thuộc 30 lớp) |
| damson | 450 | train: 400; val: 50 | S9 | apache-2.0 | [out_of_scope] (không thuộc 30 lớp) |
| dewberry | 450 | train: 400; val: 50 | S9 | apache-2.0 | [out_of_scope] (không thuộc 30 lớp) |
| dragonfruit | 450 | train: 400; val: 50 | S9 | apache-2.0 | 22: thanh long [chac_chan] |
| durian | 450 | train: 400; val: 50 | S9 | apache-2.0 | 28: sầu riêng [chac_chan] |
| eggplant | 450 | train: 400; val: 50 | S9 | apache-2.0 | 11: cà tím [chac_chan] |
| elderberry | 450 | train: 400; val: 50 | S9 | apache-2.0 | [out_of_scope] (không thuộc 30 lớp) |
| emblic | 450 | train: 400; val: 50 | S9 | apache-2.0 | [out_of_scope] (không thuộc 30 lớp) |
| feijoa | 450 | train: 400; val: 50 | S9 | apache-2.0 | [out_of_scope] (không thuộc 30 lớp) |
| fig | 450 | train: 400; val: 50 | S9 | apache-2.0 | [out_of_scope] (không thuộc 30 lớp) |
| finger_lime | 450 | train: 400; val: 50 | S9 | apache-2.0 | [out_of_scope] (không thuộc 30 lớp) |
| gooseberry | 450 | train: 400; val: 50 | S9 | apache-2.0 | [out_of_scope] (không thuộc 30 lớp) |
| goumi | 450 | train: 400; val: 50 | S9 | apache-2.0 | [out_of_scope] (không thuộc 30 lớp) |
| grape | 450 | train: 400; val: 50 | S9 | apache-2.0 | [out_of_scope] (không thuộc 30 lớp) |
| grapefruit | 450 | train: 400; val: 50 | S9 | apache-2.0 | [out_of_scope] (bưởi chùm) |
| greengage | 450 | train: 400; val: 50 | S9 | apache-2.0 | [out_of_scope] (không thuộc 30 lớp) |
| grenadilla | 450 | train: 400; val: 50 | S9 | apache-2.0 | [out_of_scope] (không thuộc 30 lớp) |
| guava | 450 | train: 400; val: 50 | S9 | apache-2.0 | 25: ổi [chac_chan] |
| hard_kiwi | 450 | train: 400; val: 50 | S9 | apache-2.0 | [out_of_scope] (không thuộc 30 lớp) |
| hawthorn | 450 | train: 400; val: 50 | S9 | apache-2.0 | [out_of_scope] (không thuộc 30 lớp) |
| hog_plum | 450 | train: 400; val: 50 | S9 | apache-2.0 | [out_of_scope] (không thuộc 30 lớp) |
| horned_melon | 450 | train: 400; val: 50 | S9 | apache-2.0 | [out_of_scope] (không thuộc 30 lớp) |
| indian_strawberry | 450 | train: 400; val: 50 | S9 | apache-2.0 | [out_of_scope] (không thuộc 30 lớp) |
| jaboticaba | 450 | train: 400; val: 50 | S9 | apache-2.0 | [out_of_scope] (không thuộc 30 lớp) |
| jackfruit | 450 | train: 400; val: 50 | S9 | apache-2.0 | 27: mít [chac_chan] |
| jalapeno | 450 | train: 400; val: 50 | S9 | apache-2.0 | 12: ớt [chac_chan] |
| jamaica_cherry | 450 | train: 400; val: 50 | S9 | apache-2.0 | [out_of_scope] (không thuộc 30 lớp) |
| jambul | 450 | train: 400; val: 50 | S9 | apache-2.0 | [out_of_scope] (không thuộc 30 lớp) |
| jocote | 450 | train: 400; val: 50 | S9 | apache-2.0 | [out_of_scope] (không thuộc 30 lớp) |
| jujube | 450 | train: 400; val: 50 | S9 | apache-2.0 | [out_of_scope] (không thuộc 30 lớp) |
| kaffir_lime | 450 | train: 400; val: 50 | S9 | apache-2.0 | [out_of_scope] (không thuộc 30 lớp) |
| kumquat | 450 | train: 400; val: 50 | S9 | apache-2.0 | [out_of_scope] (không thuộc 30 lớp) |
| lablab | 450 | train: 400; val: 50 | S9 | apache-2.0 | [out_of_scope] (không thuộc 30 lớp) |
| langsat | 450 | train: 400; val: 50 | S9 | apache-2.0 | [out_of_scope] (không thuộc 30 lớp) |
| longan | 450 | train: 400; val: 50 | S9 | apache-2.0 | 29: nhãn [chac_chan] |
| mabolo | 450 | train: 400; val: 50 | S9 | apache-2.0 | [out_of_scope] (không thuộc 30 lớp) |
| malay_apple | 450 | train: 400; val: 50 | S9 | apache-2.0 | [out_of_scope] (không thuộc 30 lớp) |
| mandarine | 450 | train: 400; val: 50 | S9 | apache-2.0 | [out_of_scope] (không thuộc 30 lớp) |
| mango | 450 | train: 400; val: 50 | S9 | apache-2.0 | 20: xoài [chac_chan] |
| mangosteen | 450 | train: 400; val: 50 | S9 | apache-2.0 | [out_of_scope] (măng cụt - không phải xoài) |
| medlar | 450 | train: 400; val: 50 | S9 | apache-2.0 | [out_of_scope] (không thuộc 30 lớp) |
| mock_strawberry | 450 | train: 400; val: 50 | S9 | apache-2.0 | [out_of_scope] (không thuộc 30 lớp) |
| morinda | 450 | train: 400; val: 50 | S9 | apache-2.0 | [out_of_scope] (không thuộc 30 lớp) |
| mountain_soursop | 450 | train: 400; val: 50 | S9 | apache-2.0 | [out_of_scope] (không thuộc 30 lớp) |
| oil_palm | 450 | train: 400; val: 50 | S9 | apache-2.0 | [out_of_scope] (không thuộc 30 lớp) |
| olive | 450 | train: 400; val: 50 | S9 | apache-2.0 | [out_of_scope] (không thuộc 30 lớp) |
| otaheite_apple | 450 | train: 400; val: 50 | S9 | apache-2.0 | [out_of_scope] (không thuộc 30 lớp) |
| papaya | 450 | train: 400; val: 50 | S9 | apache-2.0 | 24: đu đủ [chac_chan] |
| passion_fruit | 450 | train: 400; val: 50 | S9 | apache-2.0 | [out_of_scope] (không thuộc 30 lớp) |
| pawpaw | 450 | train: 400; val: 50 | S9 | apache-2.0 | [out_of_scope] (không thuộc 30 lớp) |
| pea | 450 | train: 400; val: 50 | S9 | apache-2.0 | [out_of_scope] (không thuộc 30 lớp) |
| pineapple | 450 | train: 400; val: 50 | S9 | apache-2.0 | 23: dứa [chac_chan] |
| plumcot | 450 | train: 400; val: 50 | S9 | apache-2.0 | [out_of_scope] (không thuộc 30 lớp) |
| pomegranate | 450 | train: 400; val: 50 | S9 | apache-2.0 | [out_of_scope] (không thuộc 30 lớp) |
| prikly_pear | 450 | train: 400; val: 50 | S9 | apache-2.0 | [out_of_scope] (không thuộc 30 lớp) |
| quince | 450 | train: 400; val: 50 | S9 | apache-2.0 | [out_of_scope] (không thuộc 30 lớp) |
| rambutan | 450 | train: 400; val: 50 | S9 | apache-2.0 | 26: chôm chôm [chac_chan] |
| raspberry | 450 | train: 400; val: 50 | S9 | apache-2.0 | [out_of_scope] (không thuộc 30 lớp) |
| redcurrant | 450 | train: 400; val: 50 | S9 | apache-2.0 | [out_of_scope] (không thuộc 30 lớp) |
| rose_hip | 450 | train: 400; val: 50 | S9 | apache-2.0 | [out_of_scope] (không thuộc 30 lớp) |
| rose_leaf_bramble | 450 | train: 400; val: 50 | S9 | apache-2.0 | [out_of_scope] (không thuộc 30 lớp) |
| salak | 450 | train: 400; val: 50 | S9 | apache-2.0 | [out_of_scope] (không thuộc 30 lớp) |
| santol | 450 | train: 400; val: 50 | S9 | apache-2.0 | [out_of_scope] (không thuộc 30 lớp) |
| sapodilla | 450 | train: 400; val: 50 | S9 | apache-2.0 | [out_of_scope] (không thuộc 30 lớp) |
| sea_buckthorn | 450 | train: 400; val: 50 | S9 | apache-2.0 | [out_of_scope] (không thuộc 30 lớp) |
| strawberry_guava | 450 | train: 400; val: 50 | S9 | apache-2.0 | [out_of_scope] (ổi dâu - không thuộc ổi) |
| sugar_apple | 450 | train: 400; val: 50 | S9 | apache-2.0 | [out_of_scope] (không thuộc 30 lớp) |
| taxus_baccata | 450 | train: 400; val: 50 | S9 | apache-2.0 | [out_of_scope] (không thuộc 30 lớp) |
| ugli_fruit | 450 | train: 400; val: 50 | S9 | apache-2.0 | [out_of_scope] (không thuộc 30 lớp) |
| white_currant | 450 | train: 400; val: 50 | S9 | apache-2.0 | [out_of_scope] (không thuộc 30 lớp) |
| yali_pear | 450 | train: 400; val: 50 | S9 | apache-2.0 | [out_of_scope] (không thuộc 30 lớp) |
| yellow_plum | 450 | train: 400; val: 50 | S9 | apache-2.0 | [out_of_scope] (không thuộc 30 lớp) |

## S4 misrakahmed/vegetable-image-dataset

Giấy phép: CC-BY-SA-4.0. Số lớp: 15. Ảnh: 21000. File khác: 0.

| Tên lớp gốc | Số ảnh | Phân bố theo thư mục cha | Bộ | Giấy phép | Nhãn |
|---|---|---|---|---|---|
| Bean | 1400 | Vegetable Images/test: 200; Vegetable Images/train: 1000; Vegetable Images/validation: 200 | S4 | CC-BY-SA-4.0 | [out_of_scope] (không thuộc 30 lớp) |
| Bitter_Gourd | 1400 | Vegetable Images/test: 200; Vegetable Images/train: 1000; Vegetable Images/validation: 200 | S4 | CC-BY-SA-4.0 | 13: khổ qua [chac_chan] |
| Bottle_Gourd | 1400 | Vegetable Images/test: 200; Vegetable Images/train: 1000; Vegetable Images/validation: 200 | S4 | CC-BY-SA-4.0 | 14: bầu [chac_chan] |
| Brinjal | 1400 | Vegetable Images/test: 200; Vegetable Images/train: 1000; Vegetable Images/validation: 200 | S4 | CC-BY-SA-4.0 | 11: cà tím [chac_chan] |
| Broccoli | 1400 | Vegetable Images/test: 200; Vegetable Images/train: 1000; Vegetable Images/validation: 200 | S4 | CC-BY-SA-4.0 | 9: bông cải xanh [chac_chan] |
| Cabbage | 1400 | Vegetable Images/test: 200; Vegetable Images/train: 1000; Vegetable Images/validation: 200 | S4 | CC-BY-SA-4.0 | 8: bắp cải [chac_chan] |
| Capsicum | 1400 | Vegetable Images/test: 200; Vegetable Images/train: 1000; Vegetable Images/validation: 200 | S4 | CC-BY-SA-4.0 | [out_of_scope] (ớt chuông) |
| Carrot | 1400 | Vegetable Images/test: 200; Vegetable Images/train: 1000; Vegetable Images/validation: 200 | S4 | CC-BY-SA-4.0 | 2: cà rốt [chac_chan] |
| Cauliflower | 1400 | Vegetable Images/test: 200; Vegetable Images/train: 1000; Vegetable Images/validation: 200 | S4 | CC-BY-SA-4.0 | 10: súp lơ [chac_chan] |
| Cucumber | 1400 | Vegetable Images/test: 200; Vegetable Images/train: 1000; Vegetable Images/validation: 200 | S4 | CC-BY-SA-4.0 | 6: dưa leo [chac_chan] |
| Papaya | 1400 | Vegetable Images/test: 200; Vegetable Images/train: 1000; Vegetable Images/validation: 200 | S4 | CC-BY-SA-4.0 | 24: đu đủ [chac_chan] |
| Potato | 1400 | Vegetable Images/test: 200; Vegetable Images/train: 1000; Vegetable Images/validation: 200 | S4 | CC-BY-SA-4.0 | 3: khoai tây [chac_chan] |
| Pumpkin | 1400 | Vegetable Images/test: 200; Vegetable Images/train: 1000; Vegetable Images/validation: 200 | S4 | CC-BY-SA-4.0 | 7: bí đỏ [chac_chan] |
| Radish | 1400 | Vegetable Images/test: 200; Vegetable Images/train: 1000; Vegetable Images/validation: 200 | S4 | CC-BY-SA-4.0 | 15: củ cải trắng [chac_chan] |
| Tomato | 1400 | Vegetable Images/test: 200; Vegetable Images/train: 1000; Vegetable Images/validation: 200 | S4 | CC-BY-SA-4.0 | 1: cà chua [chac_chan] |

## S12 muhriddinmuxiddinov/fruits-and-vegetables-dataset

Giấy phép: CC0-1.0. Số lớp: 20. Ảnh: 12000. File khác: 0.

| Tên lớp gốc | Số ảnh | Phân bố theo thư mục cha | Bộ | Giấy phép | Nhãn |
|---|---|---|---|---|---|
| FreshApple | 612 | Fruits_Vegetables_Dataset(12000)/Fruits: 612 | S12 | CC0-1.0 | [out_of_scope] (không thuộc 30 lớp) |
| FreshBanana | 624 | Fruits_Vegetables_Dataset(12000)/Fruits: 624 | S12 | CC0-1.0 | 18: chuối [chac_chan] |
| FreshBellpepper | 611 | Fruits_Vegetables_Dataset(12000)/Vegetables: 611 | S12 | CC0-1.0 | [out_of_scope] (ớt chuông) |
| FreshCarrot | 620 | Fruits_Vegetables_Dataset(12000)/Vegetables: 620 | S12 | CC0-1.0 | 2: cà rốt [chac_chan] |
| FreshCucumber | 608 | Fruits_Vegetables_Dataset(12000)/Vegetables: 608 | S12 | CC0-1.0 | 6: dưa leo [chac_chan] |
| FreshMango | 605 | Fruits_Vegetables_Dataset(12000)/Fruits: 605 | S12 | CC0-1.0 | 20: xoài [chac_chan] |
| FreshOrange | 609 | Fruits_Vegetables_Dataset(12000)/Fruits: 609 | S12 | CC0-1.0 | 19: cam [chac_chan] |
| FreshPotato | 615 | Fruits_Vegetables_Dataset(12000)/Vegetables: 615 | S12 | CC0-1.0 | 3: khoai tây [chac_chan] |
| FreshStrawberry | 603 | Fruits_Vegetables_Dataset(12000)/Fruits: 603 | S12 | CC0-1.0 | [out_of_scope] (không thuộc 30 lớp) |
| FreshTomato | 604 | Fruits_Vegetables_Dataset(12000)/Vegetables: 604 | S12 | CC0-1.0 | 1: cà chua [chac_chan] |
| RottenApple | 588 | Fruits_Vegetables_Dataset(12000)/Fruits: 588 | S12 | CC0-1.0 | [out_of_scope] (ảnh thối - loại) |
| RottenBanana | 576 | Fruits_Vegetables_Dataset(12000)/Fruits: 576 | S12 | CC0-1.0 | [out_of_scope] (ảnh thối - loại) |
| RottenBellpepper | 591 | Fruits_Vegetables_Dataset(12000)/Vegetables: 591 | S12 | CC0-1.0 | [out_of_scope] (ảnh thối - loại) |
| RottenCarrot | 580 | Fruits_Vegetables_Dataset(12000)/Vegetables: 580 | S12 | CC0-1.0 | [out_of_scope] (ảnh thối - loại) |
| RottenCucumber | 593 | Fruits_Vegetables_Dataset(12000)/Vegetables: 593 | S12 | CC0-1.0 | [out_of_scope] (ảnh thối - loại) |
| RottenMango | 593 | Fruits_Vegetables_Dataset(12000)/Fruits: 593 | S12 | CC0-1.0 | [out_of_scope] (ảnh thối - loại) |
| RottenOrange | 591 | Fruits_Vegetables_Dataset(12000)/Fruits: 591 | S12 | CC0-1.0 | [out_of_scope] (ảnh thối - loại) |
| RottenPotato | 585 | Fruits_Vegetables_Dataset(12000)/Vegetables: 585 | S12 | CC0-1.0 | [out_of_scope] (ảnh thối - loại) |
| RottenStrawberry | 596 | Fruits_Vegetables_Dataset(12000)/Fruits: 596 | S12 | CC0-1.0 | [out_of_scope] (ảnh thối - loại) |
| RottenTomato | 596 | Fruits_Vegetables_Dataset(12000)/Vegetables: 596 | S12 | CC0-1.0 | [out_of_scope] (ảnh thối - loại) |

## Toàn bộ tên lớp của jingyazhang97/native-southeast-asian-produce-22-classes-v2 (22 lớp)

1. Basil — 245 ảnh
2. CavendishBanana — 237 ảnh
3. Cucumber — 248 ảnh
4. GoldenMango — 264 ảnh
5. GreenMango — 248 ảnh
6. Guava — 262 ảnh
7. JavaApple — 262 ảnh
8. LadyFingerBanana — 294 ảnh
9. Lemongrass — 292 ảnh
10. Longan — 293 ảnh
11. LongBean — 240 ảnh
12. Lychee — 276 ảnh
13. Mangosteen — 265 ảnh
14. PeaEggplant — 292 ảnh
15. PisangTanduk — 272 ảnh
16. Rambutan — 257 ảnh
17. RedChiliPepper — 230 ảnh
18. Salak — 277 ảnh
19. Shallots — 267 ảnh
20. ThaiEggplant — 234 ảnh
21. Tomato — 257 ảnh
22. WaterSpinach — 251 ảnh
