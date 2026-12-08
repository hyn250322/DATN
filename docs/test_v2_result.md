# Kết quả test_v2: v1 và v2

Chạy **một lần cho mỗi model** bằng `src/eval_test.py --tap test_v2 --confirm-final` (log `data_meta/test_runs.csv`):
- v1 `b1-aug-manh` lúc 2026-12-09T03:03:26, ngưỡng từ `data_meta/thresholds.json` (docs/freeze.md);
- v2 `v2-aug-manh-bo-sung` lúc 2026-12-09T03:04:21, ngưỡng từ `data_meta/thresholds_v2.json` (docs/freeze_v2.md).

Model cho app đã được chọn **trước** lần chạy này, theo quy tắc chốt sẵn trên dev_ext (docs/v2_log.md mục 5): **giữ v1**.
test_v2 không dùng để chọn model và không làm thay đổi lựa chọn đó.

Báo cáo đầy đủ của từng model (theo lớp, 10 cặp nhầm nhiều nhất, hiệu chỉnh, từ chối, so với dev_ext và val_sạch):
`docs/test_v2_result_v1.md`, `docs/test_v2_result_v2.md`.
Logits: `runs/<run>/test_v2/logits.npz`.

## 0. Tập test_v2

- 471 ảnh công khai, **không phải ảnh tự chụp**:
  - 402 ảnh trong phạm vi (30 lớp);
  - 69 ảnh ngoài phạm vi, chia 19 nhóm.
- Nguồn: Open Images V7 (192 ảnh trong phạm vi) và Openverse/Flickr (210 ảnh trong phạm vi), giấy phép CC.
- Chuẩn bị tập:
  - Tác giả không có trong mọi tập khác; mỗi tác giả tối đa 2 ảnh/lớp.
  - Lọc trùng với mọi tập (pHash ≤ 6, cosine ≥ 0,95).
  - Duyệt nhãn bằng tay, không dùng model nào (lý do loại: data_meta/test_v2_review.txt).
- Khóa trước khi chọn ảnh train v2: docs/test_v2_lock.md, SHA-256 `f3bf724a…`.
- Số ảnh theo lớp (tối đa 15):

  | Số ảnh | Lớp |
  |---|---|
  | 15 | 19 lớp còn lại |
  | 14 | 22, 26, 27 |
  | 13 | 15 |
  | 12 | 16 |
  | 11 | 10 |
  | 10 | 25 |
  | 9 | 14 |
  | 8 | 29 |
  | 6 | 17, 30 |

- Bootstrap dùng percentile, 2000 lần, seed 42.

## 1. v1 so với v2 trên dev_ext và test_v2

dev_ext dùng để chọn T và ngưỡng của mỗi model, nên số dev_ext lạc quan. test_v2 là số không thiên lệch.

| Chỉ số | dev_ext v1 | dev_ext v2 | **test_v2 v1** | **test_v2 v2** |
|---|---|---|---|---|
| n trong / ngoài phạm vi (nhóm) | 182 / 51 (19) | 182 / 51 (19) | 402 / 69 (19) | 402 / 69 (19) |
| top-1 [CI 95%] | 0,7967 [0,736; 0,852] | 0,8352 [0,780; 0,885] | **0,8408** [0,803; 0,876] | **0,8781** [0,846; 0,908] |
| top-3 | 0,9121 | 0,9286 | 0,8930 [0,863; 0,923] | 0,9602 [0,940; 0,980] |
| macro-F1 | 0,7758 | 0,8309 | 0,8071 [0,765; 0,835] | 0,8607 [0,816; 0,893] |
| ECE trước → sau T | 0,159 → 0,092 | 0,121 → 0,071 | 0,143 → 0,073 | 0,112 → 0,049 |
| NLL sau T | 0,835 | 0,639 | 0,730 | 0,482 |
| AUROC từ chối msp / energy / margin | 0,731 / 0,706 / 0,732 | 0,726 / 0,700 / 0,723 | 0,796 / 0,768 / 0,791 | 0,856 / 0,810 / 0,854 |
| FPR@TPR95 (msp) | 0,912 | 0,851 | 0,791 | 0,733 |
| 3 mức, trong phạm vi: (a) chấp nhận đúng | 36,8% | 39,0% | 50,5% (203) | 45,0% (181) |
| (a') chấp nhận sai | 0,5% | 0,0% | 0,2% (1) | 0,5% (2) |
| (b) có thể là, đúng trong top-3 | 41,8% | 35,7% | 31,1% (125) | 35,6% (143) |
| (b') có thể là, không trong top-3 | 3,3% | 0,5% | 3,0% (12) | 0,7% (3) |
| (c) từ chối | 17,6% | 24,7% | 15,2% (61) | 18,2% (73) |
| **(a)+(b)** | **78,6%** | **74,7%** | **81,6%** | **80,6%** |
| 3 mức, ngoài phạm vi (trọng số nhóm): chấp nhận thẳng | 13,6% | 9,2% | 9,4% (6 ảnh) | 1,3% (1 ảnh) |
| có thể là | 36,4% | 39,0% | 48,5% (34) | 29,7% (21) |
| từ chối | 50,0% | 51,8% | 42,1% (29) | 68,9% (47) |
| **lọt (chấp nhận + có thể là)** | 50,0% | 48,2% | **57,9%** | **31,1%** |

Ngưỡng là số cố định lấy từ freeze:
- v1: T 0,5754, t_cao 0,99098, t_thap 0,72781;
- v2: T 0,6098, t_cao 0,99278, t_thap 0,85973.

Khi chọn ngưỡng trên dev_ext, ràng buộc là OOS lọt ≤ 50%. Trên test_v2, v1 vượt ràng buộc này (57,9%); v2 đạt 31,1%.

top-1 trên test_v2 theo nguồn:

| Nguồn | v1 | v2 |
|---|---|---|
| Open Images | 170/192 = 0,885 | 175/192 = 0,911 |
| Openverse/Flickr | 168/210 = 0,800 | 178/210 = 0,848 |

## 2. So sánh theo cặp v1–v2 (cùng ảnh)

Tính bằng `src/v2_so_sanh_dev.py --tap {dev_ext,test_v2}`, kết quả ở `runs/v2-aug-manh-bo-sung/<tập>/so_cap_v1.json`.
- Bootstrap theo cặp 2000 lần, numpy default_rng(42).
- Trong phạm vi: lấy lại ảnh. Ngoài phạm vi: lấy lại nhóm, mỗi nhóm trọng số 1.
- Mỗi model dùng T và ngưỡng của chính nó.
- Số tính lại từ logits đã được assert là khớp các số đã báo.

| Tập | Chỉ số | v1 | v2 | v2 − v1 (điểm %) [CI 95%] | chỉ v1 đạt | chỉ v2 đạt |
|---|---|---|---|---|---|---|
| dev_ext | top-1 | 0,7967 | 0,8352 | +3,8 [−1,1; +8,8] | 8 | 15 |
| dev_ext | (a)+(b) | 0,7857 | 0,7473 | −3,8 [−9,9; +2,2] | 20 | 13 |
| dev_ext | OOS lọt | 0,500 | 0,482 | −1,8 [−15,8; +13,2] | — | — |
| dev_ext | OOS chấp nhận thẳng | 0,136 | 0,092 | −4,4 [−16,2; +6,6] | — | — |
| **test_v2** | top-1 | 0,8408 | 0,8781 | **+3,7 [+0,5; +7,2]** | 16 | 31 |
| **test_v2** | (a)+(b) | 0,8159 | 0,8060 | −1,0 [−4,7; +2,7] | 34 | 30 |
| **test_v2** | OOS lọt | 0,579 | 0,311 | **−26,8 [−38,4; −14,7]** | — | — |
| **test_v2** | OOS chấp nhận thẳng | 0,094 | 0,013 | **−8,1 [−16,0; −1,1]** | — | — |

Trên test_v2 có ba chênh lệch mà CI 95% không chứa 0, cả ba nghiêng về v2:
- top-1 cao hơn;
- ảnh ngoài phạm vi lọt qua ít hơn;
- ảnh ngoài phạm vi bị chấp nhận thẳng ít hơn.

(a)+(b) của hai model không khác biệt có ý nghĩa, trên cả dev_ext và test_v2.

Quy tắc chọn đã chốt trước chỉ xét top-1 và (a)+(b) trên dev_ext. Theo quy tắc đó, v1 được giữ vì (a)+(b) của v2 trên dev_ext thấp hơn 3,8 điểm, dù chênh lệch này không có ý nghĩa thống kê. Kết quả test_v2 cho thấy quy tắc này không xét đến khả năng từ chối ảnh ngoài phạm vi, là mặt v2 hơn rõ nhất. Đây chỉ là quan sát; lựa chọn không đổi vì test_v2 không được dùng để chọn.

## 3. Theo lớp trên test_v2 (số ảnh đúng top-1)

| class_id | lớp | n | v1 | v2 |
|---|---|---|---|---|
| 1 | cà chua | 15 | 13 | 14 |
| 2 | cà rốt | 15 | 15 | 15 |
| 3 | khoai tây | 15 | 9 | 14 |
| 4 | hành tây | 15 | 14 | 14 |
| 5 | tỏi | 15 | 15 | 15 |
| 6 | dưa leo | 15 | 14 | 15 |
| 7 | bí đỏ | 15 | 1 | 14 |
| 8 | bắp cải | 15 | 13 | 14 |
| 9 | súp lơ xanh | 15 | 15 | 15 |
| 10 | súp lơ trắng | 11 | 9 | 9 |
| 11 | cà tím | 15 | 15 | 15 |
| 12 | ớt | 15 | 14 | 15 |
| 13 | khổ qua | 15 | 14 | 12 |
| 14 | bầu | 9 | 0 | 4 |
| 15 | củ cải trắng | 13 | 9 | 11 |
| 16 | khoai lang | 12 | 8 | 5 |
| 17 | rau muống | 6 | 4 | 2 |
| 18 | chuối | 15 | 14 | 13 |
| 19 | cam | 15 | 15 | 13 |
| 20 | xoài | 15 | 14 | 13 |
| 21 | dưa hấu | 15 | 13 | 10 |
| 22 | thanh long | 14 | 13 | 14 |
| 23 | dứa | 15 | 15 | 15 |
| 24 | đu đủ | 15 | 14 | 14 |
| 25 | ổi | 10 | 6 | 6 |
| 26 | chôm chôm | 14 | 13 | 13 |
| 27 | mít | 14 | 13 | 13 |
| 28 | sầu riêng | 15 | 13 | 13 |
| 29 | nhãn | 8 | 7 | 7 |
| 30 | vải | 6 | 6 | 6 |

- Lớp tăng nhiều nhất:
  - bí đỏ 1 → 14 (v1 nhầm bí đỏ → hành tây 5, → cà chua 3, → cam 3);
  - khoai tây 9 → 14;
  - bầu 0 → 4.
  
  Cả ba đều thuộc nhóm được bổ sung 100–150 ảnh train.
- Lớp giảm:
  - khoai lang 8 → 5 (v2 nhầm khoai lang → khoai tây 6/12; khoai lang chỉ có 1 ảnh bổ sung);
  - dưa hấu 13 → 10;
  - rau muống 4 → 2;
  - khổ qua 14 → 12 (khổ qua → dưa leo 3);
  - cam 15 → 13.
- Mỗi lớp chỉ có 6–15 ảnh, nên chênh lệch theo từng lớp có sai số lớn.

## 4. Cặp dễ nhầm trên test_v2 (quy tắc 11, chỉ số đo được)

Tỉ lệ nhầm trong nhóm = số ảnh của nhóm bị đoán sang một lớp khác **trong** nhóm / tổng số ảnh của nhóm.

| Nhóm | v1 test_v2 | v2 test_v2 | v1 dev_ext | v2 dev_ext |
|---|---|---|---|---|
| bông cải xanh–súp lơ | 0/26 | 0/26 | 0/10 | 0/10 |
| bầu–dưa leo | 0/24 | 0/24 | 1/13 | 0/13 |
| chôm chôm–vải | 0/20 | 0/20 | 0/15 | 0/15 |
| mít–sầu riêng | 1/29 | 1/29 | 1/17 | 1/17 |
| nhãn–vải | 0/14 | 0/14 | 0/14 | 0/14 |

Nhầm *trong* nhóm hiếm. Lỗi chủ yếu là đoán ra **ngoài** nhóm. Trên test_v2:
- bầu: v1 0/9 đúng, v2 4/9 đúng;
- súp lơ trắng: 9/11 đúng ở cả hai model.

Ma trận con đầy đủ: mục 2c trong `docs/test_v2_result_v1.md` và `docs/test_v2_result_v2.md`.

Mít / sầu riêng theo dạng ảnh trên test_v2. Hai model cho kết quả giống hệt nhau:

| Dạng ảnh | Đúng / tổng |
|---|---|
| Mít nguyên quả | 12/12 |
| Mít múi | 1/2 |
| Sầu riêng nguyên quả | 5/6 |
| Sầu riêng múi | 8/9 |

Dạng múi chỉ có 2 ảnh mít và 9 ảnh sầu riêng.

## 5. v2 trên test_ext (CHỈ THAM KHẢO)

**test_ext đã bị nhiễm sau khi xem ảnh lỗi, chỉ tham khảo.** Ảnh lỗi của v1 trên test_ext đã được mở xem ngày 2026-12-08, xem freeze.md mục 8. Ảnh train bổ sung của v2 được chọn sau thời điểm đó.

Chạy một lần lúc 2026-12-09T03:06:01, báo cáo đầy đủ ở `docs/test_ext_result_v2.md`.

| Chỉ số (test_ext, 397 trong phạm vi / 91 ngoài phạm vi, 19 nhóm) | v1 (lần chạy chính thức 2026-12-08) | v2 (tham khảo) |
|---|---|---|
| top-1 [CI 95%] | 0,7456 [0,705; 0,788] | 0,8338 [0,798; 0,869] |
| top-3 | 0,8514 | 0,9345 |
| macro-F1 | 0,7193 | 0,8307 |
| AUROC msp | 0,764 | 0,811 |
| (a)+(b) | 74,1% | 72,3% |
| (c) từ chối trong phạm vi | 20,7% | 25,9% |
| OOS chấp nhận thẳng / lọt | 4,4% / 45,9% | 2,9% / 31,1% |

## 6. Kết luận (chỉ số đo được)

- **Model cho app: v1** theo quy tắc chốt trước. App giữ nguyên bản hiện tại 1.0.1 (model v1), không build 1.1.0.
- Trên test_v2 (không thiên lệch):
  - top-1: v1 0,841, v2 0,878, chênh +3,7 điểm [+0,5; +7,2];
  - (a)+(b): v1 81,6%, v2 80,6%, chênh −1,0 [−4,7; +2,7];
  - ảnh ngoài phạm vi lọt qua: v1 57,9%, v2 31,1%, chênh −26,8 [−38,4; −14,7].
- Ngưỡng của v1 chọn trên dev_ext không giữ được ràng buộc OOS lọt ≤ 50% trên test_v2; ngưỡng của v2 giữ được.
- Các chỉ số top-1 và (a)+(b) của test_v2 cao hơn dev_ext ở cả hai model. Một giả thuyết là test_v2 dễ hơn dev_ext, vì có bước duyệt tay loại ảnh quá xa hoặc có nhiều lớp. Giả thuyết này chưa được kiểm chứng.
