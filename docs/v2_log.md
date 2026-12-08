# Nhật ký v2 (bổ sung dữ liệu train + tập kiểm thử mới test_v2)

Bắt đầu 2026-12-08. Không sửa model v1 (runs/b1-aug-manh), docs/freeze.md, test_ext. Mỗi quyết định ghi một dòng kèm lý do.

## 0. Phạm vi và quy tắc (người dùng, 2026-12-08)

- Người dùng không chụp ảnh. test_v2 = ảnh Flickr giấy phép CC: Open Images V7 (lớp có sẵn) + Openverse API (source=flickr)
  cho phần còn thiếu. Không lọc test_v2 bằng model (không CLIP, không v1/v2, không xem dự đoán); Claude tự duyệt nhãn bằng mắt.
- Ảnh train bổ sung chỉ từ Wikimedia Commons + iNaturalist (không Openverse/Open Images). CLIP được phép cho TRAIN.
- Quy tắc chọn model cho app, chốt TRƯỚC khi chạy test_v2 (nguyên văn người dùng): chọn v2 nếu trên dev_ext top-1 v2 ≥
  top-1 v1 VÀ (a)+(b) v2 ≥ (a)+(b) v1; ngược lại giữ v1.
- Dừng hỏi người dùng nếu: tải > 2 GB, Kaggle QUEUED > 20 phút, lỗi lặp 2 lần, tình huống ngoài prompt.

## 1. test_v2

### 1.1 Nguồn Open Images V7

- Tệp nhãn train của Open Images (oidv7-train-annotations-human-imagelabels.csv) nặng 2 735 816 020 byte (> 2 GB) → KHÔNG
  tải; chỉ dùng split validation + test: oidv7-{val,test}-annotations-human-imagelabels.csv,
  {validation,test}-images-with-rotation.csv (2018_04), v5/{validation,test}-annotations-bbox.csv. Lưu ở
  data/raw/openimages_meta/ (≈ 280 MB). Mọi ảnh trong hai split này ghi giấy phép CC BY 2.0.
- Nhãn dùng: nhãn ảnh do người xác nhận, Confidence = 1. Số ảnh dương tính (val + test) theo lớp đã đếm 2026-12-08:
  Tomato 402, Carrot 130, Potato 100, Onion 135, Garlic 59, Cucumber 163, Pumpkin 113, Cabbage 101, Broccoli 130,
  Cauliflower 34, Eggplant 33, Chili pepper 173, Radish 28, Sweet potato 9, Banana 102, Orange (fruit) 599, Mango 21,
  Watermelon 115, Pineapple 70, Papaya 27, Guava 2, Lychee 2; Bitter melon, Calabash, Daikon, Water spinach, Pitaya,
  Rambutan, Jackfruit, Durian, Longan: 0. Ngoài phạm vi: Pomelo 0, Tangerine 0, Lime 5, Sapodilla 2, Sugar apple 0,
  Zucchini 72, Luffa 0, Chayote 0, Winter melon 15, Taro 0, Beet 0, Ginger 10, Bell pepper 111, Human hand 1392,
  Rice 140, Plastic bag 20, Marketplace 1.
- Lớp 15 củ cải trắng: nhãn "Radish" của Open Images gồm cả củ cải đỏ → không dùng, chỉ lấy Openverse ("daikon"...).
- Thứ tự ưu tiên (chỉ dùng nhãn/khung có sẵn của Open Images, không model): bỏ ảnh có nhãn của lớp khác trong 30 lớp
  (với nhóm ngoài phạm vi: bỏ ảnh có bất kỳ nhãn nào của 30 lớp); bỏ ảnh chỉ có khung hình vẽ (IsDepiction = 1); xếp
  trước ảnh có khung của lớp chiếm ≥ 10% diện tích; trong mỗi bậc trộn ngẫu nhiên seed "test_v2-<khóa>-42".
- Ảnh tải bản Thumbnail300KURL (cạnh dài ≈ 640 px). Ảnh Flickr đã gỡ (404/410) bỏ qua và ghi log.

### 1.2 Tác giả

- "Loại tác giả đã có trong mọi tập": train/val/oos (5 bộ Kaggle) KHÔNG có thông tin tác giả trong metadata → chỉ so được
  với tác giả dev_ext/test_ext (external_metadata.csv: tac_gia + tên đăng nhập iNaturalist / tên tác giả Wikimedia),
  so khớp tên không phân biệt hoa thường, cắt phần " from <nơi>" (ảnh Flickr chép sang Wikimedia). Mỗi tác giả Flickr
  (theo id hồ sơ) tối đa 2 ảnh / lớp.

### 1.3 Duyệt tay ảnh Open Images (Claude xem từng ảnh, không model)

- Ứng viên Open Images sau tải: lớp 01–09, 12, 18, 19, 21, 23 đủ 25; 10: 16; 11: 23; 20: 14; 24: 17; 16: 3; 25: 2; 30: 2;
  các lớp 13, 14, 15, 17, 22, 26–29: 0. Ngoài phạm vi: ban_tay 5, bi_dao 4, bi_ngoi 5, chanh 4, dia_com 5, gung 5,
  hong_xiem 1, ot_chuong 5, quay_cho 1, tui_nilon 5; các nhóm còn lại 0.
- Mỗi ảnh loại ghi một dòng trong data_meta/test_v2_review.txt (171 dòng). Tiêu chí như dev_ext/test_ext: sai loài, ớt
  chuông / quýt / chanh / bưởi / loài ngoài phạm vi lẫn vào, tranh vẽ, món đã nấu, chỉ hoa/lá, quá xa không thấy vật,
  nhiều lớp trong phạm vi ngang nhau. Giữ ảnh khó nhưng đúng loài. Ví dụ loại thường gặp: bí đỏ khắc Halloween (07),
  súp lơ Romanesco / súp lơ trắng (09/10), xà lách (08), hồng (cam), bưởi chùm / chanh / quýt (19), ô liu / bơ (20),
  Arbutus (30), ớt chuông (12), đồ uống.
- Nhóm ngoài phạm vi: loại ảnh thực ra chứa lớp trong phạm vi (dưa leo, cà chua, dưa hấu, ớt…) hoặc không đúng nhóm.

### 1.4 Openverse (2026-12-08)

- API trả 504 liên tục hơn 1 giờ buổi sáng; lúc ≈ 09:14 trả 200. Riêng tham số `source=flickr` vẫn làm API trả 504, nên
  không gửi tham số này, lọc `source == "flickr"` phía client (kết quả Wikimedia bị bỏ vì Wikimedia là nguồn ảnh TRAIN).
- Tên trường đã kiểm bằng gọi thử (q=rambutan, license=cc0,by,by-sa): results[].foreign_landing_url, url, creator,
  creator_url, license ("by", "by-sa"…), license_version ("2.0"), source ("flickr"/"wikimedia"), width, height; bộ lọc
  license có tác dụng (20/20 kết quả là by/by-sa).
- Openverse bù cho mỗi lớp đủ 25 ứng viên CHƯA bị loại khi duyệt tay (5 với nhóm ngoài phạm vi), mỗi tác giả ≤ 2 ảnh/lớp.

### 1.5 Máy cục bộ

- Máy (4 nhân) quá nhiệt và tự tắt khi CPU 100% (người dùng báo). Từ đó: trích đặc trưng / CLIP chạy torch 1 luồng,
  num_workers 0, không chạy song song với tải ảnh nặng; VS Code bỏ theo dõi data/, runs/ (.vscode/settings.json).
- Đặc trưng baseline-mnv3 của de_danh (40 739 ảnh) để lọc trùng cosine: runs/baseline-mnv3/cache/de_danh.npz (1404 s).
- Đợt 1 (cc0, by, by-sa): mỗi lớp được bù tới 25 ứng viên chưa loại, nhóm ngoài phạm vi tới 5. Claude xem từng ảnh Openverse
  mới (sheet theo lớp) và loại 328 ảnh, ghi lý do trong data_meta/test_v2_review.txt (mục "Duyệt tay đợt Openverse 1").
  Lý do loại phổ biến nhất là món đã nấu (rau muống: cả 25 ảnh đầu là món xào/luộc), tranh vẽ, chỉ hoa/lá, đồ uống, người
  là đối tượng chính, nhiều lớp trong phạm vi. Bỏ ảnh gần trùng cùng cảnh (14-0008/0007, 14-0019/0017, 22-0003/0002).
- Dạng ảnh lớp 27/28 do Claude ghi khi duyệt (cột dang_anh): nguyen_qua = quả còn nguyên vỏ (kể cả trên cây, chất đống);
  mui = múi đã bóc, hộp múi, hoặc quả đã bổ lộ múi.
- Sau đợt 1, lớp còn < 15 ảnh đạt: 09: 14, 10: 10, 13: 9, 14: 7, 15: 7, 16: 4, 17: 0, 19: 8, 22: 10, 25: 9, 29: 7,
  30: 7; nhiều nhóm ngoài phạm vi < 5. Đợt 2: thêm CC BY-NC (prompt cho phép "nếu thiếu"), bù tới 22 ứng viên chưa loại,
  thêm truy vấn cụ thể hơn đặt lên đầu danh sách (vd. "kangkong market", "ong choy", "rau muong", "raw sweet potatoes",
  "daikon market", "opo squash", "lauki"...).
- Đợt 2 (2026-12-08): +208 ứng viên, Claude loại 145 (mục "đợt Openverse 2" trong test_v2_review.txt). Đợt 3 chỉ cho lớp 16,
  17 (truy vấn cây/củ tươi: "water spinach plant", "Ipomoea aquatica", "kangkung", "sweet potato tubers", "camote"...):
  +19, loại 11. Dừng bổ sung sau đợt 3: Openverse/Flickr gần như chỉ có ảnh rau muống đã nấu; tiếp tục sẽ tốn thời gian
  mà ít ảnh đạt. Lớp còn < 15 ảnh đạt được giữ nguyên số đó (không lấp bằng nguồn train) và ghi rõ trong báo cáo.

### 1.6 Lọc trùng và khóa (2026-12-08)

- `test_v2_fetch.py --buoc loc`: sha/pHash ≤ 6 với images_metadata + out_of_scope + external_metadata (127 756 ảnh);
  cosine ≥ 0.95 (đặc trưng baseline-mnv3) với train, val, oos_val, external, khac_pool, de_danh (de_danh mới thêm);
  trùng nội bộ test_v2 (giữ ảnh chưa bị loại tay). Loại tự động 30 ảnh: phần lớn là ảnh Flickr đã có trong các bộ Kaggle
  train/val (pHash d = 0), 2 ảnh vải trùng dev_ext/test_ext (EXT-30-0022/0023, tác giả ghi khác tên nên lọc tác giả không
  bắt được). Contact sheet: runs/test_v2_review/.
- `test_v2_lock.py chot` (tối đa 15/lớp, dư thì random.Random(42).sample) + `khoa`: 471 ảnh = 402 trong phạm vi (30 lớp)
  + 69 ngoài phạm vi; SHA-256 danh sách f3bf724a068bd353cca8dc7b82bfe4c777a912c8c092b5355e6be6e95a3902cc
  (docs/test_v2_lock.md). Khóa TRƯỚC khi lọc ảnh train bổ sung.
- Lớp dưới 15 ảnh: 10 súp lơ trắng 11, 14 bầu 9, 15 củ cải trắng 13, 16 khoai lang 12, 17 rau muống 6, 22 thanh long 14,
  25 ổi 10, 26 chôm chôm 14, 27 mít 14, 29 nhãn 8, 30 vải 6. Chỉ số theo lớp của các lớp này có khoảng tin cậy rất rộng.
- Giấy phép ảnh giữ: CC BY 2.0 378, CC BY-SA 2.0 62, CC BY-NC 2.0 20, CC0 11. Nguồn: Open Images 223, Openverse/Flickr 248.
  Dạng ảnh: mít 12 nguyên quả + 2 múi; sầu riêng 6 nguyên quả + 9 múi.
