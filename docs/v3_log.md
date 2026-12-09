# Nhật ký v3 (vòng cuối, hạn 2026-12-11)

## 0. Phạm vi và quy tắc (người dùng, 2026-12-09)

- Chạy tự động như v2. Không đụng v1, v2, test_ext, test_v2 (test_v2 chỉ đọc ở bước 6, một lần cho v3).
- Train v3 = train v2 (train cũ + data_meta/v2_train_extra.csv ok) TRỪ 4 ảnh nhiễu V2W-07-0165, V2I-07-0186,
  V2W-07-0008, V2W-07-0155 (nêu trong kiểm tra bí đỏ 2026-12-09), CỘNG ảnh bổ sung v3:
  - 7 bí đỏ: 80–120 ảnh butternut / bí hồ lô (Cucurbita moschata) và bí tròn kiểu kabocha; KHÔNG thêm bí ngô cam
    Halloween. Bí hồ lô là lớp 7, khác bầu hồ lô (lớp 14).
  - 16 khoai lang, 29 nhãn, 15 củ cải trắng, 17 rau muống, 30 vải: mỗi lớp 60–100 ảnh.
  - Nguồn train: Wikimedia, iNaturalist, Openverse/Flickr (Openverse được phép cho train lần này). Không Open Images.
    Bắt buộc loại mọi tác giả có trong test_v2, test_ext, dev_ext; lọc trùng pHash ≤ 6 + cosine ≥ 0,95 với mọi tập.
  - Lọc bằng CLIP + Claude tự xem; contact sheet runs/v3_data/review/.
- Train Kaggle cấu hình giống hệt v2 (seed 42); QUEUED > 20 phút thì dừng báo người dùng.
- T trên val_sạch; t_cao/t_thap trên dev_ext theo đúng quy tắc v1/v2.
- Quy tắc chọn model (bước 4) chốt trong log này TRƯỚC khi chạy test_v2.
- Bước 7 (8 ảnh bí đỏ tự chụp, giả thuyết ghi trước trong docs/kiem_tra_bi_do_tu_chup.md).

## 1. Dữ liệu train bổ sung v3

### 1.1 Tải ứng viên (src/v3_train_fetch.py, 2026-12-09 04:15–05:21)

- Danh mục Wikimedia kiểm bằng API (list=search ns 14 + categoryinfo): "Cucurbita moschata bell group" (100 tệp, 2
  danh mục con; butternut), "Cucurbita moschata" (67), "Cucurbita maxima buttercup type" (6), "Sweet potatoes" (168, 8
  con), "Longan in the Philippines" (90), "Daikon" (154, 14 con), "Ipomoea aquatica in the Philippines" (122),
  "Litchi chinensis" (75, 16 con). Không có danh mục "Butternut squash" (0 tệp).
- iNaturalist: C. moschata 122869, C. maxima 122866, nhãn 191503, vải 223964 (ảnh có quả trước rồi tất cả); v2 đã dùng
  hết 10 trang đầu nên v3 bỏ url đã gặp ngay khi gom và đi tới 40 trang (lần chạy đầu ra +0 do lỗi này, đã sửa).
  Không lấy iNat cho khoai lang / củ cải / rau muống (v2: gần như toàn ảnh hoa, lá, CLIP loại 69/70, 216/218, 51/71).
- Openverse (chỉ kết quả Flickr; CC0 / BY / BY-SA / BY-NC): từ khóa trong src/v3_train_fetch.py (OV). Lớp 7 không
  dùng từ khóa "pumpkin" đơn lẻ.
- Bỏ khi tải: url đã có (external, test_v2, mọi ứng viên v2); tác giả trùng dev_ext / test_ext / test_v2 (tên, login
  iNat, user Flickr); tối đa 4 ảnh / tác giả / lớp; cạnh ngắn < 224.
- Wikimedia trả HTTP 429 (chờ 600 s theo Retry-After) vài lần; không lỗi khác.
- Kết quả: 1427 ứng viên, 311 MB (data/raw/v3_extra/):

  | lớp | wikimedia | inaturalist | openverse | tổng |
  |---|---|---|---|---|
  | 7 bí đỏ | 66 | 92 | 151 | 309 |
  | 16 khoai lang | 61 | — | 183 | 244 |
  | 29 nhãn | 1 | 41 | 126 | 168 |
  | 15 củ cải trắng | 61 | — | 201 | 262 |
  | 17 rau muống | 0 | — | 141 | 141 |
  | 30 vải | 61 | 41 | 201 | 303 |

### 1.2 Lọc tự động + duyệt tay đợt 1 (src/v3_train_filter.py, data_meta/v3_train_review.txt)

Lọc tự động (tác giả, sha/pHash ≤ 6 và cosine ≥ 0,95 với train/val/oos_val/de_danh/khac_pool/external/test_v2/ứng viên
v2, trùng nội bộ, CLIP clip-vit-large-patch14 với nhãn âm; trần 120 ảnh lớp 7, 100 lớp khác, chọn seed 42):

| lớp | ok | loại tự động | dư (vượt trần) |
|---|---|---|---|
| 7 | 120 | 132 | 57 |
| 15 | 99 | 163 | 0 |
| 16 | 77 | 167 | 0 |
| 17 | 45 | 96 | 0 |
| 29 | 45 | 123 | 0 |
| 30 | 66 | 237 | 0 |

Claude xem toàn bộ contact sheet runs/v3_data/review/ (cả ảnh ok và ảnh dư), loại tay 308 ảnh (lý do từng ảnh trong
data_meta/v3_train_review.txt): chủ yếu món đã nấu (rau muống xào, súp bí, chè nhãn, oden), chỉ hoa/lá (iNat bí đỏ),
bí cam kiểu Halloween/bí cảnh/bí trắng/acorn (lớp 7, theo prompt), củ cải đỏ/tím (lớp 15), đồ uống/đóng gói, quá xa,
nhiều lớp trong ảnh. Còn lại sau duyệt: 7: 50; 15: 41; 16: 39; 17: 6; 29: 22; 30: 51 — mọi lớp dưới mức prompt
(7: 80–120; khác: 60–100) -> tải đợt 2 (mục 1.3). Không đảo quyết định loại của CLIP (như v2).

### 1.3 Tải đợt 2 (src/v3_train_fetch.py --dot 2, 2026-12-09 06:35–07:33)

Danh mục Wikimedia mới (kiểm bằng API, số tệp theo categoryinfo): Cucurbita maxima kabocha group (47), Ipomoea aquatica
(145, độ sâu 0 — không lấy danh mục con "Stir fried water spinach"…), Stacks of Chinese water spinach (7), Ipomoea
aquatica harvest (2), Dimocarpus longan (fruit) (150), Dimocarpus longan (90), Lychees (85), Litchi chinensis (fruit)
(49). Từ khóa Openverse mới: bảng OV2 trong src/v3_train_fetch.py (nhắm quả/củ nguyên, bó rau sống, chợ). Cùng quy tắc
bỏ url đã có và tác giả của dev_ext/test_ext/test_v2.

| lớp | wikimedia | openverse | tổng đợt 2 |
|---|---|---|---|
| 7 | 20 | 201 | 221 |
| 15 | — | 55 | 55 |
| 16 | — | 135 | 135 |
| 17 | 50 | 221 | 271 |
| 29 | 51 | 7 | 58 |
| 30 | 51 | 80 | 131 |

Tổng 871 ảnh; thư mục data/raw/v3_extra 470 MB (cả hai đợt). Openverse nhãn chỉ +7: hầu hết kết quả đã gặp ở đợt 1 /
v2 hoặc trùng tác giả bị cấm.

### 1.4 Lọc + duyệt tay đợt 2

Lọc tự động chạy lại trên toàn bộ 2298 ứng viên (CLIP tính thêm cho ảnh mới; quyết định duyệt tay đợt 1 giữ nguyên).
Claude xem bảng runs/v3_data/review_dot2/ (chỉ ảnh đợt 2 còn ok/dư: 7: 135; 15: 15; 16: 27; 17: 41; 29: 17; 30: 39),
loại tay thêm 191 ảnh (tổng 499 dòng trong data_meta/v3_train_review.txt). Lớp 7 đợt 2 phần lớn là bí cam Halloween,
bí khắc, tượng bí Kusama, bí cảnh lẫn lộn — đều loại theo prompt. Lớp 17 đợt 2 phần lớn vẫn là rau muống xào.
Còn lại sau duyệt đợt 2: 7: 71; 15: 44; 16: 47; 17: 16; 29: 30; 30: 84 -> tải đợt 3 (cuối) cho 7, 15, 16, 17, 29.

### 1.5 Tải đợt 3 + duyệt tay đợt 3 + chốt (2026-12-09)

Tải đợt 3 (`--dot 3`, từ khóa WM3/INAT3/OV3 trong src/v3_train_fetch.py), 449 ứng viên:
wikimedia honeynut +6 (lớp 7), củ cải +35 (lớp 15); iNaturalist rau muống (taxon 164077) +151; Openverse bí đỏ +151,
khoai lang +106. Openverse trả HTTP 429 liên tục từ ≈ 08:35 (lúc đang gom ứng viên nhãn), mỗi truy vấn chờ 3 × 600 s
rồi bỏ; đến 15:03 vẫn 429 (thử lại 1 lần bằng curl: 429) -> dừng tiến trình. Nhãn, củ cải, rau muống đợt 3 không có
phần Openverse (chưa ảnh nào của các lớp này bị tải dở; ứng viên Openverse chỉ ghi sau khi gom xong).

Lọc tự động lại (runs/v3_filter_stdout3.txt), rồi Claude xem runs/v3_data/review_dot3/ (mọi ảnh đợt 3 còn lại sau CLIP),
loại tay thêm 98 ảnh (tổng file duyệt: 597 dòng): lớp 7 chủ yếu bí cam Halloween, bí cảnh, spaghetti/delicata/acorn,
mèo/khăn/đồ trang trí; lớp 15 củ tròn hồng, chỉ lá, lẫn quả khác; lớp 16 người chiếm chính, khoai chiên/nghiền, chỉ lá;
lớp 17 (iNat, cây đang mọc) ảnh quá xa, thưa, cỏ chiếm chính, có chữ chèn. Giữ ảnh rau muống đang mọc rõ lá/thân
(không có ảnh bó rau ở chợ trong đợt 3).

Chốt (runs/v3_filter_stdout3b.txt): **350 ảnh bổ sung v3**; data_meta/v3_train_tong.csv = v2 ok 1216 − 4 nhiễu + 350
= 1562 dòng.

| lớp | wikimedia | inaturalist | openverse (Flickr) | tổng v3 | mức prompt | đạt? |
|---|---|---|---|---|---|---|
| 7 bí đỏ | 28 | 6 | 46 | 80 | 80–120 | đạt (sát mức dưới) |
| 15 củ cải trắng | 30 | 0 | 29 | 59 | 60–100 | thiếu 1 |
| 16 khoai lang | 17 | 0 | 35 | 52 | 60–100 | thiếu 8 |
| 17 rau muống | 8 | 29 | 8 | 45 | 60–100 | thiếu 15 |
| 29 nhãn | 8 | 0 | 22 | 30 | 60–100 | thiếu 30 |
| 30 vải | 43 | 5 | 36 | 84 | 60–100 | đạt |

Giấy phép 350 ảnh: CC BY-NC 2.0 74, CC BY 2.0 65, CC BY-SA 4.0 49, CC BY-SA 2.0 46, CC BY-SA 3.0 41, CC BY-NC 35,
CC0 15, CC BY 3.0 8, CC BY 4.0 6, CC BY-SA 2.5 4, CC BY 3, khác (bản địa hóa BY/BY-SA) 4.
Thiếu so với prompt ở 4 lớp: nguồn mở cho ra phần lớn món đã nấu, cây/lá, bí Halloween; Openverse bị chặn ở đợt 3; hạn
2026-12-11 không cho thêm vòng tải. Quyết định (Claude, không dừng hỏi vì prompt không quy định khi thiếu): train v3 với
số hiện có, ghi rõ hạn chế này; không nới tiêu chí duyệt để đủ số.

## 2. Train v3 trên Kaggle (2026-12-09)

- Cấu hình giống hệt v2 (kaggle/compare_b.ipynb, RUNS): mobilenetv3_large_100.ra_in1k, aug mạnh, LS 0,1, 15 epoch,
  patience 4, seed 42, cap 800/lớp/epoch; chỉ khác `--extra_csv data_meta/v3_train_tong.csv` (1212 ảnh bổ sung v2 +
  350 ảnh v3). Kiểm trên máy trước khi đẩy: load_extra_rows đọc 1562 dòng (V2 1212, V3 350), 0 tệp thiếu, 4 ảnh nhiễu
  không còn; pytest 131 passed.
- Dataset Private datn-v3-extra (`kaggle_kernel.py v3_tao`): 350 ảnh ok + v3_train_extra.csv, 27,6 MB; không ảnh
  test/dev. Gói mã datn-code cập nhật (có v3_train_tong.csv).
- Lần 1 (15:35, RUNNING ngay): ERROR sau ≈ 2 phút ở cell đầu — tìm thấy 2 thư mục chứa v2_train_extra.csv (dataset
  datn-v2-extra và data_meta/ của gói mã). Sửa: thư mục ảnh bổ sung phải chứa tệp đánh dấu VÀ thư mục con wikimedia/.
  Không đổi gì về dữ liệu hay cấu hình train. Lần 2 đẩy 15:40.
- Lần 2: RUNNING ngay, COMPLETE 16:55 (4510 s ≈ 75 phút, T4). Tải runs/_kaggle_out/v3-aug-manh-bo-sung/v2/
  ket_qua_v3-aug-manh-bo-sung.zip, giải nén vào runs/v3-aug-manh-bo-sung/.
- Log: `train=26418 val=6210 cap=800 ...` (= 26072 của v2 − 1216 + 1562: đủ ảnh bổ sung; dòng log in
  `bo_sung_v2=1212` vì chỉ đếm bo_nguon V2, 350 ảnh V3 nằm trong train=26418). n_train mỗi epoch 20240 (v2 20084).
  15/15 epoch, best = epoch 15 (như v1, v2).
- val_sạch (n 5007): top-1 0,9776 (v2 0,9784), top-3 0,9932 (v2 0,9936), macro-F1 0,9753 (v2 0,9762).
  val đầy đủ top-1 0,9818 (v2 0,9826).


## 3. Hiệu chỉnh T, ngưỡng 3 mức, đánh giá dev_ext (2026-12-09)

- `python -I src/eval_dev_ext.py --run_dir runs/v3-aug-manh-bo-sung --device cpu` (OMP_NUM_THREADS=1), cùng mã và quy
  tắc như v1/v2: T khớp trên toàn val_sạch; t_cao/t_thap theo ba_muc (OOS chấp nhận thẳng ≤ 15%, OOS lọt ≤ 50% trọng số
  nhóm, tối đa (a)+(b)), chọn trên CHÍNH dev_ext → số lạc quan.
- v3: T = 0,5921 (v2 0,6098); t_cao = 0,99069 (v2 0,99278); t_thap = 0,87334 (v2 0,85973).
  Ghi data_meta/thresholds_v3.json (cùng cấu trúc thresholds_v2.json; script sinh kiểm hồi quy trên v2: mọi trường khớp).
- dev_ext trong phạm vi (n 182):

  | chỉ số | v2 v2-aug-manh-bo-sung | v3 v3-aug-manh-bo-sung |
  |---|---|---|
  | top-1 | 0,8352 | 0,8516 [0,797; 0,896] |
  | top-3 | 0,9286 | 0,9286 |
  | macro-F1 | 0,8309 | 0,8454 |
  | ECE sau T / NLL sau T | 0,071 / 0,639 | 0,071 / 0,550 |
  | AUROC msp (OOS) | 0,7264 | 0,7834 |
  | (a) chấp nhận đúng | 39,0% | 47,8% |
  | chấp nhận sai | 0,0% | 0,0% |
  | (b) có thể là, đúng trong top-3 | 35,7% | 27,5% |
  | có thể là, không trong top-3 | 0,5% | 0,5% |
  | (c) từ chối | 24,7% | 24,2% |
  | **(a)+(b)** | **74,73%** | **75,27%** |
  | OOS chấp nhận / có thể là / từ chối (trọng số nhóm; số ảnh) | 9,2% (5) / 39,0% (20) / 51,8% (26) | 4,4% (2) / 44,7% (22) / 50,9% (27) |
  | **OOS lọt** | **48,25%** | **49,12%** |

- So theo cặp (`src/v2_so_sanh_dev.py --cu v2 --moi v3 --tap dev_ext`, runs/v3-aug-manh-bo-sung/dev_ext/so_cap_v2.json;
  bootstrap 2000, rng 42): top-1 v3 − v2 = +1,6 điểm % [−2,7; +6,0] (chỉ v2 đúng 8, chỉ v3 đúng 11); (a)+(b) +0,5
  [−4,9; +6,6] (14 / 15); OOS lọt +0,9 [−15,4; +18,4]; OOS chấp nhận thẳng −4,8 [−13,6; +4,4]. Mọi CI chứa 0.
- Theo lớp nhắm tới (dev_ext, đúng/n, v2 → v3): bí đỏ 5/5 → 5/5; củ cải trắng 2/4 → 2/4; khoai lang 3/6 → 6/6;
  rau muống 4/4 → 4/4; nhãn 3/6 → 6/6; vải 8/8 → 8/8. Bầu (lớp 14, không bổ sung) 2/8 → 1/8. n mỗi lớp rất nhỏ.
- Cặp dễ nhầm (tỉ lệ nhầm trong nhóm, dev_ext, v3; v2 trong ngoặc): bông cải xanh–súp lơ 0/10 (0/10); bầu–dưa leo
  0/13 (0/13); chôm chôm–vải 0/15 (0/15); mít–sầu riêng 0/17 (1/17); nhãn–vải 0/14 (0/14).
- Mít/sầu riêng theo dạng ảnh (v3; v2 trong ngoặc): mít nguyên quả 2/3 (2/3), mít múi 5/5 (4/5), sầu riêng nguyên quả
  6/6 (6/6), sầu riêng múi 1/3 (2/3).

## 4. Quy tắc chọn model cho app (CHỐT 2026-12-09 ≈ 04:25, TRƯỚC khi có bất kỳ số nào của v3 và trước test_v2)

Nguyên văn yêu cầu: "chọn v3 nếu top-1 v3 ≥ top-1 v2 − 1 điểm VÀ (a)+(b) v3 ≥ (a)+(b) v2 − 2 điểm VÀ OOS lọt v3 ≤
OOS lọt v2 + 5 điểm; ngược lại giữ v2."

- Đo trên dev_ext, mỗi model với T và t_cao/t_thap của chính nó (v2: data_meta/thresholds_v2.json; v3:
  data_meta/thresholds_v3.json, chọn bằng đúng quy tắc ba_muc của v1/v2). "Điểm" = điểm phần trăm (0,01).
- OOS lọt = chấp nhận + "có thể là" trên 51 ảnh ngoài phạm vi, trọng số mỗi nhóm = 1 (như ba_muc).
- Mốc v2 (runs/v2-aug-manh-bo-sung/dev_ext/summary.json, chưa làm tròn):
  top-1 = 0.8351648351648352; (a)+(b) = 0.7472527472527473; OOS lọt = 0.4824561403508773.
- Ngưỡng chọn v3: top-1 v3 ≥ 0.8251648351648352; (a)+(b) v3 ≥ 0.7272527472527472; OOS lọt v3 ≤ 0.5324561403508773.
  So trên số chưa làm tròn. test_v2 KHÔNG dùng để chọn.
- **Kết quả áp quy tắc (2026-12-09 ≈ 17:20, TRƯỚC khi chạy test_v2):**
  top-1 v3 0.8516483516483516 ≥ 0.8251648351648352 (đạt); (a)+(b) v3 0.7527472527472527 ≥ 0.7272527472527472 (đạt);
  OOS lọt v3 0.4912280701754388 ≤ 0.5324561403508773 (đạt) → **chọn v3 cho app** (bước 8: tích hợp, APK 1.2.0).

## 5. Export LiteRT, verify, freeze_v3.md (2026-12-09)

- `make_model_config.py --run_dir runs/v3-aug-manh-bo-sung --version 3.0.0 --thresholds data_meta/thresholds_v3.json
  --out_dir model_v3` (không đụng model/, model_v2/). Đẩy gói mã (có model_v3/), kernel `export-v3`
  (kaggle/export_v3.ipynb: chỉ khác export_v2 ở RUN, CFG_DIR, tên zip) → COMPLETE 135 s. SHA-256 best.pt khớp config;
  lệch logit lớn nhất 8 tensor ngẫu nhiên 5.48e-06. .tflite 17 052 028 byte, SHA-256 d7de15a6….
- verify_export trên máy (1 luồng): val_sạch 5007 ảnh và dev_ext 233 ảnh trùng top-1 / top-3 / quyết định 3 mức 100%,
  lệch logit lớn nhất 5.9e-05 / 1.3e-05. Báo cáo docs/export_report_v3.md, docs/export_report_v3_dev_ext.md.
- docs/freeze_v3.md. Commit 7303cba (trước test_v2).

## 6. test_v2 (một lần) và so theo cặp với v2 (2026-12-09)

**test_v2 đã dùng một lần để so v1–v2; v3 được thiết kế dựa trên kiểm tra thành phần train và ảnh tự chụp, không dựa trên lỗi test_v2.**

- `eval_test.py --run_dir runs/v3-aug-manh-bo-sung --tap test_v2 --thresholds data_meta/thresholds_v3.json
  --freeze docs/freeze_v3.md --report docs/test_v2_result_v3.md --confirm-final` lúc 2026-12-09T17:10:13 (một lần;
  data_meta/test_runs.csv trạng thái `xong`). Chạy SAU khi đã áp quy tắc bước 4 và commit (785a1ed) + freeze (7303cba).
  Logits runs/v3-aug-manh-bo-sung/test_v2/logits.npz (SHA-256 c524d84c…).
- test_v2 (402 trong / 69 ngoài phạm vi, 19 nhóm), v2 lấy từ lần chạy 03:04:21 (không chạy lại):

  | chỉ số | v2 | v3 | v3 − v2 theo cặp [CI 95%] |
  |---|---|---|---|
  | top-1 | 0,8781 [0,846; 0,908] | 0,8930 [0,861; 0,923] | +1,5 điểm [−1,2; +4,2] (chỉ v2 đúng 14, chỉ v3 đúng 20) |
  | top-3 | 0,9602 | 0,9627 | |
  | macro-F1 | 0,8607 | 0,8742 | |
  | ECE / NLL sau T | 0,049 / 0,482 | 0,038 / 0,411 | |
  | (a) chấp nhận đúng | 45,0% (181) | 52,2% (210) | |
  | chấp nhận sai | 0,5% (2) | 0,0% (0) | |
  | (b) có thể là, đúng top-3 | 35,6% (143) | 27,6% (111) | |
  | (c) từ chối | 18,2% (73) | 19,4% (78) | |
  | (a)+(b) | 80,6% | 79,9% | −0,7 điểm [−4,5; +2,5] (27 / 24) |
  | OOS lọt (trọng số nhóm) | 31,1% | 41,8% | **+10,7 điểm [+2,1; +19,7]** |
  | OOS chấp nhận thẳng | 1,3% | 2,6% | +1,3 [0,0; +4,0] |
  | AUROC msp (OOS) | 0,856 | 0,823 | |

  (bootstrap theo cặp 2000 lần, rng 42; trong phạm vi lấy lại ảnh, ngoài phạm vi lấy lại nhóm;
  runs/v3-aug-manh-bo-sung/test_v2/so_cap_v2.json.)
- Đọc kết quả: top-1 và (a)+(b) của v3 tương đương v2 (CI chứa 0). Ảnh ngoài phạm vi lọt qua của v3 **cao hơn v2 có
  ý nghĩa thống kê** (+10,7 điểm, CI không chứa 0), dù trên dev_ext hai model gần bằng nhau (49,1% so với 48,2%). Tức
  là quy tắc chọn trên dev_ext (51 ảnh OOS / 19 nhóm) không phát hiện được khác biệt này. Không đổi lựa chọn (test_v2
  không dùng để chọn; quy tắc đã chốt trước).
- Theo lớp (đúng/n, v2 → v3), các lớp bổ sung ảnh: bí đỏ 14/15 → 14/15; củ cải trắng 11/13 → 12/13; khoai lang 5/12 →
  11/12; rau muống 2/6 → 4/6; nhãn 7/8 → 8/8; vải 6/6 → 6/6. Lớp khác thay đổi: bầu 4/9 → 1/9 (bầu → củ cải trắng 3,
  → xoài 3, → chuối 2); khoai tây 14 → 12; cà chua 14 → 13; bắp cải 14 → 13; khổ qua 12 → 11; dưa leo 15 → 14;
  thanh long 14 → 13; dứa 15 → 14; hành tây 14 → 15; chuối 13 → 14; cam 13 → 14; xoài 13 → 15; dưa hấu 10 → 12.
  Nhầm khoai lang → khoai tây (v2: 6 ảnh, nhiều nhất) không còn trong danh sách nhầm nhiều nhất của v3.
- Cặp dễ nhầm (tỉ lệ nhầm trong nhóm, test_v2; v3 và v2 giống nhau): bông cải xanh–súp lơ 0/26; bầu–dưa leo 0/24;
  chôm chôm–vải 0/20; mít–sầu riêng 1/29 (3,4%); nhãn–vải 0/14.
- Mít/sầu riêng theo dạng ảnh (v3; v2 giống hệt): mít nguyên quả 12/12, mít múi 1/2, sầu riêng nguyên quả 5/6,
  sầu riêng múi 8/9.
- Báo cáo đầy đủ: docs/test_v2_result_v3.md.

## 7. 8 ảnh bí đỏ tự chụp (kiểm tra định tính)

- **Chưa chạy được**: data/own/ (trong_pham_vi/, ngoai_pham_vi/) vẫn không có tệp nào (kiểm 2026-12-09 ≈ 17:15).
  Giả thuyết ghi trước trong docs/kiem_tra_bi_do_tu_chup.md giữ nguyên, không sửa. Khi có ảnh: chạy v1, v2, v3 trên
  8 ảnh (top-3, MSP, mức 3 mức, kiểu ảnh gán bằng mắt trước khi xem dự đoán) như mô tả trong tệp đó.

## 8. Tích hợp v3 vào app 1.2.0 (bước 4 chọn v3)

- `src/sync_app_assets.py`: APP_MODEL_DIR = model_v3, APP_THRESHOLDS = data_meta/thresholds_v3.json (kiểm T, t_cao,
  t_thap của config bằng đúng thresholds_v3.json trước khi chép). app/assets/model/: v3-aug-manh-bo-sung_fp32.tflite
  (d7de15a6…), model_config.json (b282ed1e…), labels.csv (069e45f7…); .tflite v2 trong assets bị thay (bản gốc vẫn ở
  model_v2/).
- Fixture Dart app/test/fixtures/ba_muc_dev_ext.json sinh lại từ logits dev_ext của v3 (src/xuat_fixture_ba_muc.py):
  logic 3 mức Dart khớp Python 233/233 ảnh; đếm mức nhan 89 / coTheLa 73 / tuChoi 71 (cập nhật số đếm cố định trong
  test/decision_test.dart; v2 là 76/86/71).
- versionName 1.2.0 (versionCode 4), kPhienBanApp '1.2.0'; test Dart model_config/giới thiệu đổi sang 3.0.0 /
  v3-aug-manh-bo-sung. pytest 131 passed; dart format không đổi tệp; flutter analyze không lỗi; flutter test 141 passed.
- APK release `app/build/app/outputs/flutter-apk/app-release.apk` (55 243 614 byte, SHA-256 `5cb92132…`), aapt:
  versionName 1.2.0, versionCode 4; model trong APK đúng SHA-256 trên. Lúc build adb không thấy thiết bị; 2026-12-09
  18:13 (người dùng yêu cầu "cài đi") cài qua adb lên Xiaomi 2406APNFAG: `adb install -r` Success, dumpsys versionName
  1.2.0 / versionCode 4; mở app chạy (có pid), logcat không có FATAL. Chưa đo lại trên điện thoại.

### App 1.2.1 — thiết kế lại màn Xếp hạng (người dùng góp ý sau khi cài 1.2.0, 2026-12-09)

- Góp ý: nút "ⓘ Về …" nhỏ, khó thấy; khối 21 chip chất dinh dưỡng trông bừa → đề xuất danh sách cuộn.
- Sửa (chỉ giao diện, không đổi model/số liệu): bỏ khối chip; thay bằng ô chọn lớn (nhóm · đơn vị, tên chất 22 pt,
  mũi tên ▾) mở danh sách cuộn từ dưới lên, chia nhóm Thành phần chính / Vitamin / Khoáng chất / Khác theo bảng `chat`
  (dấu ✓ ở chất đang chọn, đơn vị bên phải, ghi chú như "tiền chất vitamin A"); nút "ⓘ" tròn 64 px nền màu nhấn đặt
  cạnh ô chọn (mở trang về chất đang chọn, giữ key `mo_chat`).
- Test Dart chọn chất qua danh sách mới (screens_test, sao_nguon_test). dart format không đổi tệp; flutter analyze
  không lỗi; flutter test 141 passed. versionName 1.2.1 (versionCode 5). APK SHA-256 `bce21586…`; cài qua adb lên
  Xiaomi (versionName 1.2.1), mở app không lỗi FATAL, chụp màn hình Xếp hạng + danh sách chất hiển thị đúng.
