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

## 2. Ảnh train bổ sung

- 2026-12-08 ≈ 12:23 máy tự tắt lần 2 (CLIP 2 luồng + tải Wikimedia); bật lại 15:13. Đệm CLIP theo từng ảnh
  (runs/v2_data/clip_img.npz) nên không mất phần đã tính; CLIP hạ còn 1 luồng. ≈ 15:25 người dùng yêu cầu tạm dừng để
  vệ sinh máy, tra keo tản nhiệt. Trạng thái khi dừng: iNaturalist xong (3018 ứng viên); Wikimedia tới lớp 11 (tải tiếp
  được, bỏ URL đã có); CLIP đã tính một phần. Chạy tiếp: `python -I src/v2_train_fetch.py --nguon wikimedia` và
  `python -I src/v2_train_filter.py --chi_clip`, sau đó `python -I src/v2_train_filter.py`.
- 2026-12-08 ≈ 19:48 chạy lại sau khi vệ sinh máy. ≈ 20:25 người dùng đồng ý tăng CLIP lên 2 luồng. Quyết định: KHÔNG
  chờ Wikimedia tải hết 30 lớp (máy chủ trả 429, ước tính 4–5 giờ); lớp 13–30 đã có 71 ứng viên iNaturalist/lớp (> trần
  50 ảnh/lớp cho lớp thường). Dùng phần Wikimedia tải được tới khi CLIP xong rồi dừng tải.
- 2026-12-08 20:36 máy tự tắt lần 3 (≈ 10 phút sau khi CLIP chạy 2 luồng, kể cả sau vệ sinh). Quay về 1 luồng (đã chạy ổn
  30 phút 19:48–20:20) và DỪNG tải Wikimedia để giảm tải. Wikimedia dừng ở lớp 14 (1483 ứng viên: lớp 1–12 và một phần
  13–14); lớp 15–30 chỉ có ứng viên iNaturalist.
- 2026-12-08 ≈ 22:20 CLIP xong cả 4490 ứng viên (1 luồng). Lọc tự động lần đầu: 1596 ok / 4490
  (pHash/sha gần trùng 16; cosine ≥ 0,95: oos_val 1, external 1, test_v2_ung_vien 7, train/val/de_danh/khac_pool 0;
  phần lớn bị loại do CLIP: nhãn top là hoa/lá/món nấu/lớp khác hoặc xác suất lớp < 0,30).
- Claude xem tay mọi ảnh ok theo tiêu chí như test (data_meta/v2_train_review.txt, mỗi dòng "<image_id> <lý do>").
  Đợt 1 loại 570/1596: chủ yếu ảnh iNaturalist chỉ thấy lá/hoa (khoai tây, cà rốt, tỏi — ngồng hoa, bí đỏ — hoa,
  cà tím — hoa), quá xa, món đã nấu, tranh vẽ/bản đồ/biểu đồ, nhiều lớp trong phạm vi ngang nhau, súp lơ màu (tím/cam)
  không phải súp lơ trắng, chuối cảnh quả hồng (Musa velutina), ớt chuông. Rau muống GIỮ ảnh lá/cây (lá là phần ăn).
- Lỗi phát hiện khi chạy lại: `chot` xáo lại cả lớp khi tập ok đổi → ảnh dư lên thay gần như toàn bộ (332 ảnh mới
  chưa xem). Sửa: xáo trên tập qua lọc tự động (chưa bỏ ảnh duyệt tay), rồi mới bỏ ảnh loại tay → ảnh loại tay chỉ
  được thay bằng ảnh kế tiếp trong hàng đợi. Kiểm tra: không ảnh ok cũ nào mất ngoài ảnh loại tay.
- Đợt 2–6: xem các ảnh được đưa lên thay (279, 26, 9, 3, 1) và xem trước toàn bộ 107 ảnh còn trong hàng chờ "du";
  loại thêm 115 + 9 + 3 + 1 + 20.
- Lớp 29 (nhãn) KHÔNG có ảnh bổ sung nào (71 ứng viên iNaturalist đều bị CLIP loại: phần lớn chỉ cây/lá hoặc
  CLIP đoán lớp khác); lớp 16 (khoai lang) 1 ảnh, lớp 15 (củ cải trắng) 3 ảnh — ảnh iNaturalist của các loài này
  chủ yếu chụp hoa/lá. Không tìm thêm nguồn (prompt chỉ cho Wikimedia + iNaturalist; Wikimedia đã dừng vì máy).
  Giữ đúng số thực tế, không nới ngưỡng CLIP.
- KẾT QUẢ (2026-12-09): 1216 ảnh train bổ sung (iNaturalist 646, Wikimedia 570), 0 thiếu metadata, 0 sha trùng.
  Giấy phép như external_fetch.py v1: Wikimedia CC0/CC BY/CC BY-SA; iNaturalist CC0/CC BY/CC BY-NC (CC BY-NC 566 ảnh,
  đồ án phi thương mại). Số ảnh/lớp:
  1 cà chua 50; 2 cà rốt 50; 3 khoai tây 79; 4 hành tây 35; 5 tỏi 89; 6 dưa leo 30; 7 bí đỏ 114; 8 bắp cải 39; 9 súp lơ xanh 31; 10 súp lơ trắng 25; 11 cà tím 50; 12 ớt 150; 13 khổ qua 17; 14 bầu 27; 15 củ cải trắng 3; 16 khoai lang 1; 17 rau muống 19; 18 chuối 22; 19 cam 16; 20 xoài 33; 21 dưa hấu 23; 22 thanh long 26; 23 dứa 43; 24 đu đủ 30; 25 ổi 39; 26 chôm chôm 39; 27 mít 50; 28 sầu riêng 78; 29 nhãn 0; 30 vải 8.
  Lớp yếu (trần 150): khoai tây 79, tỏi 89, bí đỏ 114, ớt 150, bầu 27, củ cải trắng 3, sầu riêng 78 — chỉ ớt đạt mục tiêu
  100–150; các lớp còn lại thiếu vì ứng viên phần lớn là ảnh hoa/lá/món nấu. Lớp thường: 0–50 (mục tiêu 30–50).

## 3. Train v2 trên Kaggle

- 2026-12-09 00:16 đẩy phiên bản mới dataset datn-code (train.py --extra_csv, v2_train_extra.csv); ≈ 00:55 tạo dataset
  Private datn-v2-extra (1216 ảnh ok + v2_train_extra.csv; 428 MB; trạng thái ready, có wikimedia/ và inaturalist/).
- 01:01 push kernel datn-b-v2-aug-manh-bo-sung (cấu hình B1: mobilenetv3_large_100.ra_in1k, aug mạnh, LS 0.1,
  15 epoch, patience 4, seed 42; train = train cũ + ảnh bổ sung; val_sạch như cũ; T4).
- 01:01–01:24 kernel ở QUEUED > 20 phút → dừng, nhờ người dùng bấm chạy trên web (theo quy tắc prompt).

- 01:36 người dùng bấm chạy trên web → RUNNING; 02:43 COMPLETE (phiên bản 2 của kernel). Tải
  runs/_kaggle_out/v2-aug-manh-bo-sung/v2/ket_qua_v2-aug-manh-bo-sung.zip, giải nén vào runs/v2-aug-manh-bo-sung/.
- Log: `train=26072 val=6210 cap=800 ... bo_sung_v2=1216` (đủ 1216 ảnh bổ sung được nạp); n_train mỗi epoch 20084
  (v1: 19524; cap 800/lớp/epoch nên chỉ lớp dưới cap mới tăng). 15/15 epoch, best = epoch 15 (như v1, có thể chưa
  hội tụ hẳn). Thời gian kernel 4073 s (≈ 68 phút, T4).
- val_sạch (n 5007): top-1 0,9784 (v1 0,9780), top-3 0,9936 (v1 0,9940), macro-F1 0,9762 (v1 0,9773).
  val đầy đủ top-1 0,9826 (v1 0,9823).

## 4. Hiệu chỉnh T, ngưỡng 3 mức, đánh giá dev_ext (2026-12-09)

- `python -I src/eval_dev_ext.py --run_dir runs/v2-aug-manh-bo-sung --device cpu` (OMP_NUM_THREADS=1), cùng mã và quy
  tắc như v1: T khớp trên toàn val_sạch; t_cao/t_thap theo ba_muc (OOS chấp nhận thẳng ≤ 15%, OOS lọt ≤ 50% trọng số
  nhóm, tối đa (a)+(b)), chọn trên CHÍNH dev_ext → số lạc quan.
- v2: T = 0,6098 (v1 0,5754); t_cao = 0,99278 (v1 0,99098); t_thap = 0,85973 (v1 0,72781).
  Ghi data_meta/thresholds_v2.json (cùng cấu trúc thresholds.json).
- dev_ext trong phạm vi (n 182):

  | chỉ số | v1 b1-aug-manh | v2 v2-aug-manh-bo-sung |
  |---|---|---|
  | top-1 | 0,7967 | 0,8352 |
  | top-3 | 0,9121 | 0,9286 |
  | macro-F1 | 0,7758 | 0,8309 |
  | ECE sau T / NLL sau T | 0,092 / 0,835 | 0,071 / 0,639 |
  | AUROC msp (OOS) | 0,7310 | 0,7264 |
  | (a) chấp nhận đúng | 36,8% | 39,0% |
  | chấp nhận sai | 0,5% | 0,0% |
  | (b) có thể là, đúng trong top-3 | 41,8% | 35,7% |
  | có thể là, không trong top-3 | 3,3% | 0,5% |
  | (c) từ chối | 17,6% | 24,7% |
  | **(a)+(b)** | **78,57%** | **74,73%** |
  | OOS chấp nhận / có thể là / từ chối (trọng số nhóm; số ảnh) | 13,6% (6) / 36,4% (22) / 50,0% (23) | 9,2% (5) / 39,0% (20) / 51,8% (26) |

- So theo cặp (src/v2_so_sanh_dev.py, runs/v2-aug-manh-bo-sung/dev_ext/so_cap_v1.json; bootstrap 2000, rng 42; tính
  lại từ logits khớp summary): top-1 v2 − v1 = +3,8 điểm % [−1,1; +8,8] (chỉ v1 đúng 8, chỉ v2 đúng 15);
  (a)+(b) v2 − v1 = −3,8 điểm % [−9,9; +2,2] (chỉ v1 đạt 20, chỉ v2 đạt 13). Cả hai CI chứa 0.
- Vì sao (a)+(b) giảm dù top-1 tăng: ràng buộc OOS lọt ≤ 50% buộc t_thap của v2 lên 0,860 (v1 0,728) → nhiều ảnh
  trong phạm vi bị từ chối hơn (24,7% so với 17,6%). Đây là hệ quả của quy tắc chọn ngưỡng trên 51 ảnh / 19 nhóm OOS,
  không chỉnh lại quy tắc.
- Cặp dễ nhầm (tỉ lệ nhầm trong nhóm, dev_ext): bông cải xanh–súp lơ 0/10 (v1 0/10); bầu–dưa leo 0/13 (v1 1/13);
  chôm chôm–vải 0/15 (v1 0/15); mít–sầu riêng 1/17 (v1 1/17); nhãn–vải 0/14 (v1 0/14). Bầu vẫn yếu: 2/8 đúng
  (6/8 đoán ra ngoài nhóm, nhiều nhất bầu → bí đỏ 2). Nhãn 3/6 (nhãn → khoai tây 2).
- Mít/sầu riêng theo dạng ảnh (v2; v1 trong ngoặc): mít nguyên quả 2/3 (2/3), mít múi 4/5 (5/5), sầu riêng nguyên quả
  6/6 (5/6), sầu riêng múi 2/3 (1/3).

## 5. Quy tắc chọn model cho app (CHỐT 2026-12-09 01:40, TRƯỚC khi có bất kỳ số nào của v2 và trước test_v2)

- Số so sánh: trên dev_ext, top-1 (182 ảnh trong phạm vi) và (a)+(b) của chế độ 3 mức (a = chấp nhận đúng,
  b = "có thể là" có nhãn đúng trong top-3), mỗi model với T và t_cao/t_thap của chính nó
  (v1: data_meta/thresholds.json — top-1 0,797, (a)+(b) 78,6%; v2: data_meta/thresholds_v2.json, cùng quy tắc chọn).
- Chọn v2 nếu top-1(v2) ≥ top-1(v1) VÀ (a)+(b)(v2) ≥ (a)+(b)(v1); ngược lại giữ v1. So sánh trên số chưa làm tròn.
- test_v2 KHÔNG dùng để chọn: chạy một lần cho cả hai model sau khi đã chốt lựa chọn, chỉ để báo cáo.
- **Kết quả áp quy tắc (2026-12-09 ≈ 03:00):** top-1 v2 0,835165 ≥ v1 0,796703 (đạt) NHƯNG (a)+(b) v2 0,747253 <
  v1 0,785714 (không đạt) → **giữ v1 cho app**. App không đổi (giữ bản hiện tại 1.0.1; prompt ghi "giữ app 1.0.0",
  bản 1.0.1 chỉ khác 1.0.0 ở nội dung nutrient_info, cùng model v1). Không tích hợp v2, không build APK 1.1.0.
- Vẫn làm bước 6 (export + freeze_v2.md) và bước 7 (test_v2 cho cả hai model) như prompt để báo cáo.

## 6. Export LiteRT v2, verify, freeze_v2.md (2026-12-09)

- Cấu hình riêng `model_v2/` (không đụng `model/` của v1): `src/make_model_config.py` thêm `--thresholds`, `--out_dir`
  (mặc định như cũ; kiểm hồi quy: sinh lại config v1 vào thư mục nháp → không khác trường nào, labels giống hệt).
- `kaggle/export_v2.ipynb` (từ export_b1, RUN = v2-aug-manh-bo-sung, CFG_DIR = model_v2), `kaggle_kernel.py push export-v2`
  (nguồn: datn-code + output kernel v2; không ảnh). Đẩy gói mã mới (có model_v2/) 02:47, kernel 02:50 → COMPLETE.
  SHA-256 best.pt khớp config; lệch logit lớn nhất 8 tensor ngẫu nhiên 4.29e-06. .tflite 17 052 028 byte, SHA-256 6d473b30….
- verify_export trên máy (1 luồng): val_sạch 5007 ảnh và dev_ext 233 ảnh trùng top-1 / top-3 / quyết định 3 mức 100%,
  lệch logit lớn nhất 2.4e-05 / 1.2e-05. Lần chạy val_sạch đầu lỗi vì data_roots trỏ đường dẫn Kaggle (config
  checkpoint) → chạy lại với `--data_roots data_meta/data_roots.json` (lần nhầm thứ hai: chọn data_roots_kaggle.json).
  Báo cáo docs/export_report_v2.md, docs/export_report_v2_dev_ext.md.
- Viết docs/freeze_v2.md. Báo cáo test (src/phan_tich_test.bao_cao_md) tổng quát cho test_v2 + ghi chú; kiểm hồi quy:
  dựng lại báo cáo test_ext v1 từ JSON đã lưu khớp 173/173 dòng docs/test_result.md. pytest 130 passed.

## 7. test_v2 (một lần mỗi model) và v2 trên test_ext (2026-12-09)

- `eval_test.py --tap test_v2 --confirm-final`: v1 03:03:26 (thresholds.json), v2 03:04:21 (thresholds_v2.json); test_v2
  kiểm khóa SHA-256 trước khi mở ảnh; log data_meta/test_runs.csv trạng thái `xong`. Chạy SAU khi đã áp quy tắc bước 5.
- test_v2 (402 trong / 69 ngoài phạm vi, 19 nhóm): top-1 v1 0,8408 / v2 0,8781; (a)+(b) 81,6% / 80,6%;
  OOS lọt 57,9% / 31,1%; AUROC msp 0,796 / 0,856.
- Theo cặp (src/v2_so_sanh_dev.py --tap test_v2): top-1 +3,7 điểm [+0,5; +7,2]; (a)+(b) −1,0 [−4,7; +2,7];
  OOS lọt −26,8 [−38,4; −14,7] (bootstrap nhóm). Không đổi lựa chọn (test_v2 không dùng để chọn).
- v2 trên test_ext (03:06:01, `--ghi_chu "test_ext đã bị nhiễm sau khi xem ảnh lỗi, chỉ tham khảo."`): top-1 0,8338
  (v1 chính thức 0,7456), (a)+(b) 72,3% (v1 74,1%), OOS lọt 31,1% (v1 45,9%). Báo cáo docs/test_ext_result_v2.md.

## 8. Báo cáo, app

- docs/test_v2_result.md (tổng hợp v1 vs v2, theo cặp, theo lớp, cặp dễ nhầm, mít/sầu riêng theo dạng);
  docs/test_v2_result_v1.md, docs/test_v2_result_v2.md (báo cáo từng model).
- Model chọn ở bước 5 là v1 → không tích hợp v2, không build APK 1.1.0; app giữ bản hiện tại 1.0.1 (model v1,
  APK đã build trước đó).

## 9. Quyết định sau kiểm thử (người dùng, 2026-12-09, SAU KHI đã xem kết quả test_v2)

Nguyên văn quyết định của người dùng:

> Quyết định MỚI (sau khi đã biết kết quả test_v2): dùng v2 cho app. Lý do: quy tắc chọn đặt trước chỉ xét top-1 và (a)+(b) trên dev_ext, bỏ sót tiêu chí từ chối ảnh ngoài phạm vi (v1 lọt 57,9% trên test_v2, vượt trần 50%); v2 hơn v1 có ý nghĩa thống kê về top-1 (+3,7 [+0,5; +7,2]) và ảnh ngoài phạm vi lọt (−26,8 [−38,4; −14,7]), (a)+(b) tương đương.

- Đây là quyết định đưa ra **sau khi đã xem kết quả test_v2**, không theo quy tắc chọn chốt trước (v2_log mục 5).
  Quy tắc cũ và kết quả áp quy tắc cũ (giữ v1) giữ nguyên trong nhật ký; không sửa số liệu nào.
- Hệ quả cho báo cáo: vì test_v2 đã góp phần vào việc chọn model cho app, số test_v2 của v2 không còn là ước lượng
  hoàn toàn độc lập với quá trình chọn (đã chọn giữa 2 model dựa trên test_v2). Ngưỡng T/t_cao/t_thap của v2 vẫn chọn
  trên dev_ext, không chỉnh theo test_v2.
- Không chạy thêm đánh giá nào trên test_v2 hoặc test_ext; không train thêm.

### Tích hợp v2 vào app 1.1.0 (2026-12-09)

- `model_v2/model_config.json` sinh lại (make_model_config, cùng checkpoint) chỉ đổi `trang_thai`, `ghi_chu`
  (bản trước ghi "KHÔNG dùng trong app"); mọi trường số giữ nguyên. SHA-256 mới
  `26fca4558b295dcdffc116e70d23d9743fd5e4c153ea035d10d65ed29c759e8a` (mục 1 giữ SHA bản trước, `1e400bf7…`).
- `src/sync_app_assets.py`: APP_MODEL_DIR = model_v2, APP_THRESHOLDS = data_meta/thresholds_v2.json (kiểm T, t_cao,
  t_thap của config bằng đúng thresholds_v2.json trước khi chép). `app/assets/model/`: `v2-aug-manh-bo-sung_fp32.tflite`
  (`6d473b30…`), `model_config.json` (`26fca455…`), `labels.csv` (`069e45f7…`). Mục 6 ở trên ("Không tích hợp v2") là
  trạng thái trước quyết định này.
- Fixture Dart `app/test/fixtures/ba_muc_dev_ext.json` sinh lại từ logits dev_ext của v2 (src/xuat_fixture_ba_muc.py):
  logic 3 mức Dart khớp Python 233/233 ảnh (mức, top-3, MSP); đếm mức nhan 76 / coTheLa 86 / tuChoi 71.
- App: versionName 1.1.0 (versionCode 3); trang Giới thiệu thêm thẻ "Phiên bản" (app 1.1.0, model 2.0.0
  (v2-aug-manh-bo-sung) + trạng thái). pytest 131 passed; flutter analyze không lỗi; flutter test 141 passed.
- APK release `app/build/app/outputs/flutter-apk/app-release.apk` (55 243 634 byte, SHA-256 `18e868ab…`), model
  trong APK đúng SHA-256 trên. Cài qua adb lên Xiaomi (versionName 1.1.0), mở app không lỗi FATAL. Chưa đo lại
  trên điện thoại như docs/device_check_report.md (v1).
