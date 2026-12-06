# Ảnh loss cao trên val (soát nhãn)

Run: baseline-mnv3, checkpoint epoch 8. 30 ảnh loss cao nhất mỗi lớp. Chỉ để soát nhãn sai — KHÔNG tự xóa hay đổi nhãn. Đặc biệt chú ý S9.

## 1 cà chua (n_val=436, S9 trong top: 0)

| # | image_id | bộ | đường dẫn | nhãn | dự đoán | p(nhãn) | loss |
|---|---|---|---|---|---|---|---|
| 1 | S12-004246 | S12 | data/raw/kaggle/muhriddinmuxiddinov__fruits-and-vegetables-dataset/Fruits_Vegetables_Dataset(12000)/Vegetables/FreshTomato/freshTomato (81).jpg | cà chua | cà chua | 0.729 | 0.316 |
| 2 | S7-000309 | S7 | data/raw/kaggle/jingyazhang97__native-southeast-asian-produce-22-classes-v2/test/test/Tomato/Tomato_07_bag_wetmart.jpg | cà chua | cà chua | 0.739 | 0.302 |
| 3 | S4-015494 | S4 | data/raw/kaggle/misrakahmed__vegetable-image-dataset/Vegetable Images/train/Tomato/0894.jpg | cà chua | cà chua | 0.744 | 0.296 |
| 4 | S7-003335 | S7 | data/raw/kaggle/jingyazhang97__native-southeast-asian-produce-22-classes-v2/val/val/Tomato/c5b90b8b3da846daa462dfc44db96bc6.jpg | cà chua | cà chua | 0.793 | 0.232 |
| 5 | S4-014819 | S4 | data/raw/kaggle/misrakahmed__vegetable-image-dataset/Vegetable Images/train/Tomato/0219.jpg | cà chua | cà chua | 0.922 | 0.081 |
| 6 | S4-014989 | S4 | data/raw/kaggle/misrakahmed__vegetable-image-dataset/Vegetable Images/train/Tomato/0389.jpg | cà chua | cà chua | 0.934 | 0.069 |
| 7 | S7-002426 | S7 | data/raw/kaggle/jingyazhang97__native-southeast-asian-produce-22-classes-v2/train/train/Tomato/13e5109472bb4844948ae0d035ac9792.jpg | cà chua | cà chua | 0.971 | 0.029 |
| 8 | S4-015461 | S4 | data/raw/kaggle/misrakahmed__vegetable-image-dataset/Vegetable Images/train/Tomato/0861.jpg | cà chua | cà chua | 0.974 | 0.027 |
| 9 | S7-002584 | S7 | data/raw/kaggle/jingyazhang97__native-southeast-asian-produce-22-classes-v2/train/train/Tomato/f128dc6440a448989b6e649c8279b487.jpg | cà chua | cà chua | 0.981 | 0.019 |
| 10 | S12-003682 | S12 | data/raw/kaggle/muhriddinmuxiddinov__fruits-and-vegetables-dataset/Fruits_Vegetables_Dataset(12000)/Vegetables/FreshTomato/freshTomato (1).jpeg | cà chua | cà chua | 0.982 | 0.018 |
| 11 | S6-018903 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Tomato/Tomato25.jpg | cà chua | cà chua | 0.983 | 0.017 |
| 12 | S4-015239 | S4 | data/raw/kaggle/misrakahmed__vegetable-image-dataset/Vegetable Images/train/Tomato/0639.jpg | cà chua | cà chua | 0.993 | 0.007 |
| 13 | S12-003935 | S12 | data/raw/kaggle/muhriddinmuxiddinov__fruits-and-vegetables-dataset/Fruits_Vegetables_Dataset(12000)/Vegetables/FreshTomato/freshTomato (212).jpg | cà chua | cà chua | 0.995 | 0.005 |
| 14 | S12-003771 | S12 | data/raw/kaggle/muhriddinmuxiddinov__fruits-and-vegetables-dataset/Fruits_Vegetables_Dataset(12000)/Vegetables/FreshTomato/freshTomato (139).jpg | cà chua | cà chua | 0.998 | 0.002 |
| 15 | S7-002507 | S7 | data/raw/kaggle/jingyazhang97__native-southeast-asian-produce-22-classes-v2/train/train/Tomato/7a62826ec6a446b2b0b8be4ada483290.jpg | cà chua | cà chua | 0.998 | 0.002 |
| 16 | S7-002555 | S7 | data/raw/kaggle/jingyazhang97__native-southeast-asian-produce-22-classes-v2/train/train/Tomato/cf328d66278b45679f7726ef998c2cfa.jpg | cà chua | cà chua | 0.999 | 0.001 |
| 17 | S4-015546 | S4 | data/raw/kaggle/misrakahmed__vegetable-image-dataset/Vegetable Images/train/Tomato/0946.jpg | cà chua | cà chua | 0.999 | 0.001 |
| 18 | S12-003769 | S12 | data/raw/kaggle/muhriddinmuxiddinov__fruits-and-vegetables-dataset/Fruits_Vegetables_Dataset(12000)/Vegetables/FreshTomato/freshTomato (138).jpg | cà chua | cà chua | 0.999 | 0.001 |
| 19 | S7-000331 | S7 | data/raw/kaggle/jingyazhang97__native-southeast-asian-produce-22-classes-v2/test/test/Tomato/Tomato_29_bag_wetmart.jpg | cà chua | cà chua | 0.999 | 0.001 |
| 20 | S4-002555 | S4 | data/raw/kaggle/misrakahmed__vegetable-image-dataset/Vegetable Images/test/Tomato/1155.jpg | cà chua | cà chua | 0.999 | 0.001 |
| 21 | S7-002595 | S7 | data/raw/kaggle/jingyazhang97__native-southeast-asian-produce-22-classes-v2/train/train/Tomato/fd34d5ddde0d40fc88a631e34f882f17.jpg | cà chua | cà chua | 0.999 | 0.001 |
| 22 | S4-018102 | S4 | data/raw/kaggle/misrakahmed__vegetable-image-dataset/Vegetable Images/validation/Tomato/1302.jpg | cà chua | cà chua | 0.999 | 0.001 |
| 23 | S12-003864 | S12 | data/raw/kaggle/muhriddinmuxiddinov__fruits-and-vegetables-dataset/Fruits_Vegetables_Dataset(12000)/Vegetables/FreshTomato/freshTomato (180).png | cà chua | cà chua | 0.999 | 0.001 |
| 24 | S7-002517 | S7 | data/raw/kaggle/jingyazhang97__native-southeast-asian-produce-22-classes-v2/train/train/Tomato/8363d8c1a8074d9fa7c1d7594de99d0c.jpg | cà chua | cà chua | 0.999 | 0.001 |
| 25 | S12-003955 | S12 | data/raw/kaggle/muhriddinmuxiddinov__fruits-and-vegetables-dataset/Fruits_Vegetables_Dataset(12000)/Vegetables/FreshTomato/freshTomato (221).jpg | cà chua | cà chua | 1.000 | 0.000 |
| 26 | S7-002480 | S7 | data/raw/kaggle/jingyazhang97__native-southeast-asian-produce-22-classes-v2/train/train/Tomato/5795421b97254870a8b860751b1f7ddd.jpg | cà chua | cà chua | 1.000 | 0.000 |
| 27 | S12-003853 | S12 | data/raw/kaggle/muhriddinmuxiddinov__fruits-and-vegetables-dataset/Fruits_Vegetables_Dataset(12000)/Vegetables/FreshTomato/freshTomato (176).jpg | cà chua | cà chua | 1.000 | 0.000 |
| 28 | S4-015598 | S4 | data/raw/kaggle/misrakahmed__vegetable-image-dataset/Vegetable Images/train/Tomato/0998.jpg | cà chua | cà chua | 1.000 | 0.000 |
| 29 | S4-015108 | S4 | data/raw/kaggle/misrakahmed__vegetable-image-dataset/Vegetable Images/train/Tomato/0508.jpg | cà chua | cà chua | 1.000 | 0.000 |
| 30 | S4-002424 | S4 | data/raw/kaggle/misrakahmed__vegetable-image-dataset/Vegetable Images/test/Tomato/1024.jpg | cà chua | cà chua | 1.000 | 0.000 |

## 2 cà rốt (n_val=240, S9 trong top: 0)

| # | image_id | bộ | đường dẫn | nhãn | dự đoán | p(nhãn) | loss |
|---|---|---|---|---|---|---|---|
| 1 | S6-005474 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Carrot/Carrot467.jpg | cà rốt | khoai lang | 0.027 | 3.596 |
| 2 | S6-005403 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Carrot/Carrot402.jpg | cà rốt | súp lơ | 0.144 | 1.935 |
| 3 | S6-005282 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Carrot/Carrot294.jpg | cà rốt | dưa leo | 0.264 | 1.331 |
| 4 | S6-005576 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Carrot/Carrot559.jpg | cà rốt | cà rốt | 0.533 | 0.629 |
| 5 | S6-005316 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Carrot/Carrot324.jpg | cà rốt | cà rốt | 0.567 | 0.568 |
| 6 | S6-005462 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Carrot/Carrot456.jpg | cà rốt | cà rốt | 0.903 | 0.102 |
| 7 | S6-005517 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Carrot/Carrot505.jpg | cà rốt | cà rốt | 0.913 | 0.091 |
| 8 | S6-005519 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Carrot/Carrot507.jpg | cà rốt | cà rốt | 0.920 | 0.084 |
| 9 | S6-005083 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Carrot/Carrot113.jpg | cà rốt | cà rốt | 0.921 | 0.082 |
| 10 | S6-005635 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Carrot/Carrot88.jpg | cà rốt | cà rốt | 0.942 | 0.060 |
| 11 | S6-005486 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Carrot/Carrot478.jpg | cà rốt | cà rốt | 0.952 | 0.049 |
| 12 | S6-005480 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Carrot/Carrot472.jpg | cà rốt | cà rốt | 0.962 | 0.039 |
| 13 | S6-005284 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Carrot/Carrot296.jpg | cà rốt | cà rốt | 0.990 | 0.010 |
| 14 | S6-005512 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Carrot/Carrot500.jpg | cà rốt | cà rốt | 0.994 | 0.006 |
| 15 | S6-005524 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Carrot/Carrot511.jpg | cà rốt | cà rốt | 0.994 | 0.006 |
| 16 | S6-005482 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Carrot/Carrot474.jpg | cà rốt | cà rốt | 0.995 | 0.005 |
| 17 | S6-005431 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Carrot/Carrot428.jpg | cà rốt | cà rốt | 0.995 | 0.005 |
| 18 | S6-005578 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Carrot/Carrot560.jpg | cà rốt | cà rốt | 0.997 | 0.003 |
| 19 | S6-005302 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Carrot/Carrot311.jpg | cà rốt | cà rốt | 0.997 | 0.003 |
| 20 | S6-005129 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Carrot/Carrot155.jpg | cà rốt | cà rốt | 0.998 | 0.002 |
| 21 | S6-005583 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Carrot/Carrot565.jpg | cà rốt | cà rốt | 0.998 | 0.002 |
| 22 | S12-002347 | S12 | data/raw/kaggle/muhriddinmuxiddinov__fruits-and-vegetables-dataset/Fruits_Vegetables_Dataset(12000)/Vegetables/FreshCarrot/freshCarrot (547).jpg | cà rốt | cà rốt | 0.998 | 0.002 |
| 23 | S6-005082 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Carrot/Carrot112.jpg | cà rốt | cà rốt | 0.999 | 0.001 |
| 24 | S6-005206 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Carrot/Carrot225.jpg | cà rốt | cà rốt | 0.999 | 0.001 |
| 25 | S6-005076 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Carrot/Carrot107.jpg | cà rốt | cà rốt | 0.999 | 0.001 |
| 26 | S6-005296 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Carrot/Carrot306.jpg | cà rốt | cà rốt | 1.000 | 0.000 |
| 27 | S6-005473 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Carrot/Carrot466.jpg | cà rốt | cà rốt | 1.000 | 0.000 |
| 28 | S6-005294 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Carrot/Carrot304.jpg | cà rốt | cà rốt | 1.000 | 0.000 |
| 29 | S6-005319 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Carrot/Carrot327.jpg | cà rốt | cà rốt | 1.000 | 0.000 |
| 30 | S4-008411 | S4 | data/raw/kaggle/misrakahmed__vegetable-image-dataset/Vegetable Images/train/Carrot/0811.jpg | cà rốt | cà rốt | 1.000 | 0.000 |

## 3 khoai tây (n_val=256, S9 trong top: 0)

| # | image_id | bộ | đường dẫn | nhãn | dự đoán | p(nhãn) | loss |
|---|---|---|---|---|---|---|---|
| 1 | S6-001073 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/test/Potato/Potato54.jpg | khoai tây | khoai lang | 0.000 | 10.853 |
| 2 | S6-014986 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Potato/Potato21.jpg | khoai tây | khoai lang | 0.007 | 4.936 |
| 3 | S12-003093 | S12 | data/raw/kaggle/muhriddinmuxiddinov__fruits-and-vegetables-dataset/Fruits_Vegetables_Dataset(12000)/Vegetables/FreshPotato/freshPotato (12).jpg | khoai tây | xoài | 0.477 | 0.741 |
| 4 | S12-003659 | S12 | data/raw/kaggle/muhriddinmuxiddinov__fruits-and-vegetables-dataset/Fruits_Vegetables_Dataset(12000)/Vegetables/FreshPotato/freshPotato (8).jpg | khoai tây | khoai tây | 0.537 | 0.622 |
| 5 | S12-003182 | S12 | data/raw/kaggle/muhriddinmuxiddinov__fruits-and-vegetables-dataset/Fruits_Vegetables_Dataset(12000)/Vegetables/FreshPotato/freshPotato (2).png | khoai tây | khoai tây | 0.587 | 0.533 |
| 6 | S6-014987 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Potato/Potato22.jpg | khoai tây | khoai tây | 0.912 | 0.092 |
| 7 | S12-003068 | S12 | data/raw/kaggle/muhriddinmuxiddinov__fruits-and-vegetables-dataset/Fruits_Vegetables_Dataset(12000)/Vegetables/FreshPotato/freshPotato (1).jpg | khoai tây | khoai tây | 0.961 | 0.040 |
| 8 | S6-014990 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Potato/Potato25.jpg | khoai tây | khoai tây | 0.963 | 0.037 |
| 9 | S12-003617 | S12 | data/raw/kaggle/muhriddinmuxiddinov__fruits-and-vegetables-dataset/Fruits_Vegetables_Dataset(12000)/Vegetables/FreshPotato/freshPotato (589).jpg | khoai tây | khoai tây | 0.994 | 0.006 |
| 10 | S12-003631 | S12 | data/raw/kaggle/muhriddinmuxiddinov__fruits-and-vegetables-dataset/Fruits_Vegetables_Dataset(12000)/Vegetables/FreshPotato/freshPotato (60).jpg | khoai tây | khoai tây | 0.995 | 0.005 |
| 11 | S4-012273 | S4 | data/raw/kaggle/misrakahmed__vegetable-image-dataset/Vegetable Images/train/Potato/0673.jpg | khoai tây | khoai tây | 0.996 | 0.004 |
| 12 | S12-003294 | S12 | data/raw/kaggle/muhriddinmuxiddinov__fruits-and-vegetables-dataset/Fruits_Vegetables_Dataset(12000)/Vegetables/FreshPotato/freshPotato (3).jpg | khoai tây | khoai tây | 0.998 | 0.002 |
| 13 | S12-003146 | S12 | data/raw/kaggle/muhriddinmuxiddinov__fruits-and-vegetables-dataset/Fruits_Vegetables_Dataset(12000)/Vegetables/FreshPotato/freshPotato (168).jpg | khoai tây | khoai tây | 0.999 | 0.001 |
| 14 | S12-003636 | S12 | data/raw/kaggle/muhriddinmuxiddinov__fruits-and-vegetables-dataset/Fruits_Vegetables_Dataset(12000)/Vegetables/FreshPotato/freshPotato (604).jpg | khoai tây | khoai tây | 0.999 | 0.001 |
| 15 | S12-003589 | S12 | data/raw/kaggle/muhriddinmuxiddinov__fruits-and-vegetables-dataset/Fruits_Vegetables_Dataset(12000)/Vegetables/FreshPotato/freshPotato (562).jpg | khoai tây | khoai tây | 0.999 | 0.001 |
| 16 | S12-003408 | S12 | data/raw/kaggle/muhriddinmuxiddinov__fruits-and-vegetables-dataset/Fruits_Vegetables_Dataset(12000)/Vegetables/FreshPotato/freshPotato (40).jpg | khoai tây | khoai tây | 1.000 | 0.000 |
| 17 | S4-017583 | S4 | data/raw/kaggle/misrakahmed__vegetable-image-dataset/Vegetable Images/validation/Potato/1381.jpg | khoai tây | khoai tây | 1.000 | 0.000 |
| 18 | S12-003071 | S12 | data/raw/kaggle/muhriddinmuxiddinov__fruits-and-vegetables-dataset/Fruits_Vegetables_Dataset(12000)/Vegetables/FreshPotato/freshPotato (10).jpg | khoai tây | khoai tây | 1.000 | 0.000 |
| 19 | S12-003610 | S12 | data/raw/kaggle/muhriddinmuxiddinov__fruits-and-vegetables-dataset/Fruits_Vegetables_Dataset(12000)/Vegetables/FreshPotato/freshPotato (582).jpg | khoai tây | khoai tây | 1.000 | 0.000 |
| 20 | S12-003170 | S12 | data/raw/kaggle/muhriddinmuxiddinov__fruits-and-vegetables-dataset/Fruits_Vegetables_Dataset(12000)/Vegetables/FreshPotato/freshPotato (19).jpg | khoai tây | khoai tây | 1.000 | 0.000 |
| 21 | S12-003353 | S12 | data/raw/kaggle/muhriddinmuxiddinov__fruits-and-vegetables-dataset/Fruits_Vegetables_Dataset(12000)/Vegetables/FreshPotato/freshPotato (351).jpg | khoai tây | khoai tây | 1.000 | 0.000 |
| 22 | S12-003295 | S12 | data/raw/kaggle/muhriddinmuxiddinov__fruits-and-vegetables-dataset/Fruits_Vegetables_Dataset(12000)/Vegetables/FreshPotato/freshPotato (3).png | khoai tây | khoai tây | 1.000 | 0.000 |
| 23 | S4-012051 | S4 | data/raw/kaggle/misrakahmed__vegetable-image-dataset/Vegetable Images/train/Potato/0451.jpg | khoai tây | khoai tây | 1.000 | 0.000 |
| 24 | S12-003588 | S12 | data/raw/kaggle/muhriddinmuxiddinov__fruits-and-vegetables-dataset/Fruits_Vegetables_Dataset(12000)/Vegetables/FreshPotato/freshPotato (561).jpg | khoai tây | khoai tây | 1.000 | 0.000 |
| 25 | S4-012117 | S4 | data/raw/kaggle/misrakahmed__vegetable-image-dataset/Vegetable Images/train/Potato/0517.jpg | khoai tây | khoai tây | 1.000 | 0.000 |
| 26 | S4-012292 | S4 | data/raw/kaggle/misrakahmed__vegetable-image-dataset/Vegetable Images/train/Potato/0692.jpg | khoai tây | khoai tây | 1.000 | 0.000 |
| 27 | S12-003375 | S12 | data/raw/kaggle/muhriddinmuxiddinov__fruits-and-vegetables-dataset/Fruits_Vegetables_Dataset(12000)/Vegetables/FreshPotato/freshPotato (371).jpg | khoai tây | khoai tây | 1.000 | 0.000 |
| 28 | S4-012553 | S4 | data/raw/kaggle/misrakahmed__vegetable-image-dataset/Vegetable Images/train/Potato/0953.jpg | khoai tây | khoai tây | 1.000 | 0.000 |
| 29 | S12-003556 | S12 | data/raw/kaggle/muhriddinmuxiddinov__fruits-and-vegetables-dataset/Fruits_Vegetables_Dataset(12000)/Vegetables/FreshPotato/freshPotato (532).jpg | khoai tây | khoai tây | 1.000 | 0.000 |
| 30 | S4-017479 | S4 | data/raw/kaggle/misrakahmed__vegetable-image-dataset/Vegetable Images/validation/Potato/1277.jpg | khoai tây | khoai tây | 1.000 | 0.000 |

## 4 hành tây (n_val=71, S9 trong top: 0)

| # | image_id | bộ | đường dẫn | nhãn | dự đoán | p(nhãn) | loss |
|---|---|---|---|---|---|---|---|
| 1 | S6-013057 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Onion/Onion464.jpg | hành tây | khoai lang | 0.005 | 5.289 |
| 2 | S6-013124 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Onion/Onion524.jpg | hành tây | ớt | 0.011 | 4.467 |
| 3 | S6-013008 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Onion/Onion42.JPG | hành tây | khoai lang | 0.024 | 3.739 |
| 4 | S6-013017 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Onion/Onion428.jpg | hành tây | nhãn | 0.090 | 2.408 |
| 5 | S6-013045 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Onion/Onion453.jpg | hành tây | dưa leo | 0.306 | 1.183 |
| 6 | S6-013108 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Onion/Onion51.jpg | hành tây | tỏi | 0.345 | 1.064 |
| 7 | S6-012997 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Onion/Onion41.jpg | hành tây | hành tây | 0.379 | 0.970 |
| 8 | S6-013122 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Onion/Onion522.jpg | hành tây | hành tây | 0.649 | 0.432 |
| 9 | S6-012983 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Onion/Onion398.jpg | hành tây | hành tây | 0.833 | 0.183 |
| 10 | S6-013040 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Onion/Onion449.jpg | hành tây | hành tây | 0.918 | 0.086 |
| 11 | S6-013035 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Onion/Onion444.jpg | hành tây | hành tây | 0.944 | 0.058 |
| 12 | S6-013123 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Onion/Onion523.jpg | hành tây | hành tây | 0.963 | 0.038 |
| 13 | S6-000888 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/test/Onion/Onion430.jpg | hành tây | hành tây | 0.965 | 0.035 |
| 14 | S6-013217 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Onion/Onion73.jpg | hành tây | hành tây | 0.972 | 0.028 |
| 15 | S6-012903 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Onion/Onion325.jpg | hành tây | hành tây | 0.973 | 0.027 |
| 16 | S6-000858 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/test/Onion/Onion16.jpg | hành tây | hành tây | 0.976 | 0.025 |
| 17 | S6-013081 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Onion/Onion486.jpg | hành tây | hành tây | 0.978 | 0.022 |
| 18 | S6-012847 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Onion/Onion275.jpg | hành tây | hành tây | 0.994 | 0.006 |
| 19 | S6-012858 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Onion/Onion285.jpg | hành tây | hành tây | 0.998 | 0.002 |
| 20 | S6-013129 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Onion/Onion529.jpg | hành tây | hành tây | 1.000 | 0.000 |
| 21 | S6-013190 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Onion/Onion584.jpg | hành tây | hành tây | 1.000 | 0.000 |
| 22 | S6-012752 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Onion/Onion19.jpg | hành tây | hành tây | 1.000 | 0.000 |
| 23 | S6-013078 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Onion/Onion483.jpg | hành tây | hành tây | 1.000 | 0.000 |
| 24 | S6-013048 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Onion/Onion456.jpg | hành tây | hành tây | 1.000 | 0.000 |
| 25 | S6-000889 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/test/Onion/Onion431.jpg | hành tây | hành tây | 1.000 | 0.000 |
| 26 | S6-013047 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Onion/Onion455.jpg | hành tây | hành tây | 1.000 | 0.000 |
| 27 | S6-000883 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/test/Onion/Onion418.jpg | hành tây | hành tây | 1.000 | 0.000 |
| 28 | S6-012703 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Onion/Onion145.jpg | hành tây | hành tây | 1.000 | 0.000 |
| 29 | S6-012825 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Onion/Onion255.jpg | hành tây | hành tây | 1.000 | 0.000 |
| 30 | S6-000869 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/test/Onion/Onion223.jpg | hành tây | hành tây | 1.000 | 0.000 |

## 5 tỏi (n_val=74, S9 trong top: 0)

| # | image_id | bộ | đường dẫn | nhãn | dự đoán | p(nhãn) | loss |
|---|---|---|---|---|---|---|---|
| 1 | S6-008478 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Garlic/Garlic77.jpg | tỏi | thanh long | 0.075 | 2.587 |
| 2 | S6-008099 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Garlic/Garlic269.jpg | tỏi | hành tây | 0.144 | 1.937 |
| 3 | S6-007958 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Garlic/Garlic141.jpg | tỏi | tỏi | 0.261 | 1.344 |
| 4 | S6-008301 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Garlic/Garlic450.jpg | tỏi | tỏi | 0.663 | 0.412 |
| 5 | S6-007929 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Garlic/Garlic115.jpg | tỏi | tỏi | 0.870 | 0.140 |
| 6 | S6-008023 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Garlic/Garlic20.jpg | tỏi | tỏi | 0.874 | 0.134 |
| 7 | S6-007913 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Garlic/Garlic100.jpg | tỏi | tỏi | 0.902 | 0.103 |
| 8 | S6-007944 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Garlic/Garlic129.jpg | tỏi | tỏi | 0.918 | 0.086 |
| 9 | S6-008393 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Garlic/Garlic533.jpg | tỏi | tỏi | 0.954 | 0.047 |
| 10 | S6-008073 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Garlic/Garlic245.jpg | tỏi | tỏi | 0.967 | 0.033 |
| 11 | S6-008190 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Garlic/Garlic350.jpg | tỏi | tỏi | 0.968 | 0.033 |
| 12 | S6-007991 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Garlic/Garlic171.jpg | tỏi | tỏi | 0.970 | 0.031 |
| 13 | S6-008008 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Garlic/Garlic187.jpg | tỏi | tỏi | 0.973 | 0.028 |
| 14 | S6-008375 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Garlic/Garlic517.jpg | tỏi | tỏi | 0.982 | 0.018 |
| 15 | S6-008344 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Garlic/Garlic49.jpg | tỏi | tỏi | 0.982 | 0.018 |
| 16 | S6-008098 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Garlic/Garlic268.jpg | tỏi | tỏi | 0.988 | 0.012 |
| 17 | S6-008287 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Garlic/Garlic438.jpg | tỏi | tỏi | 0.990 | 0.010 |
| 18 | S6-000598 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/test/Garlic/Garlic528.jpg | tỏi | tỏi | 0.991 | 0.009 |
| 19 | S6-007953 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Garlic/Garlic137.jpg | tỏi | tỏi | 0.998 | 0.002 |
| 20 | S6-008471 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Garlic/Garlic70.jpg | tỏi | tỏi | 0.998 | 0.002 |
| 21 | S6-007940 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Garlic/Garlic125.jpg | tỏi | tỏi | 0.998 | 0.002 |
| 22 | S6-008383 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Garlic/Garlic524.jpg | tỏi | tỏi | 0.999 | 0.001 |
| 23 | S6-008300 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Garlic/Garlic45.png | tỏi | tỏi | 0.999 | 0.001 |
| 24 | S6-008389 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Garlic/Garlic53.jpg | tỏi | tỏi | 0.999 | 0.001 |
| 25 | S6-007981 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Garlic/Garlic162.jpg | tỏi | tỏi | 0.999 | 0.001 |
| 26 | S6-008319 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Garlic/Garlic467.jpg | tỏi | tỏi | 1.000 | 0.000 |
| 27 | S6-008322 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Garlic/Garlic47.JPG | tỏi | tỏi | 1.000 | 0.000 |
| 28 | S6-008072 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Garlic/Garlic244.jpg | tỏi | tỏi | 1.000 | 0.000 |
| 29 | S6-007974 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Garlic/Garlic156.jpg | tỏi | tỏi | 1.000 | 0.000 |
| 30 | S6-008118 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Garlic/Garlic286.jpg | tỏi | tỏi | 1.000 | 0.000 |

## 6 dưa leo (n_val=334, S9 trong top: 0)

| # | image_id | bộ | đường dẫn | nhãn | dự đoán | p(nhãn) | loss |
|---|---|---|---|---|---|---|---|
| 1 | S6-007274 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Cucumber/Cucumber510.jpeg | dưa leo | tỏi | 0.000 | 9.791 |
| 2 | S6-007240 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Cucumber/Cucumber480.jpg | dưa leo | khổ qua | 0.048 | 3.043 |
| 3 | S6-006836 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Cucumber/Cucumber116.jpg | dưa leo | rau muống | 0.304 | 1.190 |
| 4 | S4-001437 | S4 | data/raw/kaggle/misrakahmed__vegetable-image-dataset/Vegetable Images/test/Cucumber/1037.jpg | dưa leo | súp lơ | 0.418 | 0.872 |
| 5 | S6-007201 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Cucumber/Cucumber445.jpg | dưa leo | ớt | 0.424 | 0.858 |
| 6 | S6-006913 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Cucumber/Cucumber186.jpg | dưa leo | dưa leo | 0.589 | 0.529 |
| 7 | S6-007061 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Cucumber/Cucumber319.jpg | dưa leo | dưa leo | 0.609 | 0.496 |
| 8 | S6-007292 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Cucumber/Cucumber527.jpg | dưa leo | dưa leo | 0.622 | 0.475 |
| 9 | S6-007266 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Cucumber/Cucumber503.jpg | dưa leo | dưa leo | 0.735 | 0.308 |
| 10 | S6-007271 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Cucumber/Cucumber508.jpg | dưa leo | dưa leo | 0.775 | 0.254 |
| 11 | S6-007199 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Cucumber/Cucumber443.jpg | dưa leo | dưa leo | 0.846 | 0.167 |
| 12 | S6-007293 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Cucumber/Cucumber528.jpg | dưa leo | dưa leo | 0.945 | 0.056 |
| 13 | S6-007299 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Cucumber/Cucumber533.jpg | dưa leo | dưa leo | 0.963 | 0.038 |
| 14 | S7-000687 | S7 | data/raw/kaggle/jingyazhang97__native-southeast-asian-produce-22-classes-v2/train/train/Cucumber/e909bcc6e44d4e7f8b634bf172126cb2.jpg | dưa leo | dưa leo | 0.983 | 0.017 |
| 15 | S6-006946 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Cucumber/Cucumber215.jpg | dưa leo | dưa leo | 0.987 | 0.013 |
| 16 | S6-006887 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Cucumber/Cucumber162.jpg | dưa leo | dưa leo | 0.990 | 0.010 |
| 17 | S6-007168 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Cucumber/Cucumber415.jpg | dưa leo | dưa leo | 0.991 | 0.010 |
| 18 | S6-006922 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Cucumber/Cucumber194.jpg | dưa leo | dưa leo | 0.991 | 0.009 |
| 19 | S6-006956 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Cucumber/Cucumber224.jpg | dưa leo | dưa leo | 0.996 | 0.004 |
| 20 | S6-007089 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Cucumber/Cucumber344.jpg | dưa leo | dưa leo | 0.996 | 0.004 |
| 21 | S6-000453 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/test/Cucumber/Cucumber166.jpg | dưa leo | dưa leo | 0.996 | 0.004 |
| 22 | S6-007130 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Cucumber/Cucumber381.jpg | dưa leo | dưa leo | 0.997 | 0.003 |
| 23 | S7-000021 | S7 | data/raw/kaggle/jingyazhang97__native-southeast-asian-produce-22-classes-v2/test/test/Cucumber/Cucumber_06_bulk_wetmart.jpg | dưa leo | dưa leo | 0.997 | 0.003 |
| 24 | S6-007213 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Cucumber/Cucumber456.jpg | dưa leo | dưa leo | 0.997 | 0.003 |
| 25 | S6-007291 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Cucumber/Cucumber526.jpg | dưa leo | dưa leo | 0.998 | 0.002 |
| 26 | S6-007281 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Cucumber/Cucumber517.jpg | dưa leo | dưa leo | 0.998 | 0.002 |
| 27 | S6-007214 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Cucumber/Cucumber457.jpg | dưa leo | dưa leo | 0.999 | 0.001 |
| 28 | S4-010336 | S4 | data/raw/kaggle/misrakahmed__vegetable-image-dataset/Vegetable Images/train/Cucumber/0736.jpg | dưa leo | dưa leo | 0.999 | 0.001 |
| 29 | S6-007220 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Cucumber/Cucumber462.jpg | dưa leo | dưa leo | 0.999 | 0.001 |
| 30 | S12-002621 | S12 | data/raw/kaggle/muhriddinmuxiddinov__fruits-and-vegetables-dataset/Fruits_Vegetables_Dataset(12000)/Vegetables/FreshCucumber/freshCucumber (241).jpg | dưa leo | dưa leo | 0.999 | 0.001 |

## 7 bí đỏ (n_val=199, S9 trong top: 0)

| # | image_id | bộ | đường dẫn | nhãn | dự đoán | p(nhãn) | loss |
|---|---|---|---|---|---|---|---|
| 1 | S4-002141 | S4 | data/raw/kaggle/misrakahmed__vegetable-image-dataset/Vegetable Images/test/Pumpkin/1141.jpg | bí đỏ | bí đỏ | 0.558 | 0.583 |
| 2 | S4-002020 | S4 | data/raw/kaggle/misrakahmed__vegetable-image-dataset/Vegetable Images/test/Pumpkin/1020.jpg | bí đỏ | bí đỏ | 0.967 | 0.034 |
| 3 | S6-016011 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Pumpkin/Pumpkin964.jpg | bí đỏ | bí đỏ | 0.982 | 0.018 |
| 4 | S6-015436 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Pumpkin/Pumpkin446.jpg | bí đỏ | bí đỏ | 0.996 | 0.004 |
| 5 | S6-016041 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Pumpkin/Pumpkin991.jpg | bí đỏ | bí đỏ | 0.999 | 0.001 |
| 6 | S6-015178 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Pumpkin/Pumpkin213.jpg | bí đỏ | bí đỏ | 1.000 | 0.000 |
| 7 | S6-015381 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Pumpkin/Pumpkin397.jpg | bí đỏ | bí đỏ | 1.000 | 0.000 |
| 8 | S6-015357 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Pumpkin/Pumpkin375.jpg | bí đỏ | bí đỏ | 1.000 | 0.000 |
| 9 | S6-015737 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Pumpkin/Pumpkin717.jpg | bí đỏ | bí đỏ | 1.000 | 0.000 |
| 10 | S6-015312 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Pumpkin/Pumpkin334.jpg | bí đỏ | bí đỏ | 1.000 | 0.000 |
| 11 | S6-015539 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Pumpkin/Pumpkin539.jpg | bí đỏ | bí đỏ | 1.000 | 0.000 |
| 12 | S6-016047 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Pumpkin/Pumpkin997.jpg | bí đỏ | bí đỏ | 1.000 | 0.000 |
| 13 | S6-015526 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Pumpkin/Pumpkin527.jpg | bí đỏ | bí đỏ | 1.000 | 0.000 |
| 14 | S6-015513 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Pumpkin/Pumpkin515.jpg | bí đỏ | bí đỏ | 1.000 | 0.000 |
| 15 | S4-017768 | S4 | data/raw/kaggle/misrakahmed__vegetable-image-dataset/Vegetable Images/validation/Pumpkin/1368.jpg | bí đỏ | bí đỏ | 1.000 | 0.000 |
| 16 | S6-001142 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/test/Pumpkin/Pumpkin887.jpg | bí đỏ | bí đỏ | 1.000 | 0.000 |
| 17 | S6-015689 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Pumpkin/Pumpkin674.jpg | bí đỏ | bí đỏ | 1.000 | 0.000 |
| 18 | S4-002023 | S4 | data/raw/kaggle/misrakahmed__vegetable-image-dataset/Vegetable Images/test/Pumpkin/1023.jpg | bí đỏ | bí đỏ | 1.000 | 0.000 |
| 19 | S4-002135 | S4 | data/raw/kaggle/misrakahmed__vegetable-image-dataset/Vegetable Images/test/Pumpkin/1135.jpg | bí đỏ | bí đỏ | 1.000 | 0.000 |
| 20 | S6-015707 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Pumpkin/Pumpkin690.jpg | bí đỏ | bí đỏ | 1.000 | 0.000 |
| 21 | S6-015462 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Pumpkin/Pumpkin47.jpg | bí đỏ | bí đỏ | 1.000 | 0.000 |
| 22 | S6-015582 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Pumpkin/Pumpkin578.jpg | bí đỏ | bí đỏ | 1.000 | 0.000 |
| 23 | S6-015796 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Pumpkin/Pumpkin770.jpg | bí đỏ | bí đỏ | 1.000 | 0.000 |
| 24 | S6-015122 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Pumpkin/Pumpkin163.jpg | bí đỏ | bí đỏ | 1.000 | 0.000 |
| 25 | S4-017773 | S4 | data/raw/kaggle/misrakahmed__vegetable-image-dataset/Vegetable Images/validation/Pumpkin/1373.jpg | bí đỏ | bí đỏ | 1.000 | 0.000 |
| 26 | S6-015752 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Pumpkin/Pumpkin730.jpg | bí đỏ | bí đỏ | 1.000 | 0.000 |
| 27 | S6-015247 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Pumpkin/Pumpkin276.jpg | bí đỏ | bí đỏ | 1.000 | 0.000 |
| 28 | S4-002062 | S4 | data/raw/kaggle/misrakahmed__vegetable-image-dataset/Vegetable Images/test/Pumpkin/1062.jpg | bí đỏ | bí đỏ | 1.000 | 0.000 |
| 29 | S6-015804 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Pumpkin/Pumpkin778.jpg | bí đỏ | bí đỏ | 1.000 | 0.000 |
| 30 | S6-015948 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Pumpkin/Pumpkin907.jpg | bí đỏ | bí đỏ | 1.000 | 0.000 |

## 8 bắp cải (n_val=226, S9 trong top: 0)

| # | image_id | bộ | đường dẫn | nhãn | dự đoán | p(nhãn) | loss |
|---|---|---|---|---|---|---|---|
| 1 | S6-000284 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/test/Cabbage/Cabbage64.JPG | bắp cải | khổ qua | 0.011 | 4.519 |
| 2 | S6-005053 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Cabbage/Cabbage80.jpg | bắp cải | bắp cải | 0.947 | 0.054 |
| 3 | S4-006740 | S4 | data/raw/kaggle/misrakahmed__vegetable-image-dataset/Vegetable Images/train/Cabbage/0140.jpg | bắp cải | bắp cải | 0.952 | 0.049 |
| 4 | S6-005013 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Cabbage/Cabbage44.JPG | bắp cải | bắp cải | 0.999 | 0.001 |
| 5 | S4-000990 | S4 | data/raw/kaggle/misrakahmed__vegetable-image-dataset/Vegetable Images/test/Cabbage/1186.jpg | bắp cải | bắp cải | 0.999 | 0.001 |
| 6 | S6-005039 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Cabbage/Cabbage68.jpg | bắp cải | bắp cải | 1.000 | 0.000 |
| 7 | S4-007555 | S4 | data/raw/kaggle/misrakahmed__vegetable-image-dataset/Vegetable Images/train/Cabbage/0961.jpg | bắp cải | bắp cải | 1.000 | 0.000 |
| 8 | S4-016526 | S4 | data/raw/kaggle/misrakahmed__vegetable-image-dataset/Vegetable Images/validation/Cabbage/1324.jpg | bắp cải | bắp cải | 1.000 | 0.000 |
| 9 | S6-000287 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/test/Cabbage/Cabbage67.jpg | bắp cải | bắp cải | 1.000 | 0.000 |
| 10 | S4-006943 | S4 | data/raw/kaggle/misrakahmed__vegetable-image-dataset/Vegetable Images/train/Cabbage/0343.jpg | bắp cải | bắp cải | 1.000 | 0.000 |
| 11 | S4-007544 | S4 | data/raw/kaggle/misrakahmed__vegetable-image-dataset/Vegetable Images/train/Cabbage/0947.jpg | bắp cải | bắp cải | 1.000 | 0.000 |
| 12 | S4-006980 | S4 | data/raw/kaggle/misrakahmed__vegetable-image-dataset/Vegetable Images/train/Cabbage/0380.jpg | bắp cải | bắp cải | 1.000 | 0.000 |
| 13 | S4-000818 | S4 | data/raw/kaggle/misrakahmed__vegetable-image-dataset/Vegetable Images/test/Cabbage/1013.jpg | bắp cải | bắp cải | 1.000 | 0.000 |
| 14 | S4-007225 | S4 | data/raw/kaggle/misrakahmed__vegetable-image-dataset/Vegetable Images/train/Cabbage/0625.jpg | bắp cải | bắp cải | 1.000 | 0.000 |
| 15 | S4-007411 | S4 | data/raw/kaggle/misrakahmed__vegetable-image-dataset/Vegetable Images/train/Cabbage/0812.jpg | bắp cải | bắp cải | 1.000 | 0.000 |
| 16 | S4-007236 | S4 | data/raw/kaggle/misrakahmed__vegetable-image-dataset/Vegetable Images/train/Cabbage/0636.jpg | bắp cải | bắp cải | 1.000 | 0.000 |
| 17 | S6-000258 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/test/Cabbage/Cabbage16.jpg | bắp cải | bắp cải | 1.000 | 0.000 |
| 18 | S6-004985 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Cabbage/Cabbage19.jpg | bắp cải | bắp cải | 1.000 | 0.000 |
| 19 | S4-007094 | S4 | data/raw/kaggle/misrakahmed__vegetable-image-dataset/Vegetable Images/train/Cabbage/0494.jpg | bắp cải | bắp cải | 1.000 | 0.000 |
| 20 | S4-006773 | S4 | data/raw/kaggle/misrakahmed__vegetable-image-dataset/Vegetable Images/train/Cabbage/0173.jpg | bắp cải | bắp cải | 1.000 | 0.000 |
| 21 | S4-006656 | S4 | data/raw/kaggle/misrakahmed__vegetable-image-dataset/Vegetable Images/train/Cabbage/0056.jpg | bắp cải | bắp cải | 1.000 | 0.000 |
| 22 | S6-004992 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Cabbage/Cabbage25.jpg | bắp cải | bắp cải | 1.000 | 0.000 |
| 23 | S4-007174 | S4 | data/raw/kaggle/misrakahmed__vegetable-image-dataset/Vegetable Images/train/Cabbage/0574.jpg | bắp cải | bắp cải | 1.000 | 0.000 |
| 24 | S4-006902 | S4 | data/raw/kaggle/misrakahmed__vegetable-image-dataset/Vegetable Images/train/Cabbage/0302.jpg | bắp cải | bắp cải | 1.000 | 0.000 |
| 25 | S4-007214 | S4 | data/raw/kaggle/misrakahmed__vegetable-image-dataset/Vegetable Images/train/Cabbage/0614.jpg | bắp cải | bắp cải | 1.000 | 0.000 |
| 26 | S4-000944 | S4 | data/raw/kaggle/misrakahmed__vegetable-image-dataset/Vegetable Images/test/Cabbage/1140.jpg | bắp cải | bắp cải | 1.000 | 0.000 |
| 27 | S4-007271 | S4 | data/raw/kaggle/misrakahmed__vegetable-image-dataset/Vegetable Images/train/Cabbage/0672.jpg | bắp cải | bắp cải | 1.000 | 0.000 |
| 28 | S4-006618 | S4 | data/raw/kaggle/misrakahmed__vegetable-image-dataset/Vegetable Images/train/Cabbage/0018.jpg | bắp cải | bắp cải | 1.000 | 0.000 |
| 29 | S4-007266 | S4 | data/raw/kaggle/misrakahmed__vegetable-image-dataset/Vegetable Images/train/Cabbage/0667.jpg | bắp cải | bắp cải | 1.000 | 0.000 |
| 30 | S6-000253 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/test/Cabbage/Cabbage11.jpg | bắp cải | bắp cải | 1.000 | 0.000 |

## 9 bông cải xanh (n_val=259, S9 trong top: 0)

| # | image_id | bộ | đường dẫn | nhãn | dự đoán | p(nhãn) | loss |
|---|---|---|---|---|---|---|---|
| 1 | S6-004541 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Broccoli/Broccoli159.jpg | bông cải xanh | thanh long | 0.007 | 4.940 |
| 2 | S6-004640 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Broccoli/Broccoli248.jpg | bông cải xanh | súp lơ | 0.394 | 0.931 |
| 3 | S6-004974 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Broccoli/Broccoli99.jpg | bông cải xanh | bông cải xanh | 0.505 | 0.683 |
| 4 | S6-004727 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Broccoli/Broccoli326.jpg | bông cải xanh | bông cải xanh | 0.509 | 0.675 |
| 5 | S4-000679 | S4 | data/raw/kaggle/misrakahmed__vegetable-image-dataset/Vegetable Images/test/Broccoli/1079.jpg | bông cải xanh | bông cải xanh | 0.656 | 0.421 |
| 6 | S6-004574 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Broccoli/Broccoli189.jpg | bông cải xanh | bông cải xanh | 0.676 | 0.392 |
| 7 | S6-004761 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Broccoli/Broccoli357.jpg | bông cải xanh | bông cải xanh | 0.692 | 0.368 |
| 8 | S6-004515 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Broccoli/Broccoli135.jpg | bông cải xanh | bông cải xanh | 0.824 | 0.194 |
| 9 | S6-004694 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Broccoli/Broccoli297.jpg | bông cải xanh | bông cải xanh | 0.839 | 0.176 |
| 10 | S6-004854 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Broccoli/Broccoli440.jpg | bông cải xanh | bông cải xanh | 0.882 | 0.126 |
| 11 | S6-004579 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Broccoli/Broccoli193.jpg | bông cải xanh | bông cải xanh | 0.931 | 0.071 |
| 12 | S6-004518 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Broccoli/Broccoli138.jpg | bông cải xanh | bông cải xanh | 0.944 | 0.058 |
| 13 | S6-004514 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Broccoli/Broccoli134.jpg | bông cải xanh | bông cải xanh | 0.952 | 0.049 |
| 14 | S6-004667 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Broccoli/Broccoli272.jpg | bông cải xanh | bông cải xanh | 0.963 | 0.037 |
| 15 | S6-004679 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Broccoli/Broccoli283.jpg | bông cải xanh | bông cải xanh | 0.972 | 0.028 |
| 16 | S6-004704 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Broccoli/Broccoli305.jpg | bông cải xanh | bông cải xanh | 0.975 | 0.025 |
| 17 | S6-004830 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Broccoli/Broccoli419.jpg | bông cải xanh | bông cải xanh | 0.978 | 0.022 |
| 18 | S6-004905 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Broccoli/Broccoli487.jpg | bông cải xanh | bông cải xanh | 0.979 | 0.021 |
| 19 | S6-004655 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Broccoli/Broccoli261.jpg | bông cải xanh | bông cải xanh | 0.989 | 0.011 |
| 20 | S4-006089 | S4 | data/raw/kaggle/misrakahmed__vegetable-image-dataset/Vegetable Images/train/Broccoli/0489.jpg | bông cải xanh | bông cải xanh | 0.990 | 0.010 |
| 21 | S6-000248 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/test/Broccoli/Broccoli94.jpg | bông cải xanh | bông cải xanh | 0.992 | 0.008 |
| 22 | S4-005907 | S4 | data/raw/kaggle/misrakahmed__vegetable-image-dataset/Vegetable Images/train/Broccoli/0307.jpg | bông cải xanh | bông cải xanh | 0.993 | 0.007 |
| 23 | S6-004938 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Broccoli/Broccoli66.jpg | bông cải xanh | bông cải xanh | 0.997 | 0.003 |
| 24 | S6-004889 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Broccoli/Broccoli472.jpg | bông cải xanh | bông cải xanh | 0.997 | 0.003 |
| 25 | S6-004879 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Broccoli/Broccoli463.jpg | bông cải xanh | bông cải xanh | 0.997 | 0.003 |
| 26 | S6-004594 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Broccoli/Broccoli206.jpg | bông cải xanh | bông cải xanh | 0.998 | 0.002 |
| 27 | S6-004791 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Broccoli/Broccoli384.jpg | bông cải xanh | bông cải xanh | 0.998 | 0.002 |
| 28 | S6-000228 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/test/Broccoli/Broccoli380.jpg | bông cải xanh | bông cải xanh | 0.998 | 0.002 |
| 29 | S6-004876 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Broccoli/Broccoli460.jpg | bông cải xanh | bông cải xanh | 0.999 | 0.002 |
| 30 | S6-004946 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Broccoli/Broccoli73.jpg | bông cải xanh | bông cải xanh | 0.999 | 0.002 |

## 10 súp lơ (n_val=294, S9 trong top: 0)

| # | image_id | bộ | đường dẫn | nhãn | dự đoán | p(nhãn) | loss |
|---|---|---|---|---|---|---|---|
| 1 | S6-006195 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Cauliflower/Cauliflower68.jpg | súp lơ | dưa leo | 0.016 | 4.121 |
| 2 | S6-006056 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Cauliflower/Cauliflower467.jpg | súp lơ | bông cải xanh | 0.021 | 3.842 |
| 3 | S6-005990 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Cauliflower/Cauliflower407.jpg | súp lơ | đu đủ | 0.023 | 3.772 |
| 4 | S6-006003 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Cauliflower/Cauliflower419.jpg | súp lơ | súp lơ | 0.570 | 0.563 |
| 5 | S6-006071 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Cauliflower/Cauliflower480.jpg | súp lơ | súp lơ | 0.643 | 0.442 |
| 6 | S6-005963 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Cauliflower/Cauliflower383.jpg | súp lơ | súp lơ | 0.780 | 0.248 |
| 7 | S6-005836 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Cauliflower/Cauliflower269.jpg | súp lơ | súp lơ | 0.921 | 0.083 |
| 8 | S6-005921 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Cauliflower/Cauliflower345.jpg | súp lơ | súp lơ | 0.957 | 0.044 |
| 9 | S6-006101 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Cauliflower/Cauliflower507.jpg | súp lơ | súp lơ | 0.961 | 0.039 |
| 10 | S6-005998 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Cauliflower/Cauliflower414.jpg | súp lơ | súp lơ | 0.977 | 0.023 |
| 11 | S4-009339 | S4 | data/raw/kaggle/misrakahmed__vegetable-image-dataset/Vegetable Images/train/Cauliflower/0772.jpg | súp lơ | súp lơ | 0.982 | 0.018 |
| 12 | S6-005843 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Cauliflower/Cauliflower275.jpg | súp lơ | súp lơ | 0.991 | 0.009 |
| 13 | S6-005853 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Cauliflower/Cauliflower284.jpg | súp lơ | súp lơ | 0.992 | 0.008 |
| 14 | S6-005747 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Cauliflower/Cauliflower189.jpg | súp lơ | súp lơ | 0.992 | 0.008 |
| 15 | S6-006192 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Cauliflower/Cauliflower65.jpg | súp lơ | súp lơ | 0.993 | 0.007 |
| 16 | S4-001253 | S4 | data/raw/kaggle/misrakahmed__vegetable-image-dataset/Vegetable Images/test/Cauliflower/1101.jpg | súp lơ | súp lơ | 0.994 | 0.006 |
| 17 | S6-006120 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Cauliflower/Cauliflower524.jpg | súp lơ | súp lơ | 0.995 | 0.005 |
| 18 | S6-005829 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Cauliflower/Cauliflower262.jpg | súp lơ | súp lơ | 0.997 | 0.003 |
| 19 | S6-006115 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Cauliflower/Cauliflower52.jpg | súp lơ | súp lơ | 0.999 | 0.001 |
| 20 | S6-005794 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Cauliflower/Cauliflower230.jpg | súp lơ | súp lơ | 0.999 | 0.001 |
| 21 | S4-008675 | S4 | data/raw/kaggle/misrakahmed__vegetable-image-dataset/Vegetable Images/train/Cauliflower/0076.jpg | súp lơ | súp lơ | 0.999 | 0.001 |
| 22 | S6-005894 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Cauliflower/Cauliflower320.jpg | súp lơ | súp lơ | 0.999 | 0.001 |
| 23 | S6-005997 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Cauliflower/Cauliflower413.jpg | súp lơ | súp lơ | 1.000 | 0.000 |
| 24 | S6-006068 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Cauliflower/Cauliflower478.jpg | súp lơ | súp lơ | 1.000 | 0.000 |
| 25 | S4-001380 | S4 | data/raw/kaggle/misrakahmed__vegetable-image-dataset/Vegetable Images/test/Cauliflower/1233.jpg | súp lơ | súp lơ | 1.000 | 0.000 |
| 26 | S4-009399 | S4 | data/raw/kaggle/misrakahmed__vegetable-image-dataset/Vegetable Images/train/Cauliflower/0837.jpg | súp lơ | súp lơ | 1.000 | 0.000 |
| 27 | S4-008695 | S4 | data/raw/kaggle/misrakahmed__vegetable-image-dataset/Vegetable Images/train/Cauliflower/0096.jpg | súp lơ | súp lơ | 1.000 | 0.000 |
| 28 | S4-009576 | S4 | data/raw/kaggle/misrakahmed__vegetable-image-dataset/Vegetable Images/train/Cauliflower/1023.jpg | súp lơ | súp lơ | 1.000 | 0.000 |
| 29 | S4-009505 | S4 | data/raw/kaggle/misrakahmed__vegetable-image-dataset/Vegetable Images/train/Cauliflower/0950.jpg | súp lơ | súp lơ | 1.000 | 0.000 |
| 30 | S4-008959 | S4 | data/raw/kaggle/misrakahmed__vegetable-image-dataset/Vegetable Images/train/Cauliflower/0375.jpg | súp lơ | súp lơ | 1.000 | 0.000 |

## 11 cà tím (n_val=303, S9 trong top: 13)

| # | image_id | bộ | đường dẫn | nhãn | dự đoán | p(nhãn) | loss |
|---|---|---|---|---|---|---|---|
| 1 | S6-000191 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/test/Brinjal/Brinjal74.jpg | cà tím | chuối | 0.000 | 9.952 |
| 2 | S6-000184 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/test/Brinjal/Brinjal66.jpg | cà tím | ổi | 0.019 | 3.974 |
| 3 | S6-000183 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/test/Brinjal/Brinjal65.jpg | cà tím | dưa leo | 0.122 | 2.106 |
| 4 | S6-000169 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/test/Brinjal/Brinjal49.jpg | cà tím | bông cải xanh | 0.131 | 2.035 |
| 5 | S9-001941 | S9 | data/raw/kaggle/marquis03__fruits-100/train/eggplant/847.jpg | cà tím | hành tây | 0.267 | 1.320 |
| 6 | S9-001978 | S9 | data/raw/kaggle/marquis03__fruits-100/train/eggplant/941.jpg | cà tím | cà tím | 0.501 | 0.690 |
| 7 | S6-000195 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/test/Brinjal/Brinjal8.jpg | cà tím | cà tím | 0.682 | 0.382 |
| 8 | S9-001799 | S9 | data/raw/kaggle/marquis03__fruits-100/train/eggplant/519.jpg | cà tím | cà tím | 0.813 | 0.207 |
| 9 | S4-004793 | S4 | data/raw/kaggle/misrakahmed__vegetable-image-dataset/Vegetable Images/train/Brinjal/0193.jpg | cà tím | cà tím | 0.829 | 0.188 |
| 10 | S4-016179 | S4 | data/raw/kaggle/misrakahmed__vegetable-image-dataset/Vegetable Images/validation/Brinjal/1379.jpg | cà tím | cà tím | 0.914 | 0.090 |
| 11 | S9-001872 | S9 | data/raw/kaggle/marquis03__fruits-100/train/eggplant/688.jpg | cà tím | cà tím | 0.963 | 0.038 |
| 12 | S9-005450 | S9 | data/raw/kaggle/marquis03__fruits-100/val/eggplant/988.jpg | cà tím | cà tím | 0.988 | 0.012 |
| 13 | S9-005415 | S9 | data/raw/kaggle/marquis03__fruits-100/val/eggplant/424.jpg | cà tím | cà tím | 0.992 | 0.008 |
| 14 | S9-005437 | S9 | data/raw/kaggle/marquis03__fruits-100/val/eggplant/788.jpg | cà tím | cà tím | 0.993 | 0.007 |
| 15 | S6-000172 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/test/Brinjal/Brinjal55.jpg | cà tím | cà tím | 0.994 | 0.006 |
| 16 | S4-004993 | S4 | data/raw/kaggle/misrakahmed__vegetable-image-dataset/Vegetable Images/train/Brinjal/0393.jpg | cà tím | cà tím | 0.994 | 0.006 |
| 17 | S6-004430 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Brinjal/Brinjal45.jpg | cà tím | cà tím | 0.994 | 0.006 |
| 18 | S9-001857 | S9 | data/raw/kaggle/marquis03__fruits-100/train/eggplant/654.jpg | cà tím | cà tím | 0.996 | 0.004 |
| 19 | S4-005181 | S4 | data/raw/kaggle/misrakahmed__vegetable-image-dataset/Vegetable Images/train/Brinjal/0581.jpg | cà tím | cà tím | 0.997 | 0.003 |
| 20 | S9-005411 | S9 | data/raw/kaggle/marquis03__fruits-100/val/eggplant/307.jpg | cà tím | cà tím | 0.998 | 0.002 |
| 21 | S9-001789 | S9 | data/raw/kaggle/marquis03__fruits-100/train/eggplant/495.jpg | cà tím | cà tím | 0.998 | 0.002 |
| 22 | S9-005448 | S9 | data/raw/kaggle/marquis03__fruits-100/val/eggplant/960.jpg | cà tím | cà tím | 0.998 | 0.002 |
| 23 | S4-004661 | S4 | data/raw/kaggle/misrakahmed__vegetable-image-dataset/Vegetable Images/train/Brinjal/0061.jpg | cà tím | cà tím | 0.999 | 0.001 |
| 24 | S9-001656 | S9 | data/raw/kaggle/marquis03__fruits-100/train/eggplant/20.jpg | cà tím | cà tím | 0.999 | 0.001 |
| 25 | S4-004946 | S4 | data/raw/kaggle/misrakahmed__vegetable-image-dataset/Vegetable Images/train/Brinjal/0346.jpg | cà tím | cà tím | 1.000 | 0.000 |
| 26 | S9-001713 | S9 | data/raw/kaggle/marquis03__fruits-100/train/eggplant/320.jpg | cà tím | cà tím | 1.000 | 0.000 |
| 27 | S4-004623 | S4 | data/raw/kaggle/misrakahmed__vegetable-image-dataset/Vegetable Images/train/Brinjal/0023.jpg | cà tím | cà tím | 1.000 | 0.000 |
| 28 | S6-000157 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/test/Brinjal/Brinjal16.jpg | cà tím | cà tím | 1.000 | 0.000 |
| 29 | S4-000509 | S4 | data/raw/kaggle/misrakahmed__vegetable-image-dataset/Vegetable Images/test/Brinjal/1101.jpg | cà tím | cà tím | 1.000 | 0.000 |
| 30 | S6-000165 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/test/Brinjal/Brinjal41.png | cà tím | cà tím | 1.000 | 0.000 |

## 12 ớt (n_val=163, S9 trong top: 18)

| # | image_id | bộ | đường dẫn | nhãn | dự đoán | p(nhãn) | loss |
|---|---|---|---|---|---|---|---|
| 1 | S9-002840 | S9 | data/raw/kaggle/marquis03__fruits-100/train/jalapeno/169.jpg | ớt | cà rốt | 0.007 | 4.912 |
| 2 | S6-006783 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Chilli/Chilli69.jpg | ớt | vải | 0.020 | 3.904 |
| 3 | S6-006250 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Chilli/Chilli117.jpg | ớt | cà chua | 0.140 | 1.965 |
| 4 | S6-006321 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Chilli/Chilli181.jpg | ớt | rau muống | 0.149 | 1.905 |
| 5 | S9-002825 | S9 | data/raw/kaggle/marquis03__fruits-100/train/jalapeno/140.jpg | ớt | cà tím | 0.232 | 1.461 |
| 6 | S6-006592 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Chilli/Chilli425.jpg | ớt | rau muống | 0.285 | 1.257 |
| 7 | S9-003056 | S9 | data/raw/kaggle/marquis03__fruits-100/train/jalapeno/671.jpg | ớt | cà tím | 0.453 | 0.791 |
| 8 | S9-003147 | S9 | data/raw/kaggle/marquis03__fruits-100/train/jalapeno/880.jpg | ớt | ớt | 0.518 | 0.657 |
| 9 | S9-003003 | S9 | data/raw/kaggle/marquis03__fruits-100/train/jalapeno/531.jpg | ớt | ớt | 0.746 | 0.292 |
| 10 | S9-003086 | S9 | data/raw/kaggle/marquis03__fruits-100/train/jalapeno/763.jpg | ớt | ớt | 0.754 | 0.283 |
| 11 | S6-000430 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/test/Chilli/Chilli377.jpg | ớt | ớt | 0.769 | 0.263 |
| 12 | S9-002808 | S9 | data/raw/kaggle/marquis03__fruits-100/train/jalapeno/101.jpg | ớt | ớt | 0.778 | 0.251 |
| 13 | S6-006734 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Chilli/Chilli553.jpg | ớt | ớt | 0.879 | 0.128 |
| 14 | S9-005574 | S9 | data/raw/kaggle/marquis03__fruits-100/val/jalapeno/540.jpg | ớt | ớt | 0.903 | 0.102 |
| 15 | S9-003069 | S9 | data/raw/kaggle/marquis03__fruits-100/train/jalapeno/713.jpg | ớt | ớt | 0.905 | 0.099 |
| 16 | S6-006379 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Chilli/Chilli233.jpg | ớt | ớt | 0.914 | 0.090 |
| 17 | S9-003112 | S9 | data/raw/kaggle/marquis03__fruits-100/train/jalapeno/820.jpg | ớt | ớt | 0.919 | 0.084 |
| 18 | S6-006588 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Chilli/Chilli421.jpg | ớt | ớt | 0.922 | 0.082 |
| 19 | S9-002812 | S9 | data/raw/kaggle/marquis03__fruits-100/train/jalapeno/109.jpg | ớt | ớt | 0.930 | 0.072 |
| 20 | S9-003036 | S9 | data/raw/kaggle/marquis03__fruits-100/train/jalapeno/608.jpg | ớt | ớt | 0.941 | 0.061 |
| 21 | S9-003164 | S9 | data/raw/kaggle/marquis03__fruits-100/train/jalapeno/917.jpg | ớt | ớt | 0.944 | 0.058 |
| 22 | S7-000288 | S7 | data/raw/kaggle/jingyazhang97__native-southeast-asian-produce-22-classes-v2/test/test/RedChiliPepper/RedChiliPepper_07_bag_mart.jpg | ớt | ớt | 0.945 | 0.057 |
| 23 | S9-003027 | S9 | data/raw/kaggle/marquis03__fruits-100/train/jalapeno/591.jpg | ớt | ớt | 0.956 | 0.045 |
| 24 | S9-003066 | S9 | data/raw/kaggle/marquis03__fruits-100/train/jalapeno/705.jpg | ớt | ớt | 0.973 | 0.028 |
| 25 | S6-006779 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Chilli/Chilli65.jpg | ớt | ớt | 0.974 | 0.026 |
| 26 | S9-005594 | S9 | data/raw/kaggle/marquis03__fruits-100/val/jalapeno/798.jpg | ớt | ớt | 0.975 | 0.026 |
| 27 | S6-006800 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Chilli/Chilli84.jpg | ớt | ớt | 0.980 | 0.020 |
| 28 | S6-006649 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Chilli/Chilli477.jpg | ớt | ớt | 0.984 | 0.016 |
| 29 | S9-002945 | S9 | data/raw/kaggle/marquis03__fruits-100/train/jalapeno/382.jpg | ớt | ớt | 0.986 | 0.015 |
| 30 | S9-003154 | S9 | data/raw/kaggle/marquis03__fruits-100/train/jalapeno/899.jpg | ớt | ớt | 0.993 | 0.007 |

## 13 khổ qua (n_val=209, S9 trong top: 23)

| # | image_id | bộ | đường dẫn | nhãn | dự đoán | p(nhãn) | loss |
|---|---|---|---|---|---|---|---|
| 1 | S9-000466 | S9 | data/raw/kaggle/marquis03__fruits-100/train/bitter_gourd/215.jpg | khổ qua | dưa leo | 0.013 | 4.329 |
| 2 | S9-000569 | S9 | data/raw/kaggle/marquis03__fruits-100/train/bitter_gourd/458.jpg | khổ qua | khổ qua | 0.715 | 0.335 |
| 3 | S9-000533 | S9 | data/raw/kaggle/marquis03__fruits-100/train/bitter_gourd/368.jpg | khổ qua | khổ qua | 0.988 | 0.012 |
| 4 | S9-000697 | S9 | data/raw/kaggle/marquis03__fruits-100/train/bitter_gourd/761.jpg | khổ qua | khổ qua | 0.992 | 0.008 |
| 5 | S9-000565 | S9 | data/raw/kaggle/marquis03__fruits-100/train/bitter_gourd/45.jpg | khổ qua | khổ qua | 0.994 | 0.006 |
| 6 | S9-000656 | S9 | data/raw/kaggle/marquis03__fruits-100/train/bitter_gourd/656.jpg | khổ qua | khổ qua | 0.998 | 0.002 |
| 7 | S9-000472 | S9 | data/raw/kaggle/marquis03__fruits-100/train/bitter_gourd/226.jpg | khổ qua | khổ qua | 0.999 | 0.001 |
| 8 | S4-015762 | S4 | data/raw/kaggle/misrakahmed__vegetable-image-dataset/Vegetable Images/validation/Bitter_Gourd/1162.jpg | khổ qua | khổ qua | 0.999 | 0.001 |
| 9 | S9-000505 | S9 | data/raw/kaggle/marquis03__fruits-100/train/bitter_gourd/310.jpg | khổ qua | khổ qua | 0.999 | 0.001 |
| 10 | S9-000766 | S9 | data/raw/kaggle/marquis03__fruits-100/train/bitter_gourd/897.jpg | khổ qua | khổ qua | 0.999 | 0.001 |
| 11 | S9-005259 | S9 | data/raw/kaggle/marquis03__fruits-100/val/bitter_gourd/204.jpg | khổ qua | khổ qua | 0.999 | 0.001 |
| 12 | S9-005257 | S9 | data/raw/kaggle/marquis03__fruits-100/val/bitter_gourd/145.jpg | khổ qua | khổ qua | 0.999 | 0.001 |
| 13 | S9-000481 | S9 | data/raw/kaggle/marquis03__fruits-100/train/bitter_gourd/245.jpg | khổ qua | khổ qua | 1.000 | 0.000 |
| 14 | S9-000614 | S9 | data/raw/kaggle/marquis03__fruits-100/train/bitter_gourd/560.jpg | khổ qua | khổ qua | 1.000 | 0.000 |
| 15 | S9-000538 | S9 | data/raw/kaggle/marquis03__fruits-100/train/bitter_gourd/385.jpg | khổ qua | khổ qua | 1.000 | 0.000 |
| 16 | S9-000511 | S9 | data/raw/kaggle/marquis03__fruits-100/train/bitter_gourd/32.jpg | khổ qua | khổ qua | 1.000 | 0.000 |
| 17 | S9-005254 | S9 | data/raw/kaggle/marquis03__fruits-100/val/bitter_gourd/1069.jpg | khổ qua | khổ qua | 1.000 | 0.000 |
| 18 | S9-000492 | S9 | data/raw/kaggle/marquis03__fruits-100/train/bitter_gourd/279.jpg | khổ qua | khổ qua | 1.000 | 0.000 |
| 19 | S9-000437 | S9 | data/raw/kaggle/marquis03__fruits-100/train/bitter_gourd/126.jpg | khổ qua | khổ qua | 1.000 | 0.000 |
| 20 | S6-002407 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Bitter Gourd/Bitter Gourd112.jpg | khổ qua | khổ qua | 1.000 | 0.000 |
| 21 | S9-000728 | S9 | data/raw/kaggle/marquis03__fruits-100/train/bitter_gourd/820.jpg | khổ qua | khổ qua | 1.000 | 0.000 |
| 22 | S6-002734 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Bitter Gourd/Bitter Gourd407.jpg | khổ qua | khổ qua | 1.000 | 0.000 |
| 23 | S4-015681 | S4 | data/raw/kaggle/misrakahmed__vegetable-image-dataset/Vegetable Images/validation/Bitter_Gourd/1081.jpg | khổ qua | khổ qua | 1.000 | 0.000 |
| 24 | S6-003023 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Bitter Gourd/Bitter Gourd668.jpg | khổ qua | khổ qua | 1.000 | 0.000 |
| 25 | S9-000418 | S9 | data/raw/kaggle/marquis03__fruits-100/train/bitter_gourd/1042.jpg | khổ qua | khổ qua | 1.000 | 0.000 |
| 26 | S9-000495 | S9 | data/raw/kaggle/marquis03__fruits-100/train/bitter_gourd/288.jpg | khổ qua | khổ qua | 1.000 | 0.000 |
| 27 | S4-015747 | S4 | data/raw/kaggle/misrakahmed__vegetable-image-dataset/Vegetable Images/validation/Bitter_Gourd/1147.jpg | khổ qua | khổ qua | 1.000 | 0.000 |
| 28 | S9-000582 | S9 | data/raw/kaggle/marquis03__fruits-100/train/bitter_gourd/48.jpg | khổ qua | khổ qua | 1.000 | 0.000 |
| 29 | S6-003141 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Bitter Gourd/Bitter Gourd774.jpg | khổ qua | khổ qua | 1.000 | 0.000 |
| 30 | S9-005264 | S9 | data/raw/kaggle/marquis03__fruits-100/val/bitter_gourd/302.jpg | khổ qua | khổ qua | 1.000 | 0.000 |

## 14 bầu (n_val=125, S9 trong top: 0)

| # | image_id | bộ | đường dẫn | nhãn | dự đoán | p(nhãn) | loss |
|---|---|---|---|---|---|---|---|
| 1 | S6-003431 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Bottle Gourd/Bottle Gourd134.jpg | bầu | bầu | 0.963 | 0.037 |
| 2 | S6-000140 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/test/Bottle Gourd/Bottle Gourd80.jpg | bầu | bầu | 0.999 | 0.001 |
| 3 | S6-003598 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Bottle Gourd/Bottle Gourd285.jpg | bầu | bầu | 0.999 | 0.001 |
| 4 | S6-004171 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Bottle Gourd/Bottle Gourd800.jpg | bầu | bầu | 1.000 | 0.000 |
| 5 | S4-015876 | S4 | data/raw/kaggle/misrakahmed__vegetable-image-dataset/Vegetable Images/validation/Bottle_Gourd/1276.jpg | bầu | bầu | 1.000 | 0.000 |
| 6 | S6-004366 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Bottle Gourd/Bottle Gourd977.jpg | bầu | bầu | 1.000 | 0.000 |
| 7 | S4-015873 | S4 | data/raw/kaggle/misrakahmed__vegetable-image-dataset/Vegetable Images/validation/Bottle_Gourd/1273.jpg | bầu | bầu | 1.000 | 0.000 |
| 8 | S6-003785 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Bottle Gourd/Bottle Gourd453.jpg | bầu | bầu | 1.000 | 0.000 |
| 9 | S4-015965 | S4 | data/raw/kaggle/misrakahmed__vegetable-image-dataset/Vegetable Images/validation/Bottle_Gourd/1365.jpg | bầu | bầu | 1.000 | 0.000 |
| 10 | S6-004127 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Bottle Gourd/Bottle Gourd761.jpg | bầu | bầu | 1.000 | 0.000 |
| 11 | S6-000102 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/test/Bottle Gourd/Bottle Gourd119.jpg | bầu | bầu | 1.000 | 0.000 |
| 12 | S6-004106 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Bottle Gourd/Bottle Gourd742.jpg | bầu | bầu | 1.000 | 0.000 |
| 13 | S6-003831 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Bottle Gourd/Bottle Gourd495.jpg | bầu | bầu | 1.000 | 0.000 |
| 14 | S6-004119 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Bottle Gourd/Bottle Gourd754.jpg | bầu | bầu | 1.000 | 0.000 |
| 15 | S6-003659 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Bottle Gourd/Bottle Gourd34.jpg | bầu | bầu | 1.000 | 0.000 |
| 16 | S6-000112 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/test/Bottle Gourd/Bottle Gourd327.jpg | bầu | bầu | 1.000 | 0.000 |
| 17 | S4-015960 | S4 | data/raw/kaggle/misrakahmed__vegetable-image-dataset/Vegetable Images/validation/Bottle_Gourd/1360.jpg | bầu | bầu | 1.000 | 0.000 |
| 18 | S4-015875 | S4 | data/raw/kaggle/misrakahmed__vegetable-image-dataset/Vegetable Images/validation/Bottle_Gourd/1275.jpg | bầu | bầu | 1.000 | 0.000 |
| 19 | S6-003698 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Bottle Gourd/Bottle Gourd375.jpg | bầu | bầu | 1.000 | 0.000 |
| 20 | S6-003395 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Bottle Gourd/Bottle Gourd101.jpg | bầu | bầu | 1.000 | 0.000 |
| 21 | S6-003882 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Bottle Gourd/Bottle Gourd540.jpg | bầu | bầu | 1.000 | 0.000 |
| 22 | S6-000117 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/test/Bottle Gourd/Bottle Gourd441.jpg | bầu | bầu | 1.000 | 0.000 |
| 23 | S6-003405 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Bottle Gourd/Bottle Gourd110.jpg | bầu | bầu | 1.000 | 0.000 |
| 24 | S4-000350 | S4 | data/raw/kaggle/misrakahmed__vegetable-image-dataset/Vegetable Images/test/Bottle_Gourd/1150.jpg | bầu | bầu | 1.000 | -0.000 |
| 25 | S4-000375 | S4 | data/raw/kaggle/misrakahmed__vegetable-image-dataset/Vegetable Images/test/Bottle_Gourd/1175.jpg | bầu | bầu | 1.000 | -0.000 |
| 26 | S4-000240 | S4 | data/raw/kaggle/misrakahmed__vegetable-image-dataset/Vegetable Images/test/Bottle_Gourd/1040.jpg | bầu | bầu | 1.000 | -0.000 |
| 27 | S4-000271 | S4 | data/raw/kaggle/misrakahmed__vegetable-image-dataset/Vegetable Images/test/Bottle_Gourd/1071.jpg | bầu | bầu | 1.000 | -0.000 |
| 28 | S4-000301 | S4 | data/raw/kaggle/misrakahmed__vegetable-image-dataset/Vegetable Images/test/Bottle_Gourd/1101.jpg | bầu | bầu | 1.000 | -0.000 |
| 29 | S4-000326 | S4 | data/raw/kaggle/misrakahmed__vegetable-image-dataset/Vegetable Images/test/Bottle_Gourd/1126.jpg | bầu | bầu | 1.000 | -0.000 |
| 30 | S4-015984 | S4 | data/raw/kaggle/misrakahmed__vegetable-image-dataset/Vegetable Images/validation/Bottle_Gourd/1384.jpg | bầu | bầu | 1.000 | -0.000 |

## 15 củ cải trắng (n_val=182, S9 trong top: 0)

| # | image_id | bộ | đường dẫn | nhãn | dự đoán | p(nhãn) | loss |
|---|---|---|---|---|---|---|---|
| 1 | S6-016848 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Radish/Radish817.jpg | củ cải trắng | củ cải trắng | 0.960 | 0.041 |
| 2 | S4-017866 | S4 | data/raw/kaggle/misrakahmed__vegetable-image-dataset/Vegetable Images/validation/Radish/1266.jpg | củ cải trắng | củ cải trắng | 0.970 | 0.030 |
| 3 | S6-016153 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Radish/Radish191.jpg | củ cải trắng | củ cải trắng | 0.973 | 0.027 |
| 4 | S4-017803 | S4 | data/raw/kaggle/misrakahmed__vegetable-image-dataset/Vegetable Images/validation/Radish/1203.jpg | củ cải trắng | củ cải trắng | 0.994 | 0.006 |
| 5 | S6-016595 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Radish/Radish59.jpg | củ cải trắng | củ cải trắng | 0.994 | 0.006 |
| 6 | S6-016853 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Radish/Radish821.jpg | củ cải trắng | củ cải trắng | 0.995 | 0.005 |
| 7 | S6-016670 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Radish/Radish657.jpg | củ cải trắng | củ cải trắng | 0.996 | 0.004 |
| 8 | S6-016437 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Radish/Radish447.jpg | củ cải trắng | củ cải trắng | 0.996 | 0.004 |
| 9 | S6-016862 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Radish/Radish83.jpg | củ cải trắng | củ cải trắng | 0.998 | 0.002 |
| 10 | S4-017875 | S4 | data/raw/kaggle/misrakahmed__vegetable-image-dataset/Vegetable Images/validation/Radish/1275.jpg | củ cải trắng | củ cải trắng | 0.999 | 0.001 |
| 11 | S6-016511 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Radish/Radish513.jpg | củ cải trắng | củ cải trắng | 0.999 | 0.001 |
| 12 | S6-016077 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Radish/Radish122.jpg | củ cải trắng | củ cải trắng | 0.999 | 0.001 |
| 13 | S6-016170 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Radish/Radish206.jpg | củ cải trắng | củ cải trắng | 0.999 | 0.001 |
| 14 | S6-016316 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Radish/Radish338.jpg | củ cải trắng | củ cải trắng | 0.999 | 0.001 |
| 15 | S6-016963 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Radish/Radish920.jpg | củ cải trắng | củ cải trắng | 0.999 | 0.001 |
| 16 | S6-016869 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Radish/Radish836.jpg | củ cải trắng | củ cải trắng | 1.000 | 0.000 |
| 17 | S6-016430 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Radish/Radish440.jpg | củ cải trắng | củ cải trắng | 1.000 | 0.000 |
| 18 | S4-002280 | S4 | data/raw/kaggle/misrakahmed__vegetable-image-dataset/Vegetable Images/test/Radish/1080.jpg | củ cải trắng | củ cải trắng | 1.000 | 0.000 |
| 19 | S4-017817 | S4 | data/raw/kaggle/misrakahmed__vegetable-image-dataset/Vegetable Images/validation/Radish/1217.jpg | củ cải trắng | củ cải trắng | 1.000 | 0.000 |
| 20 | S6-016086 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Radish/Radish130.jpg | củ cải trắng | củ cải trắng | 1.000 | 0.000 |
| 21 | S4-017944 | S4 | data/raw/kaggle/misrakahmed__vegetable-image-dataset/Vegetable Images/validation/Radish/1344.jpg | củ cải trắng | củ cải trắng | 1.000 | 0.000 |
| 22 | S6-001166 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/test/Radish/Radish312.jpg | củ cải trắng | củ cải trắng | 1.000 | 0.000 |
| 23 | S6-016301 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Radish/Radish324.jpg | củ cải trắng | củ cải trắng | 1.000 | 0.000 |
| 24 | S4-017905 | S4 | data/raw/kaggle/misrakahmed__vegetable-image-dataset/Vegetable Images/validation/Radish/1305.jpg | củ cải trắng | củ cải trắng | 1.000 | 0.000 |
| 25 | S6-016117 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Radish/Radish159.jpg | củ cải trắng | củ cải trắng | 1.000 | 0.000 |
| 26 | S6-016372 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Radish/Radish389.jpg | củ cải trắng | củ cải trắng | 1.000 | 0.000 |
| 27 | S4-002267 | S4 | data/raw/kaggle/misrakahmed__vegetable-image-dataset/Vegetable Images/test/Radish/1067.jpg | củ cải trắng | củ cải trắng | 1.000 | 0.000 |
| 28 | S6-016502 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Radish/Radish505.jpg | củ cải trắng | củ cải trắng | 1.000 | 0.000 |
| 29 | S6-016603 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Radish/Radish597.jpg | củ cải trắng | củ cải trắng | 1.000 | 0.000 |
| 30 | S4-017829 | S4 | data/raw/kaggle/misrakahmed__vegetable-image-dataset/Vegetable Images/validation/Radish/1229.jpg | củ cải trắng | củ cải trắng | 1.000 | 0.000 |

## 16 khoai lang (n_val=80, S9 trong top: 0)

| # | image_id | bộ | đường dẫn | nhãn | dự đoán | p(nhãn) | loss |
|---|---|---|---|---|---|---|---|
| 1 | S6-018503 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Sweet Potato/Sweet Potato401.jpg | khoai lang | khoai tây | 0.002 | 6.416 |
| 2 | S6-018435 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Sweet Potato/Sweet Potato340.jpg | khoai lang | xoài | 0.002 | 6.338 |
| 3 | S6-018433 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Sweet Potato/Sweet Potato339.jpg | khoai lang | khoai tây | 0.003 | 5.986 |
| 4 | S6-001285 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/test/Sweet Potato/Sweet Potato490.jpg | khoai lang | xoài | 0.012 | 4.396 |
| 5 | S6-018300 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Sweet Potato/Sweet Potato219.jpg | khoai lang | khoai tây | 0.018 | 4.025 |
| 6 | S6-001289 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/test/Sweet Potato/Sweet Potato527.jpg | khoai lang | khoai tây | 0.028 | 3.585 |
| 7 | S6-018446 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Sweet Potato/Sweet Potato350.jpg | khoai lang | khoai tây | 0.031 | 3.482 |
| 8 | S6-018251 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Sweet Potato/Sweet Potato175.jpg | khoai lang | khoai tây | 0.276 | 1.289 |
| 9 | S6-018341 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Sweet Potato/Sweet Potato256.jpg | khoai lang | cà rốt | 0.309 | 1.176 |
| 10 | S6-018302 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Sweet Potato/Sweet Potato220.jpg | khoai lang | khoai lang | 0.341 | 1.075 |
| 11 | S6-018447 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Sweet Potato/Sweet Potato351.jpg | khoai lang | khoai lang | 0.398 | 0.922 |
| 12 | S6-018703 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Sweet Potato/Sweet Potato7.jpg | khoai lang | cà rốt | 0.468 | 0.760 |
| 13 | S6-018421 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Sweet Potato/Sweet Potato328.jpg | khoai lang | khoai lang | 0.590 | 0.527 |
| 14 | S6-018724 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Sweet Potato/Sweet Potato89.jpg | khoai lang | khoai lang | 0.620 | 0.478 |
| 15 | S6-001276 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/test/Sweet Potato/Sweet Potato446.jpg | khoai lang | khoai lang | 0.624 | 0.472 |
| 16 | S6-018294 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Sweet Potato/Sweet Potato213.jpg | khoai lang | khoai lang | 0.812 | 0.208 |
| 17 | S6-018301 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Sweet Potato/Sweet Potato22.jpg | khoai lang | khoai lang | 0.885 | 0.122 |
| 18 | S6-018645 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Sweet Potato/Sweet Potato53.jpg | khoai lang | khoai lang | 0.891 | 0.115 |
| 19 | S6-018451 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Sweet Potato/Sweet Potato355.jpg | khoai lang | khoai lang | 0.905 | 0.100 |
| 20 | S6-018567 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Sweet Potato/Sweet Potato46.jpg | khoai lang | khoai lang | 0.920 | 0.083 |
| 21 | S6-018323 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Sweet Potato/Sweet Potato24.jpg | khoai lang | khoai lang | 0.935 | 0.068 |
| 22 | S6-018267 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Sweet Potato/Sweet Potato19.jpg | khoai lang | khoai lang | 0.940 | 0.062 |
| 23 | S6-018531 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Sweet Potato/Sweet Potato427.jpg | khoai lang | khoai lang | 0.953 | 0.048 |
| 24 | S6-018718 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Sweet Potato/Sweet Potato83.jpg | khoai lang | khoai lang | 0.953 | 0.048 |
| 25 | S6-018349 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Sweet Potato/Sweet Potato263.jpg | khoai lang | khoai lang | 0.955 | 0.046 |
| 26 | S6-018289 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Sweet Potato/Sweet Potato209.jpg | khoai lang | khoai lang | 0.969 | 0.031 |
| 27 | S6-018230 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Sweet Potato/Sweet Potato156.jpg | khoai lang | khoai lang | 0.972 | 0.029 |
| 28 | S6-018425 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Sweet Potato/Sweet Potato331.jpg | khoai lang | khoai lang | 0.978 | 0.022 |
| 29 | S6-018449 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Sweet Potato/Sweet Potato353.jpg | khoai lang | khoai lang | 0.983 | 0.018 |
| 30 | S6-018189 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Sweet Potato/Sweet Potato119.jpg | khoai lang | khoai lang | 0.985 | 0.015 |

## 17 rau muống (n_val=50, S9 trong top: 0)

| # | image_id | bộ | đường dẫn | nhãn | dự đoán | p(nhãn) | loss |
|---|---|---|---|---|---|---|---|
| 1 | S7-002681 | S7 | data/raw/kaggle/jingyazhang97__native-southeast-asian-produce-22-classes-v2/train/train/WaterSpinach/71c007db06c342479daf16479e24e694.jpg | rau muống | ớt | 0.011 | 4.523 |
| 2 | S7-003351 | S7 | data/raw/kaggle/jingyazhang97__native-southeast-asian-produce-22-classes-v2/val/val/WaterSpinach/2f2cd32ceff24f5a92752938c3127520.jpg | rau muống | cà tím | 0.291 | 1.234 |
| 3 | S7-002640 | S7 | data/raw/kaggle/jingyazhang97__native-southeast-asian-produce-22-classes-v2/train/train/WaterSpinach/3e609c760d364a3cbf9b6fc474820602.jpg | rau muống | rau muống | 0.940 | 0.062 |
| 4 | S7-000342 | S7 | data/raw/kaggle/jingyazhang97__native-southeast-asian-produce-22-classes-v2/test/test/WaterSpinach/IMG_0504_bag_wetmart.jpg | rau muống | rau muống | 0.999 | 0.001 |
| 5 | S7-000338 | S7 | data/raw/kaggle/jingyazhang97__native-southeast-asian-produce-22-classes-v2/test/test/WaterSpinach/IMG_0500_bag_wetmart.jpg | rau muống | rau muống | 1.000 | 0.000 |
| 6 | S7-003361 | S7 | data/raw/kaggle/jingyazhang97__native-southeast-asian-produce-22-classes-v2/val/val/WaterSpinach/698ac98d0b3348deb3a2e5bfe69f691e.jpg | rau muống | rau muống | 1.000 | 0.000 |
| 7 | S7-002636 | S7 | data/raw/kaggle/jingyazhang97__native-southeast-asian-produce-22-classes-v2/train/train/WaterSpinach/3857308050f14ae498e361fca5c9b031.jpg | rau muống | rau muống | 1.000 | 0.000 |
| 8 | S7-002726 | S7 | data/raw/kaggle/jingyazhang97__native-southeast-asian-produce-22-classes-v2/train/train/WaterSpinach/b16c15bb4213457fa16006b4790bd4a5.jpg | rau muống | rau muống | 1.000 | 0.000 |
| 9 | S7-002639 | S7 | data/raw/kaggle/jingyazhang97__native-southeast-asian-produce-22-classes-v2/train/train/WaterSpinach/3cb9c992426744b7954bbe4ab9139f8a.jpg | rau muống | rau muống | 1.000 | 0.000 |
| 10 | S7-002760 | S7 | data/raw/kaggle/jingyazhang97__native-southeast-asian-produce-22-classes-v2/train/train/WaterSpinach/df0a0f914dcd47cf9ac8b3997f9e4dc7.jpg | rau muống | rau muống | 1.000 | 0.000 |
| 11 | S7-000355 | S7 | data/raw/kaggle/jingyazhang97__native-southeast-asian-produce-22-classes-v2/test/test/WaterSpinach/WaterSpinach_07_bag_wetmart.jpg | rau muống | rau muống | 1.000 | 0.000 |
| 12 | S7-002606 | S7 | data/raw/kaggle/jingyazhang97__native-southeast-asian-produce-22-classes-v2/train/train/WaterSpinach/0cd257788f3f444a88fcc42eec5975f9.jpg | rau muống | rau muống | 1.000 | 0.000 |
| 13 | S7-002761 | S7 | data/raw/kaggle/jingyazhang97__native-southeast-asian-produce-22-classes-v2/train/train/WaterSpinach/dfa703add301416a87daf9a2f1c042b0.jpg | rau muống | rau muống | 1.000 | 0.000 |
| 14 | S7-003382 | S7 | data/raw/kaggle/jingyazhang97__native-southeast-asian-produce-22-classes-v2/val/val/WaterSpinach/ce52964e9a45437386621a590f674e49.jpg | rau muống | rau muống | 1.000 | 0.000 |
| 15 | S7-002669 | S7 | data/raw/kaggle/jingyazhang97__native-southeast-asian-produce-22-classes-v2/train/train/WaterSpinach/5f0fef613cb546a09b078259a246beb2.jpg | rau muống | rau muống | 1.000 | 0.000 |
| 16 | S7-000353 | S7 | data/raw/kaggle/jingyazhang97__native-southeast-asian-produce-22-classes-v2/test/test/WaterSpinach/WaterSpinach_05_bulk_mart.jpg | rau muống | rau muống | 1.000 | 0.000 |
| 17 | S7-002729 | S7 | data/raw/kaggle/jingyazhang97__native-southeast-asian-produce-22-classes-v2/train/train/WaterSpinach/b9349686e46246848e7eea92b89d2017.jpg | rau muống | rau muống | 1.000 | 0.000 |
| 18 | S7-002645 | S7 | data/raw/kaggle/jingyazhang97__native-southeast-asian-produce-22-classes-v2/train/train/WaterSpinach/4221180574f549e6b04f3325349da870.jpg | rau muống | rau muống | 1.000 | 0.000 |
| 19 | S7-003376 | S7 | data/raw/kaggle/jingyazhang97__native-southeast-asian-produce-22-classes-v2/val/val/WaterSpinach/aef3bd010b6d4871aca9fdc8434806f0.jpg | rau muống | rau muống | 1.000 | 0.000 |
| 20 | S7-002703 | S7 | data/raw/kaggle/jingyazhang97__native-southeast-asian-produce-22-classes-v2/train/train/WaterSpinach/963398f9e0c64accac8e4007e8a29591.jpg | rau muống | rau muống | 1.000 | 0.000 |
| 21 | S7-002778 | S7 | data/raw/kaggle/jingyazhang97__native-southeast-asian-produce-22-classes-v2/train/train/WaterSpinach/fb7ef20de2e1480d926cf8c8ebf4c4a1.jpg | rau muống | rau muống | 1.000 | 0.000 |
| 22 | S7-000347 | S7 | data/raw/kaggle/jingyazhang97__native-southeast-asian-produce-22-classes-v2/test/test/WaterSpinach/IMG_0520_bag_mart.jpg | rau muống | rau muống | 1.000 | 0.000 |
| 23 | S7-003356 | S7 | data/raw/kaggle/jingyazhang97__native-southeast-asian-produce-22-classes-v2/val/val/WaterSpinach/6085f301faf2479e9cafeb72403d34ad.jpg | rau muống | rau muống | 1.000 | 0.000 |
| 24 | S7-002662 | S7 | data/raw/kaggle/jingyazhang97__native-southeast-asian-produce-22-classes-v2/train/train/WaterSpinach/53bdc60b3a8849319481f4783b806ef3.jpg | rau muống | rau muống | 1.000 | 0.000 |
| 25 | S7-003349 | S7 | data/raw/kaggle/jingyazhang97__native-southeast-asian-produce-22-classes-v2/val/val/WaterSpinach/21bf8d6c1de946f0809a1f8e453ae7e6.jpg | rau muống | rau muống | 1.000 | 0.000 |
| 26 | S7-002621 | S7 | data/raw/kaggle/jingyazhang97__native-southeast-asian-produce-22-classes-v2/train/train/WaterSpinach/28238e8555c54a638b967162cea54f94.jpg | rau muống | rau muống | 1.000 | 0.000 |
| 27 | S7-002774 | S7 | data/raw/kaggle/jingyazhang97__native-southeast-asian-produce-22-classes-v2/train/train/WaterSpinach/f5b9cd0eeaa94799bca92ee4e9095c9d.jpg | rau muống | rau muống | 1.000 | 0.000 |
| 28 | S7-002682 | S7 | data/raw/kaggle/jingyazhang97__native-southeast-asian-produce-22-classes-v2/train/train/WaterSpinach/71e34dc4c6244985ba0dab905787e7e8.jpg | rau muống | rau muống | 1.000 | 0.000 |
| 29 | S7-000345 | S7 | data/raw/kaggle/jingyazhang97__native-southeast-asian-produce-22-classes-v2/test/test/WaterSpinach/IMG_0515_bulk_mart.jpg | rau muống | rau muống | 1.000 | -0.000 |
| 30 | S7-000334 | S7 | data/raw/kaggle/jingyazhang97__native-southeast-asian-produce-22-classes-v2/test/test/WaterSpinach/1765292342616_bag_mart.JPG | rau muống | rau muống | 1.000 | -0.000 |

## 18 chuối (n_val=446, S9 trong top: 7)

| # | image_id | bộ | đường dẫn | nhãn | dự đoán | p(nhãn) | loss |
|---|---|---|---|---|---|---|---|
| 1 | S6-001967 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Banana/Banana609.jpg | chuối | xoài | 0.024 | 3.748 |
| 2 | S6-000021 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/test/Banana/Banana548.jpg | chuối | hành tây | 0.071 | 2.651 |
| 3 | S7-001953 | S7 | data/raw/kaggle/jingyazhang97__native-southeast-asian-produce-22-classes-v2/train/train/PisangTanduk/67e6ec2e0c134827b36cf71743ec1c30.jpg | chuối | dưa leo | 0.206 | 1.579 |
| 4 | S9-005230 | S9 | data/raw/kaggle/marquis03__fruits-100/val/banana/656.jpg | chuối | dưa leo | 0.213 | 1.546 |
| 5 | S6-002052 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Banana/Banana686.jpg | chuối | xoài | 0.391 | 0.940 |
| 6 | S9-000162 | S9 | data/raw/kaggle/marquis03__fruits-100/train/banana/361.jpg | chuối | chuối | 0.477 | 0.740 |
| 7 | S6-002065 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Banana/Banana698.jpg | chuối | chuối | 0.517 | 0.660 |
| 8 | S6-002254 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Banana/Banana868.jpg | chuối | chuối | 0.572 | 0.559 |
| 9 | S6-002219 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Banana/Banana836.jpg | chuối | chuối | 0.643 | 0.442 |
| 10 | S7-000011 | S7 | data/raw/kaggle/jingyazhang97__native-southeast-asian-produce-22-classes-v2/test/test/CavendishBanana/Cavendish Banana_11_bag_mart.jpg | chuối | chuối | 0.663 | 0.411 |
| 11 | S6-001994 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Banana/Banana633.jpg | chuối | chuối | 0.733 | 0.310 |
| 12 | S6-002072 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Banana/Banana703.jpg | chuối | chuối | 0.800 | 0.223 |
| 13 | S6-001898 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Banana/Banana547.jpg | chuối | chuối | 0.851 | 0.162 |
| 14 | S6-001988 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Banana/Banana628.jpg | chuối | chuối | 0.866 | 0.143 |
| 15 | S6-002094 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Banana/Banana723.jpg | chuối | chuối | 0.908 | 0.096 |
| 16 | S7-001918 | S7 | data/raw/kaggle/jingyazhang97__native-southeast-asian-produce-22-classes-v2/train/train/PisangTanduk/2d3df49eab2a46d7beeb54e95899f9c3.jpg | chuối | chuối | 0.927 | 0.076 |
| 17 | S7-000154 | S7 | data/raw/kaggle/jingyazhang97__native-southeast-asian-produce-22-classes-v2/test/test/LadyFingerBanana/LadyFingerBanana_09_wrap_mart.jpg | chuối | chuối | 0.930 | 0.073 |
| 18 | S6-002384 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Banana/Banana985.jpg | chuối | chuối | 0.937 | 0.065 |
| 19 | S9-000400 | S9 | data/raw/kaggle/marquis03__fruits-100/train/banana/999.jpg | chuối | chuối | 0.945 | 0.056 |
| 20 | S12-000614 | S12 | data/raw/kaggle/muhriddinmuxiddinov__fruits-and-vegetables-dataset/Fruits_Vegetables_Dataset(12000)/Fruits/FreshBanana/freshBanana (94).png | chuối | chuối | 0.974 | 0.026 |
| 21 | S6-002137 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Banana/Banana762.jpg | chuối | chuối | 0.987 | 0.013 |
| 22 | S12-000498 | S12 | data/raw/kaggle/muhriddinmuxiddinov__fruits-and-vegetables-dataset/Fruits_Vegetables_Dataset(12000)/Fruits/FreshBanana/freshBanana (435).jpg | chuối | chuối | 0.987 | 0.013 |
| 23 | S9-000233 | S9 | data/raw/kaggle/marquis03__fruits-100/train/banana/534.jpg | chuối | chuối | 0.988 | 0.012 |
| 24 | S9-000284 | S9 | data/raw/kaggle/marquis03__fruits-100/train/banana/680.jpg | chuối | chuối | 0.990 | 0.010 |
| 25 | S6-000035 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/test/Banana/Banana763.jpg | chuối | chuối | 0.991 | 0.009 |
| 26 | S9-005239 | S9 | data/raw/kaggle/marquis03__fruits-100/val/banana/828.jpg | chuối | chuối | 0.992 | 0.008 |
| 27 | S6-002297 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Banana/Banana906.jpg | chuối | chuối | 0.994 | 0.006 |
| 28 | S6-000040 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/test/Banana/Banana819.jpg | chuối | chuối | 0.994 | 0.006 |
| 29 | S7-001939 | S7 | data/raw/kaggle/jingyazhang97__native-southeast-asian-produce-22-classes-v2/train/train/PisangTanduk/51154b42d84c4fb7994985916e71a21c.jpg | chuối | chuối | 0.994 | 0.006 |
| 30 | S9-000363 | S9 | data/raw/kaggle/marquis03__fruits-100/train/banana/908.jpg | chuối | chuối | 0.995 | 0.005 |

## 19 cam (n_val=178, S9 trong top: 0)

| # | image_id | bộ | đường dẫn | nhãn | dự đoán | p(nhãn) | loss |
|---|---|---|---|---|---|---|---|
| 1 | S6-013322 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Orange/Orange168.jpg | cam | khoai lang | 0.001 | 6.528 |
| 2 | S6-013762 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Orange/Orange564.jpg | cam | cà rốt | 0.023 | 3.752 |
| 3 | S6-013538 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Orange/Orange362.jpg | cam | khoai lang | 0.177 | 1.732 |
| 4 | S6-013773 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Orange/Orange574.jpg | cam | đu đủ | 0.204 | 1.588 |
| 5 | S6-013767 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Orange/Orange569.jpg | cam | khoai lang | 0.361 | 1.019 |
| 6 | S12-001618 | S12 | data/raw/kaggle/muhriddinmuxiddinov__fruits-and-vegetables-dataset/Fruits_Vegetables_Dataset(12000)/Fruits/FreshOrange/freshOrange (274).jpg | cam | cam | 0.503 | 0.687 |
| 7 | S6-013578 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Orange/Orange399.jpg | cam | cam | 0.680 | 0.386 |
| 8 | S12-001534 | S12 | data/raw/kaggle/muhriddinmuxiddinov__fruits-and-vegetables-dataset/Fruits_Vegetables_Dataset(12000)/Fruits/FreshOrange/freshOrange (236).jpg | cam | cam | 0.730 | 0.315 |
| 9 | S6-013526 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Orange/Orange351.jpg | cam | cam | 0.770 | 0.262 |
| 10 | S6-013751 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Orange/Orange554.jpeg | cam | cam | 0.837 | 0.178 |
| 11 | S6-013607 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Orange/Orange424.jpg | cam | cam | 0.891 | 0.115 |
| 12 | S6-013769 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Orange/Orange570.jpg | cam | cam | 0.915 | 0.089 |
| 13 | S6-013545 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Orange/Orange369.jpg | cam | cam | 0.965 | 0.035 |
| 14 | S6-013318 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Orange/Orange164.jpg | cam | cam | 0.984 | 0.016 |
| 15 | S6-013574 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Orange/Orange395.jpg | cam | cam | 0.985 | 0.015 |
| 16 | S12-001760 | S12 | data/raw/kaggle/muhriddinmuxiddinov__fruits-and-vegetables-dataset/Fruits_Vegetables_Dataset(12000)/Fruits/FreshOrange/freshOrange (63).png | cam | cam | 0.989 | 0.011 |
| 17 | S6-013247 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Orange/Orange10.jpg | cam | cam | 0.995 | 0.005 |
| 18 | S6-013732 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Orange/Orange537.jpg | cam | cam | 0.997 | 0.003 |
| 19 | S12-001694 | S12 | data/raw/kaggle/muhriddinmuxiddinov__fruits-and-vegetables-dataset/Fruits_Vegetables_Dataset(12000)/Fruits/FreshOrange/freshOrange (33).png | cam | cam | 0.998 | 0.002 |
| 20 | S6-013298 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Orange/Orange146.jpg | cam | cam | 0.999 | 0.001 |
| 21 | S6-013761 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Orange/Orange563.jpg | cam | cam | 0.999 | 0.001 |
| 22 | S6-013296 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Orange/Orange144.jpg | cam | cam | 1.000 | 0.000 |
| 23 | S6-013610 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Orange/Orange427.jpg | cam | cam | 1.000 | 0.000 |
| 24 | S6-000939 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/test/Orange/Orange479.jpg | cam | cam | 1.000 | 0.000 |
| 25 | S12-001685 | S12 | data/raw/kaggle/muhriddinmuxiddinov__fruits-and-vegetables-dataset/Fruits_Vegetables_Dataset(12000)/Fruits/FreshOrange/freshOrange (304).png | cam | cam | 1.000 | 0.000 |
| 26 | S12-001467 | S12 | data/raw/kaggle/muhriddinmuxiddinov__fruits-and-vegetables-dataset/Fruits_Vegetables_Dataset(12000)/Fruits/FreshOrange/freshOrange (205).png | cam | cam | 1.000 | 0.000 |
| 27 | S12-001481 | S12 | data/raw/kaggle/muhriddinmuxiddinov__fruits-and-vegetables-dataset/Fruits_Vegetables_Dataset(12000)/Fruits/FreshOrange/freshOrange (211).png | cam | cam | 1.000 | 0.000 |
| 28 | S6-013499 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Orange/Orange327.jpg | cam | cam | 1.000 | 0.000 |
| 29 | S12-001806 | S12 | data/raw/kaggle/muhriddinmuxiddinov__fruits-and-vegetables-dataset/Fruits_Vegetables_Dataset(12000)/Fruits/FreshOrange/freshOrange (84).png | cam | cam | 1.000 | 0.000 |
| 30 | S12-001484 | S12 | data/raw/kaggle/muhriddinmuxiddinov__fruits-and-vegetables-dataset/Fruits_Vegetables_Dataset(12000)/Fruits/FreshOrange/freshOrange (213).jpg | cam | cam | 1.000 | 0.000 |

## 20 xoài (n_val=344, S9 trong top: 12)

| # | image_id | bộ | đường dẫn | nhãn | dự đoán | p(nhãn) | loss |
|---|---|---|---|---|---|---|---|
| 1 | S6-000819 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/test/Mango/Mango24.jpg | xoài | hành tây | 0.000 | 10.305 |
| 2 | S9-003952 | S9 | data/raw/kaggle/marquis03__fruits-100/train/mango/89.jpg | xoài | dưa leo | 0.005 | 5.334 |
| 3 | S9-003637 | S9 | data/raw/kaggle/marquis03__fruits-100/train/mango/147.jpg | xoài | khổ qua | 0.009 | 4.755 |
| 4 | S6-012489 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Mango/Mango493.jpg | xoài | đu đủ | 0.009 | 4.663 |
| 5 | S6-000822 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/test/Mango/Mango30.jpg | xoài | cà rốt | 0.010 | 4.643 |
| 6 | S9-003676 | S9 | data/raw/kaggle/marquis03__fruits-100/train/mango/248.jpg | xoài | mít | 0.010 | 4.580 |
| 7 | S9-003603 | S9 | data/raw/kaggle/marquis03__fruits-100/train/mango/10.jpg | xoài | ổi | 0.019 | 3.982 |
| 8 | S9-003667 | S9 | data/raw/kaggle/marquis03__fruits-100/train/mango/221.jpg | xoài | nhãn | 0.053 | 2.932 |
| 9 | S9-003847 | S9 | data/raw/kaggle/marquis03__fruits-100/train/mango/658.jpg | xoài | bí đỏ | 0.057 | 2.867 |
| 10 | S6-012299 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Mango/Mango321.jpg | xoài | đu đủ | 0.088 | 2.435 |
| 11 | S6-012277 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Mango/Mango301.jpg | xoài | đu đủ | 0.151 | 1.893 |
| 12 | S9-003656 | S9 | data/raw/kaggle/marquis03__fruits-100/train/mango/190.jpg | xoài | đu đủ | 0.183 | 1.697 |
| 13 | S6-012331 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Mango/Mango350.jpg | xoài | cam | 0.208 | 1.569 |
| 14 | S6-012374 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Mango/Mango39.jpg | xoài | cam | 0.223 | 1.503 |
| 15 | S9-003755 | S9 | data/raw/kaggle/marquis03__fruits-100/train/mango/44.jpg | xoài | ổi | 0.327 | 1.119 |
| 16 | S9-003650 | S9 | data/raw/kaggle/marquis03__fruits-100/train/mango/182.jpg | xoài | đu đủ | 0.371 | 0.993 |
| 17 | S7-000837 | S7 | data/raw/kaggle/jingyazhang97__native-southeast-asian-produce-22-classes-v2/train/train/GoldenMango/ab5b656556cf4b0ab92fa42205119863.jpg | xoài | xoài | 0.398 | 0.922 |
| 18 | S9-003691 | S9 | data/raw/kaggle/marquis03__fruits-100/train/mango/297.jpg | xoài | xoài | 0.441 | 0.818 |
| 19 | S6-012084 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Mango/Mango128.jpg | xoài | đu đủ | 0.455 | 0.788 |
| 20 | S7-000058 | S7 | data/raw/kaggle/jingyazhang97__native-southeast-asian-produce-22-classes-v2/test/test/GoldenMango/GoldenMango_11_bulk_wetmart.jpg | xoài | xoài | 0.534 | 0.628 |
| 21 | S9-003987 | S9 | data/raw/kaggle/marquis03__fruits-100/train/mango/976.jpg | xoài | xoài | 0.550 | 0.598 |
| 22 | S7-000976 | S7 | data/raw/kaggle/jingyazhang97__native-southeast-asian-produce-22-classes-v2/train/train/GreenMango/70f8c445339648babc172082004e7c73.jpg | xoài | xoài | 0.650 | 0.431 |
| 23 | S12-000814 | S12 | data/raw/kaggle/muhriddinmuxiddinov__fruits-and-vegetables-dataset/Fruits_Vegetables_Dataset(12000)/Fruits/FreshMango/freshMango (184).png | xoài | xoài | 0.694 | 0.365 |
| 24 | S7-000108 | S7 | data/raw/kaggle/jingyazhang97__native-southeast-asian-produce-22-classes-v2/test/test/GreenMango/GreenMango_32_bulk_mart.jpg | xoài | xoài | 0.720 | 0.329 |
| 25 | S6-012609 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Mango/Mango600.jpg | xoài | xoài | 0.723 | 0.324 |
| 26 | S12-001221 | S12 | data/raw/kaggle/muhriddinmuxiddinov__fruits-and-vegetables-dataset/Fruits_Vegetables_Dataset(12000)/Fruits/FreshMango/freshMango (95).png | xoài | xoài | 0.775 | 0.256 |
| 27 | S12-000838 | S12 | data/raw/kaggle/muhriddinmuxiddinov__fruits-and-vegetables-dataset/Fruits_Vegetables_Dataset(12000)/Fruits/FreshMango/freshMango (195).png | xoài | xoài | 0.778 | 0.251 |
| 28 | S9-003666 | S9 | data/raw/kaggle/marquis03__fruits-100/train/mango/218.jpg | xoài | xoài | 0.811 | 0.210 |
| 29 | S7-001046 | S7 | data/raw/kaggle/jingyazhang97__native-southeast-asian-produce-22-classes-v2/train/train/GreenMango/d72c022fe9144db08c872552f25b2b21.jpg | xoài | xoài | 0.832 | 0.184 |
| 30 | S7-000753 | S7 | data/raw/kaggle/jingyazhang97__native-southeast-asian-produce-22-classes-v2/train/train/GoldenMango/3d94acab304b41058ca049db2d2cecfb.jpg | xoài | xoài | 0.853 | 0.159 |

## 21 dưa hấu (n_val=76, S9 trong top: 0)

| # | image_id | bộ | đường dẫn | nhãn | dự đoán | p(nhãn) | loss |
|---|---|---|---|---|---|---|---|
| 1 | S6-019746 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Watermelon/Watermelon261.jpg | dưa hấu | xoài | 0.038 | 3.271 |
| 2 | S6-001375 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/test/Watermelon/Watermelon321.jpg | dưa hấu | dưa hấu | 0.809 | 0.212 |
| 3 | S6-020183 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Watermelon/Watermelon81.jpg | dưa hấu | dưa hấu | 0.843 | 0.171 |
| 4 | S6-019606 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Watermelon/Watermelon135.jpg | dưa hấu | dưa hấu | 0.926 | 0.077 |
| 5 | S6-020178 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Watermelon/Watermelon77.jpg | dưa hấu | dưa hấu | 0.952 | 0.049 |
| 6 | S6-020186 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Watermelon/Watermelon84.JPG | dưa hấu | dưa hấu | 0.969 | 0.031 |
| 7 | S6-001384 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/test/Watermelon/Watermelon446.jpg | dưa hấu | dưa hấu | 0.971 | 0.029 |
| 8 | S6-019572 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Watermelon/Watermelon104.jpg | dưa hấu | dưa hấu | 0.994 | 0.006 |
| 9 | S6-019630 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Watermelon/Watermelon157.jpg | dưa hấu | dưa hấu | 0.995 | 0.005 |
| 10 | S6-019748 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Watermelon/Watermelon263.jpg | dưa hấu | dưa hấu | 0.998 | 0.002 |
| 11 | S6-019618 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Watermelon/Watermelon146.jpg | dưa hấu | dưa hấu | 0.998 | 0.002 |
| 12 | S6-019835 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Watermelon/Watermelon341.jpg | dưa hấu | dưa hấu | 0.999 | 0.001 |
| 13 | S6-019894 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Watermelon/Watermelon395.jpg | dưa hấu | dưa hấu | 1.000 | 0.000 |
| 14 | S6-019933 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Watermelon/Watermelon43.jpg | dưa hấu | dưa hấu | 1.000 | 0.000 |
| 15 | S6-019876 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Watermelon/Watermelon379.jpg | dưa hấu | dưa hấu | 1.000 | 0.000 |
| 16 | S6-020087 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Watermelon/Watermelon569.jpg | dưa hấu | dưa hấu | 1.000 | 0.000 |
| 17 | S6-019931 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Watermelon/Watermelon428.jpg | dưa hấu | dưa hấu | 1.000 | 0.000 |
| 18 | S6-019632 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Watermelon/Watermelon159.jpg | dưa hấu | dưa hấu | 1.000 | 0.000 |
| 19 | S6-019584 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Watermelon/Watermelon115.jpg | dưa hấu | dưa hấu | 1.000 | 0.000 |
| 20 | S6-020112 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Watermelon/Watermelon591.jpg | dưa hấu | dưa hấu | 1.000 | 0.000 |
| 21 | S6-019583 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Watermelon/Watermelon114.jpg | dưa hấu | dưa hấu | 1.000 | 0.000 |
| 22 | S6-020034 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Watermelon/Watermelon520.jpg | dưa hấu | dưa hấu | 1.000 | 0.000 |
| 23 | S6-020142 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Watermelon/Watermelon62.jpg | dưa hấu | dưa hấu | 1.000 | 0.000 |
| 24 | S6-019997 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Watermelon/Watermelon488.jpg | dưa hấu | dưa hấu | 1.000 | 0.000 |
| 25 | S6-020028 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Watermelon/Watermelon515.jpg | dưa hấu | dưa hấu | 1.000 | 0.000 |
| 26 | S6-020131 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Watermelon/Watermelon608.jpg | dưa hấu | dưa hấu | 1.000 | 0.000 |
| 27 | S6-020042 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Watermelon/Watermelon528.jpg | dưa hấu | dưa hấu | 1.000 | 0.000 |
| 28 | S6-019595 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Watermelon/Watermelon125.jpg | dưa hấu | dưa hấu | 1.000 | 0.000 |
| 29 | S6-019569 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Watermelon/Watermelon101.jpg | dưa hấu | dưa hấu | 1.000 | 0.000 |
| 30 | S6-019902 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Watermelon/Watermelon401.jpg | dưa hấu | dưa hấu | 1.000 | 0.000 |

## 22 thanh long (n_val=120, S9 trong top: 24)

| # | image_id | bộ | đường dẫn | nhãn | dự đoán | p(nhãn) | loss |
|---|---|---|---|---|---|---|---|
| 1 | S9-001002 | S9 | data/raw/kaggle/marquis03__fruits-100/train/dragonfruit/523.jpg | thanh long | chuối | 0.074 | 2.599 |
| 2 | S9-001152 | S9 | data/raw/kaggle/marquis03__fruits-100/train/dragonfruit/865.jpg | thanh long | dứa | 0.107 | 2.237 |
| 3 | S6-007491 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Dragon Fruit/Dragon Fruit171.jpg | thanh long | xoài | 0.110 | 2.206 |
| 4 | S9-000920 | S9 | data/raw/kaggle/marquis03__fruits-100/train/dragonfruit/344.jpg | thanh long | thanh long | 0.383 | 0.959 |
| 5 | S6-007697 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Dragon Fruit/Dragon Fruit357.jpg | thanh long | thanh long | 0.579 | 0.547 |
| 6 | S9-001031 | S9 | data/raw/kaggle/marquis03__fruits-100/train/dragonfruit/593.jpg | thanh long | thanh long | 0.828 | 0.189 |
| 7 | S9-001184 | S9 | data/raw/kaggle/marquis03__fruits-100/train/dragonfruit/951.jpg | thanh long | thanh long | 0.988 | 0.012 |
| 8 | S9-000980 | S9 | data/raw/kaggle/marquis03__fruits-100/train/dragonfruit/477.jpg | thanh long | thanh long | 0.989 | 0.011 |
| 9 | S9-000890 | S9 | data/raw/kaggle/marquis03__fruits-100/train/dragonfruit/281.jpg | thanh long | thanh long | 0.990 | 0.010 |
| 10 | S9-001177 | S9 | data/raw/kaggle/marquis03__fruits-100/train/dragonfruit/939.jpg | thanh long | thanh long | 0.991 | 0.010 |
| 11 | S9-005307 | S9 | data/raw/kaggle/marquis03__fruits-100/val/dragonfruit/209.jpg | thanh long | thanh long | 0.992 | 0.008 |
| 12 | S9-000866 | S9 | data/raw/kaggle/marquis03__fruits-100/train/dragonfruit/238.jpg | thanh long | thanh long | 0.998 | 0.002 |
| 13 | S9-000998 | S9 | data/raw/kaggle/marquis03__fruits-100/train/dragonfruit/515.jpg | thanh long | thanh long | 0.999 | 0.001 |
| 14 | S9-001019 | S9 | data/raw/kaggle/marquis03__fruits-100/train/dragonfruit/561.jpg | thanh long | thanh long | 0.999 | 0.001 |
| 15 | S9-000809 | S9 | data/raw/kaggle/marquis03__fruits-100/train/dragonfruit/1016.jpg | thanh long | thanh long | 1.000 | 0.000 |
| 16 | S9-000972 | S9 | data/raw/kaggle/marquis03__fruits-100/train/dragonfruit/464.jpg | thanh long | thanh long | 1.000 | 0.000 |
| 17 | S9-001157 | S9 | data/raw/kaggle/marquis03__fruits-100/train/dragonfruit/883.jpg | thanh long | thanh long | 1.000 | 0.000 |
| 18 | S9-000973 | S9 | data/raw/kaggle/marquis03__fruits-100/train/dragonfruit/465.jpg | thanh long | thanh long | 1.000 | 0.000 |
| 19 | S9-000844 | S9 | data/raw/kaggle/marquis03__fruits-100/train/dragonfruit/177.jpg | thanh long | thanh long | 1.000 | 0.000 |
| 20 | S9-001161 | S9 | data/raw/kaggle/marquis03__fruits-100/train/dragonfruit/892.jpg | thanh long | thanh long | 1.000 | 0.000 |
| 21 | S9-001046 | S9 | data/raw/kaggle/marquis03__fruits-100/train/dragonfruit/63.jpg | thanh long | thanh long | 1.000 | 0.000 |
| 22 | S9-001011 | S9 | data/raw/kaggle/marquis03__fruits-100/train/dragonfruit/540.jpg | thanh long | thanh long | 1.000 | 0.000 |
| 23 | S6-007658 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Dragon Fruit/Dragon Fruit321.jpg | thanh long | thanh long | 1.000 | 0.000 |
| 24 | S6-007891 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Dragon Fruit/Dragon Fruit81.jpg | thanh long | thanh long | 1.000 | 0.000 |
| 25 | S9-000968 | S9 | data/raw/kaggle/marquis03__fruits-100/train/dragonfruit/46.jpg | thanh long | thanh long | 1.000 | 0.000 |
| 26 | S9-001013 | S9 | data/raw/kaggle/marquis03__fruits-100/train/dragonfruit/547.jpg | thanh long | thanh long | 1.000 | 0.000 |
| 27 | S9-001052 | S9 | data/raw/kaggle/marquis03__fruits-100/train/dragonfruit/647.jpg | thanh long | thanh long | 1.000 | 0.000 |
| 28 | S6-007837 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Dragon Fruit/Dragon Fruit483.jpg | thanh long | thanh long | 1.000 | 0.000 |
| 29 | S6-007884 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Dragon Fruit/Dragon Fruit75.jpg | thanh long | thanh long | 1.000 | 0.000 |
| 30 | S9-000964 | S9 | data/raw/kaggle/marquis03__fruits-100/train/dragonfruit/447.jpg | thanh long | thanh long | 1.000 | 0.000 |

## 23 dứa (n_val=128, S9 trong top: 17)

| # | image_id | bộ | đường dẫn | nhãn | dự đoán | p(nhãn) | loss |
|---|---|---|---|---|---|---|---|
| 1 | S6-014568 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Pineapple/Pineapple311.jpg | dứa | mít | 0.180 | 1.713 |
| 2 | S9-004725 | S9 | data/raw/kaggle/marquis03__fruits-100/train/pineapple/82.jpg | dứa | ớt | 0.218 | 1.525 |
| 3 | S9-004433 | S9 | data/raw/kaggle/marquis03__fruits-100/train/pineapple/160.jpg | dứa | mít | 0.270 | 1.308 |
| 4 | S9-004428 | S9 | data/raw/kaggle/marquis03__fruits-100/train/pineapple/15.jpg | dứa | dứa | 0.649 | 0.432 |
| 5 | S9-004432 | S9 | data/raw/kaggle/marquis03__fruits-100/train/pineapple/157.jpg | dứa | dứa | 0.755 | 0.282 |
| 6 | S6-014415 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Pineapple/Pineapple174.jpg | dứa | dứa | 0.766 | 0.266 |
| 7 | S9-004599 | S9 | data/raw/kaggle/marquis03__fruits-100/train/pineapple/539.jpg | dứa | dứa | 0.841 | 0.173 |
| 8 | S9-004415 | S9 | data/raw/kaggle/marquis03__fruits-100/train/pineapple/122.jpg | dứa | dứa | 0.887 | 0.120 |
| 9 | S9-004702 | S9 | data/raw/kaggle/marquis03__fruits-100/train/pineapple/755.jpg | dứa | dứa | 0.941 | 0.061 |
| 10 | S9-004587 | S9 | data/raw/kaggle/marquis03__fruits-100/train/pineapple/503.jpg | dứa | dứa | 0.994 | 0.006 |
| 11 | S6-014797 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Pineapple/Pineapple518.jpg | dứa | dứa | 0.996 | 0.004 |
| 12 | S9-004445 | S9 | data/raw/kaggle/marquis03__fruits-100/train/pineapple/19.jpg | dứa | dứa | 0.998 | 0.002 |
| 13 | S6-014368 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Pineapple/Pineapple131.png | dứa | dứa | 1.000 | 0.000 |
| 14 | S6-001007 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/test/Pineapple/Pineapple128.jpg | dứa | dứa | 1.000 | 0.000 |
| 15 | S6-014700 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Pineapple/Pineapple430.jpg | dứa | dứa | 1.000 | 0.000 |
| 16 | S6-014361 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Pineapple/Pineapple125.jpg | dứa | dứa | 1.000 | 0.000 |
| 17 | S9-004640 | S9 | data/raw/kaggle/marquis03__fruits-100/train/pineapple/639.jpg | dứa | dứa | 1.000 | 0.000 |
| 18 | S6-001044 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/test/Pineapple/Pineapple510.jpg | dứa | dứa | 1.000 | 0.000 |
| 19 | S6-014488 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Pineapple/Pineapple24.jpg | dứa | dứa | 1.000 | 0.000 |
| 20 | S9-004569 | S9 | data/raw/kaggle/marquis03__fruits-100/train/pineapple/468.jpg | dứa | dứa | 1.000 | 0.000 |
| 21 | S6-014864 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Pineapple/Pineapple579.jpg | dứa | dứa | 1.000 | 0.000 |
| 22 | S9-005785 | S9 | data/raw/kaggle/marquis03__fruits-100/val/pineapple/629.jpg | dứa | dứa | 1.000 | 0.000 |
| 23 | S6-014521 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Pineapple/Pineapple27.jpg | dứa | dứa | 1.000 | 0.000 |
| 24 | S9-004701 | S9 | data/raw/kaggle/marquis03__fruits-100/train/pineapple/754.jpg | dứa | dứa | 1.000 | 0.000 |
| 25 | S6-014778 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Pineapple/Pineapple500.jpg | dứa | dứa | 1.000 | 0.000 |
| 26 | S9-004750 | S9 | data/raw/kaggle/marquis03__fruits-100/train/pineapple/880.jpg | dứa | dứa | 1.000 | 0.000 |
| 27 | S9-004436 | S9 | data/raw/kaggle/marquis03__fruits-100/train/pineapple/166.jpg | dứa | dứa | 1.000 | 0.000 |
| 28 | S9-004627 | S9 | data/raw/kaggle/marquis03__fruits-100/train/pineapple/605.jpg | dứa | dứa | 1.000 | 0.000 |
| 29 | S9-004796 | S9 | data/raw/kaggle/marquis03__fruits-100/train/pineapple/987.jpg | dứa | dứa | 1.000 | 0.000 |
| 30 | S6-014757 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Pineapple/Pineapple482.jpg | dứa | dứa | 1.000 | 0.000 |

## 24 đu đủ (n_val=280, S9 trong top: 12)

| # | image_id | bộ | đường dẫn | nhãn | dự đoán | p(nhãn) | loss |
|---|---|---|---|---|---|---|---|
| 1 | S6-014097 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Papaya/Papaya338.jpg | đu đủ | khoai tây | 0.000 | 15.559 |
| 2 | S9-005736 | S9 | data/raw/kaggle/marquis03__fruits-100/val/papaya/776.jpg | đu đủ | xoài | 0.000 | 11.633 |
| 3 | S9-004251 | S9 | data/raw/kaggle/marquis03__fruits-100/train/papaya/63.jpg | đu đủ | ổi | 0.002 | 6.125 |
| 4 | S9-004209 | S9 | data/raw/kaggle/marquis03__fruits-100/train/papaya/532.jpg | đu đủ | dưa leo | 0.005 | 5.286 |
| 5 | S6-014122 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Papaya/Papaya360.jpg | đu đủ | dưa leo | 0.008 | 4.776 |
| 6 | S9-004105 | S9 | data/raw/kaggle/marquis03__fruits-100/train/papaya/317.jpg | đu đủ | ổi | 0.010 | 4.654 |
| 7 | S9-004261 | S9 | data/raw/kaggle/marquis03__fruits-100/train/papaya/650.jpg | đu đủ | xoài | 0.013 | 4.368 |
| 8 | S9-005739 | S9 | data/raw/kaggle/marquis03__fruits-100/val/papaya/847.jpg | đu đủ | nhãn | 0.017 | 4.053 |
| 9 | S9-005721 | S9 | data/raw/kaggle/marquis03__fruits-100/val/papaya/480.jpg | đu đủ | ổi | 0.064 | 2.754 |
| 10 | S4-010640 | S4 | data/raw/kaggle/misrakahmed__vegetable-image-dataset/Vegetable Images/train/Papaya/0040.jpg | đu đủ | cà tím | 0.070 | 2.659 |
| 11 | S4-017219 | S4 | data/raw/kaggle/misrakahmed__vegetable-image-dataset/Vegetable Images/validation/Papaya/1016.jpg | đu đủ | dưa leo | 0.080 | 2.530 |
| 12 | S6-014165 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Papaya/Papaya4.jpg | đu đủ | dưa hấu | 0.138 | 1.980 |
| 13 | S9-004028 | S9 | data/raw/kaggle/marquis03__fruits-100/train/papaya/142.jpg | đu đủ | xoài | 0.277 | 1.282 |
| 14 | S9-004399 | S9 | data/raw/kaggle/marquis03__fruits-100/train/papaya/997.jpg | đu đủ | khoai tây | 0.294 | 1.222 |
| 15 | S6-014098 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Papaya/Papaya339.jpg | đu đủ | đu đủ | 0.413 | 0.885 |
| 16 | S6-000956 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/test/Papaya/Papaya153.jpg | đu đủ | xoài | 0.418 | 0.872 |
| 17 | S6-000996 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/test/Papaya/Papaya70.jpg | đu đủ | xoài | 0.463 | 0.771 |
| 18 | S6-000975 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/test/Papaya/Papaya353.jpg | đu đủ | đu đủ | 0.755 | 0.281 |
| 19 | S9-004341 | S9 | data/raw/kaggle/marquis03__fruits-100/train/papaya/835.jpg | đu đủ | đu đủ | 0.762 | 0.271 |
| 20 | S6-014091 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Papaya/Papaya332.jpg | đu đủ | đu đủ | 0.831 | 0.185 |
| 21 | S9-004233 | S9 | data/raw/kaggle/marquis03__fruits-100/train/papaya/585.jpg | đu đủ | đu đủ | 0.850 | 0.162 |
| 22 | S6-014012 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Papaya/Papaya261.jpg | đu đủ | đu đủ | 0.865 | 0.145 |
| 23 | S9-004356 | S9 | data/raw/kaggle/marquis03__fruits-100/train/papaya/884.jpg | đu đủ | đu đủ | 0.877 | 0.131 |
| 24 | S6-013987 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Papaya/Papaya239.jpg | đu đủ | đu đủ | 0.881 | 0.127 |
| 25 | S6-014116 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Papaya/Papaya355.jpg | đu đủ | đu đủ | 0.890 | 0.116 |
| 26 | S6-014125 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Papaya/Papaya363.jpg | đu đủ | đu đủ | 0.895 | 0.111 |
| 27 | S6-014236 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Papaya/Papaya463.jpg | đu đủ | đu đủ | 0.913 | 0.091 |
| 28 | S6-013911 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Papaya/Papaya170.jpg | đu đủ | đu đủ | 0.927 | 0.076 |
| 29 | S4-010742 | S4 | data/raw/kaggle/misrakahmed__vegetable-image-dataset/Vegetable Images/train/Papaya/0142.jpg | đu đủ | đu đủ | 0.939 | 0.063 |
| 30 | S6-014216 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Papaya/Papaya445.jpg | đu đủ | đu đủ | 0.951 | 0.050 |

## 25 ổi (n_val=206, S9 trong top: 3)

| # | image_id | bộ | đường dẫn | nhãn | dự đoán | p(nhãn) | loss |
|---|---|---|---|---|---|---|---|
| 1 | S6-008761 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Guava/Guava309.jpg | ổi | xoài | 0.000 | 8.681 |
| 2 | S6-008645 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Guava/Guava204.jpg | ổi | mít | 0.052 | 2.950 |
| 3 | S6-008986 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Guava/Guava511.jpg | ổi | xoài | 0.463 | 0.770 |
| 4 | S6-008507 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Guava/Guava1001.jpg | ổi | ổi | 0.568 | 0.565 |
| 5 | S7-002961 | S7 | data/raw/kaggle/jingyazhang97__native-southeast-asian-produce-22-classes-v2/val/val/Guava/0ddac8c7ab304b9b88ed5d9705a8a81b.jpg | ổi | ổi | 0.663 | 0.411 |
| 6 | S9-005470 | S9 | data/raw/kaggle/marquis03__fruits-100/val/guava/499.jpg | ổi | ổi | 0.722 | 0.326 |
| 7 | S6-008550 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Guava/Guava119.jpg | ổi | ổi | 0.765 | 0.268 |
| 8 | S9-002089 | S9 | data/raw/kaggle/marquis03__fruits-100/train/guava/280.jpg | ổi | ổi | 0.803 | 0.219 |
| 9 | S6-008764 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Guava/Guava311.jpg | ổi | ổi | 0.815 | 0.204 |
| 10 | S6-008576 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Guava/Guava142.jpg | ổi | ổi | 0.849 | 0.164 |
| 11 | S6-009104 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Guava/Guava618.jpg | ổi | ổi | 0.909 | 0.095 |
| 12 | S9-002104 | S9 | data/raw/kaggle/marquis03__fruits-100/train/guava/325.jpg | ổi | ổi | 0.918 | 0.086 |
| 13 | S6-008580 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Guava/Guava146.jpg | ổi | ổi | 0.962 | 0.038 |
| 14 | S6-009411 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Guava/Guava895.jpg | ổi | ổi | 0.971 | 0.029 |
| 15 | S6-008705 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Guava/Guava259.jpg | ổi | ổi | 0.981 | 0.020 |
| 16 | S6-009445 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Guava/Guava925.jpg | ổi | ổi | 0.985 | 0.015 |
| 17 | S7-002985 | S7 | data/raw/kaggle/jingyazhang97__native-southeast-asian-produce-22-classes-v2/val/val/Guava/8f21e7e3f1c949e98bf83d8839c353ef.jpg | ổi | ổi | 0.990 | 0.010 |
| 18 | S6-008950 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Guava/Guava48.jpg | ổi | ổi | 0.990 | 0.010 |
| 19 | S6-009241 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Guava/Guava741.jpg | ổi | ổi | 0.991 | 0.009 |
| 20 | S6-009045 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Guava/Guava565.jpg | ổi | ổi | 0.991 | 0.009 |
| 21 | S7-001083 | S7 | data/raw/kaggle/jingyazhang97__native-southeast-asian-produce-22-classes-v2/train/train/Guava/1835d0e085f84606888c02b44dfa33b1.jpg | ổi | ổi | 0.992 | 0.008 |
| 22 | S6-008867 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Guava/Guava404.jpg | ổi | ổi | 0.993 | 0.007 |
| 23 | S6-009212 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Guava/Guava715.jpg | ổi | ổi | 0.994 | 0.006 |
| 24 | S7-001172 | S7 | data/raw/kaggle/jingyazhang97__native-southeast-asian-produce-22-classes-v2/train/train/Guava/85482b07273f4d50afb54f393555e957.jpg | ổi | ổi | 0.994 | 0.006 |
| 25 | S6-008720 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Guava/Guava272.jpg | ổi | ổi | 0.994 | 0.006 |
| 26 | S6-008815 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Guava/Guava358.jpg | ổi | ổi | 0.995 | 0.005 |
| 27 | S6-009437 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Guava/Guava918.jpg | ổi | ổi | 0.996 | 0.004 |
| 28 | S6-008601 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Guava/Guava165.jpg | ổi | ổi | 0.996 | 0.004 |
| 29 | S6-009296 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Guava/Guava791.jpg | ổi | ổi | 0.997 | 0.003 |
| 30 | S6-008637 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Guava/Guava198.jpg | ổi | ổi | 0.998 | 0.002 |

## 26 chôm chôm (n_val=250, S9 trong top: 3)

| # | image_id | bộ | đường dẫn | nhãn | dự đoán | p(nhãn) | loss |
|---|---|---|---|---|---|---|---|
| 1 | S7-000247 | S7 | data/raw/kaggle/jingyazhang97__native-southeast-asian-produce-22-classes-v2/test/test/Rambutan/Rambutan_06_bulk_wetmart.jpg | chôm chôm | vải | 0.108 | 2.224 |
| 2 | S6-018098 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Rambutan/Rambutan937.jpg | chôm chôm | vải | 0.217 | 1.526 |
| 3 | S6-017917 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Rambutan/Rambutan774.jpg | chôm chôm | chôm chôm | 0.803 | 0.220 |
| 4 | S6-017296 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Rambutan/Rambutan214.jpg | chôm chôm | chôm chôm | 0.940 | 0.061 |
| 5 | S7-003241 | S7 | data/raw/kaggle/jingyazhang97__native-southeast-asian-produce-22-classes-v2/val/val/Rambutan/a95ac5d72de6444ba4bab0dcee5ae879.jpg | chôm chôm | chôm chôm | 0.961 | 0.039 |
| 6 | S6-017220 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Rambutan/Rambutan146.jpg | chôm chôm | chôm chôm | 0.968 | 0.033 |
| 7 | S6-017812 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Rambutan/Rambutan68.jpg | chôm chôm | chôm chôm | 0.968 | 0.033 |
| 8 | S9-005847 | S9 | data/raw/kaggle/marquis03__fruits-100/val/rambutan/931.jpg | chôm chôm | chôm chôm | 0.982 | 0.018 |
| 9 | S7-002098 | S7 | data/raw/kaggle/jingyazhang97__native-southeast-asian-produce-22-classes-v2/train/train/Rambutan/17d7dec8741b42ee908625df43db06c5.jpg | chôm chôm | chôm chôm | 0.991 | 0.009 |
| 10 | S6-017432 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Rambutan/Rambutan337.jpg | chôm chôm | chôm chôm | 0.995 | 0.005 |
| 11 | S9-004969 | S9 | data/raw/kaggle/marquis03__fruits-100/train/rambutan/403.jpg | chôm chôm | chôm chôm | 0.996 | 0.004 |
| 12 | S6-017436 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Rambutan/Rambutan340.jpg | chôm chôm | chôm chôm | 0.997 | 0.003 |
| 13 | S6-017526 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Rambutan/Rambutan421.jpg | chôm chôm | chôm chôm | 0.998 | 0.002 |
| 14 | S6-017861 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Rambutan/Rambutan723.jpg | chôm chôm | chôm chôm | 0.999 | 0.001 |
| 15 | S6-017187 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Rambutan/Rambutan116.jpg | chôm chôm | chôm chôm | 0.999 | 0.001 |
| 16 | S7-000253 | S7 | data/raw/kaggle/jingyazhang97__native-southeast-asian-produce-22-classes-v2/test/test/Rambutan/Rambutan_12_bulk_wetmart.jpg | chôm chôm | chôm chôm | 0.999 | 0.001 |
| 17 | S9-004960 | S9 | data/raw/kaggle/marquis03__fruits-100/train/rambutan/372.jpg | chôm chôm | chôm chôm | 1.000 | 0.000 |
| 18 | S6-017395 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Rambutan/Rambutan303.jpg | chôm chôm | chôm chôm | 1.000 | 0.000 |
| 19 | S6-018112 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Rambutan/Rambutan95.jpg | chôm chôm | chôm chôm | 1.000 | 0.000 |
| 20 | S6-017635 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Rambutan/Rambutan52.jpg | chôm chôm | chôm chôm | 1.000 | 0.000 |
| 21 | S7-002157 | S7 | data/raw/kaggle/jingyazhang97__native-southeast-asian-produce-22-classes-v2/train/train/Rambutan/6d026b35676a4a6db1b63e5039d232fc.jpg | chôm chôm | chôm chôm | 1.000 | 0.000 |
| 22 | S6-017977 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Rambutan/Rambutan828.jpg | chôm chôm | chôm chôm | 1.000 | 0.000 |
| 23 | S6-017327 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Rambutan/Rambutan242.jpg | chôm chôm | chôm chôm | 1.000 | 0.000 |
| 24 | S6-017440 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Rambutan/Rambutan344.jpg | chôm chôm | chôm chôm | 1.000 | 0.000 |
| 25 | S6-017275 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Rambutan/Rambutan196.jpg | chôm chôm | chôm chôm | 1.000 | 0.000 |
| 26 | S6-017196 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Rambutan/Rambutan124.jpg | chôm chôm | chôm chôm | 1.000 | 0.000 |
| 27 | S6-017336 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Rambutan/Rambutan250.jpg | chôm chôm | chôm chôm | 1.000 | 0.000 |
| 28 | S7-000279 | S7 | data/raw/kaggle/jingyazhang97__native-southeast-asian-produce-22-classes-v2/test/test/Rambutan/Rambutan_38_bulk_wetmart.jpg | chôm chôm | chôm chôm | 1.000 | 0.000 |
| 29 | S6-017069 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Rambutan/Rambutan1015.jpg | chôm chôm | chôm chôm | 1.000 | 0.000 |
| 30 | S6-017397 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Rambutan/Rambutan305.jpg | chôm chôm | chôm chôm | 1.000 | 0.000 |

## 27 mít (n_val=152, S9 trong top: 15)

| # | image_id | bộ | đường dẫn | nhãn | dự đoán | p(nhãn) | loss |
|---|---|---|---|---|---|---|---|
| 1 | S9-002797 | S9 | data/raw/kaggle/marquis03__fruits-100/train/jackfruit/993.jpg | mít | đu đủ | 0.000 | 13.531 |
| 2 | S9-002644 | S9 | data/raw/kaggle/marquis03__fruits-100/train/jackfruit/659.jpg | mít | xoài | 0.000 | 9.196 |
| 3 | S6-009941 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Jackfruit/Jackfruit473.jpg | mít | khoai lang | 0.003 | 5.989 |
| 4 | S6-009592 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Jackfruit/Jackfruit158.jpg | mít | tỏi | 0.003 | 5.806 |
| 5 | S9-002587 | S9 | data/raw/kaggle/marquis03__fruits-100/train/jackfruit/508.jpg | mít | mít | 0.606 | 0.500 |
| 6 | S9-002701 | S9 | data/raw/kaggle/marquis03__fruits-100/train/jackfruit/781.jpg | mít | mít | 0.738 | 0.304 |
| 7 | S9-002461 | S9 | data/raw/kaggle/marquis03__fruits-100/train/jackfruit/215.jpg | mít | mít | 0.919 | 0.084 |
| 8 | S6-009865 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Jackfruit/Jackfruit404.jpg | mít | mít | 0.952 | 0.050 |
| 9 | S9-002411 | S9 | data/raw/kaggle/marquis03__fruits-100/train/jackfruit/1011.jpg | mít | mít | 0.956 | 0.045 |
| 10 | S9-002794 | S9 | data/raw/kaggle/marquis03__fruits-100/train/jackfruit/986.jpg | mít | mít | 0.974 | 0.026 |
| 11 | S6-009620 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Jackfruit/Jackfruit184.jpg | mít | mít | 0.978 | 0.022 |
| 12 | S9-002677 | S9 | data/raw/kaggle/marquis03__fruits-100/train/jackfruit/714.jpg | mít | mít | 0.992 | 0.008 |
| 13 | S6-009888 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Jackfruit/Jackfruit425.jpg | mít | mít | 0.998 | 0.002 |
| 14 | S9-002646 | S9 | data/raw/kaggle/marquis03__fruits-100/train/jackfruit/660.jpg | mít | mít | 0.998 | 0.002 |
| 15 | S6-009778 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Jackfruit/Jackfruit326.jpg | mít | mít | 0.998 | 0.002 |
| 16 | S9-002523 | S9 | data/raw/kaggle/marquis03__fruits-100/train/jackfruit/349.jpg | mít | mít | 0.999 | 0.001 |
| 17 | S6-009843 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Jackfruit/Jackfruit385.jpg | mít | mít | 0.999 | 0.001 |
| 18 | S9-002439 | S9 | data/raw/kaggle/marquis03__fruits-100/train/jackfruit/161.jpg | mít | mít | 0.999 | 0.001 |
| 19 | S6-009529 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Jackfruit/Jackfruit100.jpg | mít | mít | 0.999 | 0.001 |
| 20 | S9-002451 | S9 | data/raw/kaggle/marquis03__fruits-100/train/jackfruit/19.jpg | mít | mít | 0.999 | 0.001 |
| 21 | S6-009824 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Jackfruit/Jackfruit368.jpg | mít | mít | 0.999 | 0.001 |
| 22 | S6-009603 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Jackfruit/Jackfruit169.jpg | mít | mít | 0.999 | 0.001 |
| 23 | S6-009739 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Jackfruit/Jackfruit291.jpg | mít | mít | 0.999 | 0.001 |
| 24 | S9-005534 | S9 | data/raw/kaggle/marquis03__fruits-100/val/jackfruit/717.jpg | mít | mít | 1.000 | 0.000 |
| 25 | S6-000652 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/test/Jackfruit/Jackfruit109.jpg | mít | mít | 1.000 | 0.000 |
| 26 | S6-009541 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Jackfruit/Jackfruit111.jpg | mít | mít | 1.000 | 0.000 |
| 27 | S6-009651 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Jackfruit/Jackfruit211.jpg | mít | mít | 1.000 | 0.000 |
| 28 | S9-002629 | S9 | data/raw/kaggle/marquis03__fruits-100/train/jackfruit/606.jpg | mít | mít | 1.000 | 0.000 |
| 29 | S6-009650 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Jackfruit/Jackfruit210.jpg | mít | mít | 1.000 | 0.000 |
| 30 | S9-002713 | S9 | data/raw/kaggle/marquis03__fruits-100/train/jackfruit/815.jpg | mít | mít | 1.000 | 0.000 |

## 28 sầu riêng (n_val=82, S9 trong top: 30)

| # | image_id | bộ | đường dẫn | nhãn | dự đoán | p(nhãn) | loss |
|---|---|---|---|---|---|---|---|
| 1 | S9-001535 | S9 | data/raw/kaggle/marquis03__fruits-100/train/durian/86.jpg | sầu riêng | mít | 0.000 | 14.836 |
| 2 | S9-005395 | S9 | data/raw/kaggle/marquis03__fruits-100/val/durian/9.jpg | sầu riêng | dứa | 0.076 | 2.575 |
| 3 | S9-005365 | S9 | data/raw/kaggle/marquis03__fruits-100/val/durian/325.jpg | sầu riêng | chuối | 0.358 | 1.028 |
| 4 | S9-001294 | S9 | data/raw/kaggle/marquis03__fruits-100/train/durian/301.jpg | sầu riêng | sầu riêng | 0.834 | 0.181 |
| 5 | S9-001510 | S9 | data/raw/kaggle/marquis03__fruits-100/train/durian/809.jpg | sầu riêng | sầu riêng | 0.986 | 0.014 |
| 6 | S9-001301 | S9 | data/raw/kaggle/marquis03__fruits-100/train/durian/312.jpg | sầu riêng | sầu riêng | 0.990 | 0.010 |
| 7 | S9-001367 | S9 | data/raw/kaggle/marquis03__fruits-100/train/durian/480.jpg | sầu riêng | sầu riêng | 0.994 | 0.006 |
| 8 | S9-001279 | S9 | data/raw/kaggle/marquis03__fruits-100/train/durian/263.jpg | sầu riêng | sầu riêng | 0.996 | 0.004 |
| 9 | S9-001555 | S9 | data/raw/kaggle/marquis03__fruits-100/train/durian/897.jpg | sầu riêng | sầu riêng | 0.996 | 0.004 |
| 10 | S9-001370 | S9 | data/raw/kaggle/marquis03__fruits-100/train/durian/490.jpg | sầu riêng | sầu riêng | 1.000 | 0.000 |
| 11 | S9-001295 | S9 | data/raw/kaggle/marquis03__fruits-100/train/durian/302.jpg | sầu riêng | sầu riêng | 1.000 | 0.000 |
| 12 | S9-001285 | S9 | data/raw/kaggle/marquis03__fruits-100/train/durian/282.jpg | sầu riêng | sầu riêng | 1.000 | 0.000 |
| 13 | S9-001218 | S9 | data/raw/kaggle/marquis03__fruits-100/train/durian/115.jpg | sầu riêng | sầu riêng | 1.000 | 0.000 |
| 14 | S9-001465 | S9 | data/raw/kaggle/marquis03__fruits-100/train/durian/708.jpg | sầu riêng | sầu riêng | 1.000 | 0.000 |
| 15 | S9-001337 | S9 | data/raw/kaggle/marquis03__fruits-100/train/durian/403.jpg | sầu riêng | sầu riêng | 1.000 | 0.000 |
| 16 | S9-001450 | S9 | data/raw/kaggle/marquis03__fruits-100/train/durian/671.jpg | sầu riêng | sầu riêng | 1.000 | 0.000 |
| 17 | S9-001390 | S9 | data/raw/kaggle/marquis03__fruits-100/train/durian/528.jpg | sầu riêng | sầu riêng | 1.000 | 0.000 |
| 18 | S9-001223 | S9 | data/raw/kaggle/marquis03__fruits-100/train/durian/132.jpg | sầu riêng | sầu riêng | 1.000 | 0.000 |
| 19 | S9-001322 | S9 | data/raw/kaggle/marquis03__fruits-100/train/durian/369.jpg | sầu riêng | sầu riêng | 1.000 | 0.000 |
| 20 | S9-001416 | S9 | data/raw/kaggle/marquis03__fruits-100/train/durian/589.jpg | sầu riêng | sầu riêng | 1.000 | 0.000 |
| 21 | S9-001305 | S9 | data/raw/kaggle/marquis03__fruits-100/train/durian/330.jpg | sầu riêng | sầu riêng | 1.000 | 0.000 |
| 22 | S9-001457 | S9 | data/raw/kaggle/marquis03__fruits-100/train/durian/685.jpg | sầu riêng | sầu riêng | 1.000 | 0.000 |
| 23 | S9-001569 | S9 | data/raw/kaggle/marquis03__fruits-100/train/durian/922.jpg | sầu riêng | sầu riêng | 1.000 | 0.000 |
| 24 | S9-001352 | S9 | data/raw/kaggle/marquis03__fruits-100/train/durian/439.jpg | sầu riêng | sầu riêng | 1.000 | 0.000 |
| 25 | S9-001411 | S9 | data/raw/kaggle/marquis03__fruits-100/train/durian/575.jpg | sầu riêng | sầu riêng | 1.000 | 0.000 |
| 26 | S9-005358 | S9 | data/raw/kaggle/marquis03__fruits-100/val/durian/250.jpg | sầu riêng | sầu riêng | 1.000 | 0.000 |
| 27 | S9-001371 | S9 | data/raw/kaggle/marquis03__fruits-100/train/durian/491.jpg | sầu riêng | sầu riêng | 1.000 | 0.000 |
| 28 | S9-001315 | S9 | data/raw/kaggle/marquis03__fruits-100/train/durian/351.jpg | sầu riêng | sầu riêng | 1.000 | 0.000 |
| 29 | S9-001541 | S9 | data/raw/kaggle/marquis03__fruits-100/train/durian/874.jpg | sầu riêng | sầu riêng | 1.000 | 0.000 |
| 30 | S9-001554 | S9 | data/raw/kaggle/marquis03__fruits-100/train/durian/896.jpg | sầu riêng | sầu riêng | 1.000 | 0.000 |

## 29 nhãn (n_val=215, S9 trong top: 1)

| # | image_id | bộ | đường dẫn | nhãn | dự đoán | p(nhãn) | loss |
|---|---|---|---|---|---|---|---|
| 1 | S6-012042 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Longan/Longan990.jpg | nhãn | chôm chôm | 0.000 | 8.931 |
| 2 | S6-011364 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Longan/Longan38.jpg | nhãn | khoai tây | 0.038 | 3.273 |
| 3 | S7-001480 | S7 | data/raw/kaggle/jingyazhang97__native-southeast-asian-produce-22-classes-v2/train/train/Longan/08568469df0441dba4430b7f27ddca4c.jpg | nhãn | nhãn | 0.654 | 0.424 |
| 4 | S6-011178 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Longan/Longan211.jpg | nhãn | nhãn | 0.764 | 0.269 |
| 5 | S6-011492 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Longan/Longan495.jpg | nhãn | nhãn | 0.807 | 0.214 |
| 6 | S6-011946 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Longan/Longan903.jpg | nhãn | nhãn | 0.825 | 0.192 |
| 7 | S6-011865 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Longan/Longan830.jpg | nhãn | nhãn | 0.836 | 0.180 |
| 8 | S6-011521 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Longan/Longan520.jpg | nhãn | nhãn | 0.907 | 0.097 |
| 9 | S6-011160 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Longan/Longan196.jpg | nhãn | nhãn | 0.913 | 0.091 |
| 10 | S6-011643 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Longan/Longan630.jpg | nhãn | nhãn | 0.916 | 0.087 |
| 11 | S6-011508 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Longan/Longan509.jpg | nhãn | nhãn | 0.941 | 0.061 |
| 12 | S6-011587 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Longan/Longan580.jpg | nhãn | nhãn | 0.957 | 0.044 |
| 13 | S6-011565 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Longan/Longan560.jpg | nhãn | nhãn | 0.960 | 0.041 |
| 14 | S7-001605 | S7 | data/raw/kaggle/jingyazhang97__native-southeast-asian-produce-22-classes-v2/train/train/Longan/a6038dc4be5844f0893d74dc966e125f.jpg | nhãn | nhãn | 0.970 | 0.031 |
| 15 | S6-011537 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Longan/Longan535.jpg | nhãn | nhãn | 0.971 | 0.029 |
| 16 | S6-011963 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Longan/Longan919.jpg | nhãn | nhãn | 0.974 | 0.026 |
| 17 | S6-011513 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Longan/Longan513.jpg | nhãn | nhãn | 0.978 | 0.023 |
| 18 | S6-011569 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Longan/Longan564.jpg | nhãn | nhãn | 0.983 | 0.018 |
| 19 | S9-003370 | S9 | data/raw/kaggle/marquis03__fruits-100/train/longan/474.jpg | nhãn | nhãn | 0.983 | 0.018 |
| 20 | S6-011437 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Longan/Longan445.jpg | nhãn | nhãn | 0.985 | 0.016 |
| 21 | S6-011531 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Longan/Longan53.jpg | nhãn | nhãn | 0.985 | 0.015 |
| 22 | S6-011739 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Longan/Longan717.jpg | nhãn | nhãn | 0.988 | 0.012 |
| 23 | S6-011446 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Longan/Longan453.jpg | nhãn | nhãn | 0.988 | 0.012 |
| 24 | S6-011816 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Longan/Longan787.jpg | nhãn | nhãn | 0.990 | 0.011 |
| 25 | S6-011624 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Longan/Longan613.jpg | nhãn | nhãn | 0.990 | 0.010 |
| 26 | S6-011270 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Longan/Longan295.jpg | nhãn | nhãn | 0.994 | 0.006 |
| 27 | S6-011933 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Longan/Longan892.jpg | nhãn | nhãn | 0.994 | 0.006 |
| 28 | S6-011494 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Longan/Longan497.jpg | nhãn | nhãn | 0.994 | 0.006 |
| 29 | S6-011374 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Longan/Longan389.jpg | nhãn | nhãn | 0.996 | 0.004 |
| 30 | S7-000190 | S7 | data/raw/kaggle/jingyazhang97__native-southeast-asian-produce-22-classes-v2/test/test/Longan/Longan_35_bulk_wetmart.jpg | nhãn | nhãn | 0.996 | 0.004 |

## 30 vải (n_val=232, S9 trong top: 0)

| # | image_id | bộ | đường dẫn | nhãn | dự đoán | p(nhãn) | loss |
|---|---|---|---|---|---|---|---|
| 1 | S6-010490 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Litchi/Litchi509.jpg | vải | mít | 0.000 | 26.619 |
| 2 | S6-010032 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Litchi/Litchi1003.jpg | vải | chôm chôm | 0.000 | 17.234 |
| 3 | S6-010662 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Litchi/Litchi664.jpg | vải | nhãn | 0.000 | 9.680 |
| 4 | S6-010558 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Litchi/Litchi570.jpg | vải | nhãn | 0.001 | 7.579 |
| 5 | S6-010563 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Litchi/Litchi575.jpg | vải | nhãn | 0.121 | 2.113 |
| 6 | S6-010268 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Litchi/Litchi309.jpg | vải | chôm chôm | 0.173 | 1.753 |
| 7 | S6-010820 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Litchi/Litchi806.jpg | vải | chôm chôm | 0.357 | 1.029 |
| 8 | S6-010682 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Litchi/Litchi682.jpg | vải | vải | 0.867 | 0.143 |
| 9 | S6-010302 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Litchi/Litchi34.jpg | vải | vải | 0.870 | 0.140 |
| 10 | S6-010576 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Litchi/Litchi587.jpg | vải | vải | 0.872 | 0.137 |
| 11 | S6-010789 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Litchi/Litchi779.jpg | vải | vải | 0.901 | 0.104 |
| 12 | S6-010707 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Litchi/Litchi704.jpg | vải | vải | 0.945 | 0.057 |
| 13 | S6-010481 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Litchi/Litchi500.jpg | vải | vải | 0.958 | 0.043 |
| 14 | S6-010240 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Litchi/Litchi284.jpg | vải | vải | 0.967 | 0.034 |
| 15 | S6-011033 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Litchi/Litchi999.jpg | vải | vải | 0.980 | 0.020 |
| 16 | S6-010499 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Litchi/Litchi517.jpg | vải | vải | 0.983 | 0.017 |
| 17 | S6-010566 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Litchi/Litchi578.jpg | vải | vải | 0.984 | 0.016 |
| 18 | S6-010483 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Litchi/Litchi502.jpg | vải | vải | 0.988 | 0.012 |
| 19 | S6-010353 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Litchi/Litchi386.jpg | vải | vải | 0.988 | 0.012 |
| 20 | S6-010364 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Litchi/Litchi396.jpg | vải | vải | 0.989 | 0.011 |
| 21 | S6-010614 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Litchi/Litchi620.jpg | vải | vải | 0.990 | 0.010 |
| 22 | S6-010496 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Litchi/Litchi514.jpg | vải | vải | 0.992 | 0.008 |
| 23 | S6-010046 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Litchi/Litchi109.jpg | vải | vải | 0.996 | 0.004 |
| 24 | S7-001770 | S7 | data/raw/kaggle/jingyazhang97__native-southeast-asian-produce-22-classes-v2/train/train/Lychee/667887067323458ebe55e936a101358e.jpg | vải | vải | 0.997 | 0.003 |
| 25 | S6-010398 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Litchi/Litchi426.jpg | vải | vải | 0.998 | 0.002 |
| 26 | S6-010551 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Litchi/Litchi564.jpg | vải | vải | 0.998 | 0.002 |
| 27 | S6-010515 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Litchi/Litchi531.jpg | vải | vải | 0.999 | 0.001 |
| 28 | S6-010137 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Litchi/Litchi191.jpg | vải | vải | 0.999 | 0.001 |
| 29 | S6-000742 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/test/Litchi/Litchi836.jpg | vải | vải | 0.999 | 0.001 |
| 30 | S6-010177 | S6 | data/raw/kaggle/abhisheksubhashswami__fruits-and-vegetables/dataset/train/Litchi/Litchi227.jpg | vải | vải | 0.999 | 0.001 |

