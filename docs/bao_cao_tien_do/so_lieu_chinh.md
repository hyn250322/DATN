# Bảng tra nhanh số liệu chính (kèm tệp nguồn)

Đường dẫn tính từ gốc repo. Các tệp trong `runs/` và `data/` không có trên git (gitignore), chỉ có trên máy SV. Số đều chép từ tệp, không tính lại. Riêng các số ghi "suy ra" là phép tính đơn giản từ số trong tệp.

## 1. Thời gian, lớp

| Số liệu | Giá trị | Nguồn |
|---|---|---|
| Thời gian thực hiện | 12/10/2026 – 09/01/2027; nộp 11–13/01 | docs/GIAOVIEC.md §2 (tuần 2 bắt đầu 19/10) |
| Số lớp | 30 (rau/củ dùng làm rau, rau lá, trái cây) | data_meta/classes.csv |
| Đổi lớp (20/10) | bỏ cải xanh, bưởi, gừng, xà lách, bắp ngô; thêm súp lơ trắng, bầu, củ cải trắng, nhãn, vải | docs/PROGRESS.md (mục "Đổi lớp v3", 2026-10-20) |
| Khoảng không có tiến độ | mục 2026-11-12 → mục kế tiếp 2026-12-05 | docs/PROGRESS.md |

## 2. Dữ liệu huấn luyện

| Số liệu | Giá trị | Nguồn |
|---|---|---|
| Nguồn ảnh train/val | 5 bộ Kaggle: S4 (CC BY-SA 4.0), S6 (CC0), S7 (CC0), S9 (Apache 2.0), S12 (CC0) | data_meta/sources.csv |
| Ảnh trước lọc trùng | 51 926 | docs/dedupe_report.md |
| Sau lọc trùng (SHA-256 + pHash ≤ 6) | giữ 31 071, trùng 20 851 | docs/dedupe_report.md |
| Chia train / val (theo dup_group, seed 42) | 24 856 / 6 210; rò rỉ theo nhóm / SHA / pHash: 0 | docs/split_report.md |
| Ảnh val gần trùng train (cos ≥ 0,95) | 1 203 / 6 210 (19,4%) | docs/val_leak_audit.md, docs/gioi_han_du_lieu.md |
| val_sạch | 5 007 ảnh | docs/val_leak_audit.md |
| Ảnh ngoài phạm vi công khai | oos_val 11 788; de_danh 40 739 | docs/PROGRESS.md (2026-10-26) |
| Bổ sung train v2 | 1 216 ảnh (iNaturalist 646, Wikimedia 570) | docs/v2_log.md |
| Bổ sung train v3 | 350 ảnh, 6 lớp (bí đỏ, khoai lang, nhãn, củ cải trắng, rau muống, vải); bỏ 4 ảnh nhiễu của v2 | docs/v3_log.md §0, §1.5 |
| Train v3 | 26 418 ảnh; giới hạn 800 ảnh/lớp/epoch | docs/v3_log.md §2 |
| Bí đỏ train cũ | 797 ảnh từ S4/S6, không có bí hồ lô | docs/kiem_tra_bi_do_tu_chup.md |

## 3. Tập đánh giá ngoài (ảnh công khai, chia theo tác giả)

| Số liệu | Giá trị | Nguồn |
|---|---|---|
| Ứng viên → giữ lại (Wikimedia/iNaturalist) | 1 195 → 721 | docs/external_data_report.md |
| dev_ext (chọn model, chọn ngưỡng) | 233 ảnh: 182 trong / 51 ngoài phạm vi | docs/external_data_report.md |
| test_ext | 488 ảnh: 397 trong / 91 ngoài phạm vi (19 nhóm) | docs/test_result.md |
| test_v2 (Open Images V7 + Openverse/Flickr) | 471 ảnh: 402 trong / 69 ngoài phạm vi (19 nhóm), khóa bằng SHA trước khi chạy | docs/test_v2_lock.md, docs/test_v2_result.md |
| test_ext bị nhiễm | ảnh lỗi v1 được mở xem 2026-12-08 | docs/freeze.md §8 |

## 4. So sánh kiến trúc (dev_ext, chọn v1)

| Model | top-1 dev_ext | CPU trung vị (ms) | Dung lượng (MB) | Nguồn |
|---|---|---|---|---|
| MobileNetV3-Large | 0,769 [0,709; 0,830] | 32,2 | 17,1 | docs/model_comparison.md |
| EfficientNet-Lite0 | 0,758 | 48,2 | 13,9 | như trên |
| MobileNetV3-Small | 0,681 | 15,8 | 6,3 | như trên |
| B1 aug mạnh (= v1) | top-1 0,797; (a)+(b) 78,6% | | | docs/PROGRESS.md (Phần B2), docs/test_result.md |
| B2 lớp "khác" | top-1 0,791; B2 − B1 −0,5 [−4,9; +3,8]; đoán "khác" 14/182 ảnh trong phạm vi | | | docs/PROGRESS.md (Phần B2) |

## 5. Hiệu chỉnh và ngưỡng 3 mức

| Model | Run | T | t_cao | t_thap | Nguồn |
|---|---|---|---|---|---|
| v1 | b1-aug-manh | 0,5754 | 0,99098 | 0,72781 | data_meta/thresholds.json, docs/freeze.md |
| v2 | v2-aug-manh-bo-sung | 0,6098 | 0,99278 | 0,85973 | data_meta/thresholds_v2.json |
| v3 | v3-aug-manh-bo-sung | 0,5921 | 0,99069 | 0,87334 | data_meta/thresholds_v3.json, docs/v3_log.md §3 |

Ràng buộc khi chọn ngưỡng trên dev_ext: OOS nhận thẳng ≤ 15%, OOS lọt ≤ 50% (trọng số nhóm), tối đa (a)+(b). Nguồn: docs/v3_log.md §3.

## 6. Kết quả

| Tập | Model | top-1 [CI 95%] | top-3 | (a) nhận đúng | (a)+(b) | OOS nhận thẳng | OOS lọt | AUROC | Nguồn |
|---|---|---|---|---|---|---|---|---|---|
| val_sạch | v1 | 0,978 | 0,994 | 85,2% | 97,4% | | | 0,938 | docs/test_result.md |
| dev_ext | v1 | 0,797 [0,736; 0,852] | 0,912 | 36,8% | 78,6% | 13,6% | 50,0% | 0,731 | docs/test_result.md, docs/test_v2_result.md |
| test_ext | v1 | 0,746 [0,705; 0,788] | 0,851 | 37,3% | 74,1% | 4,4% | 45,9% | 0,764 | docs/test_result.md |
| test_ext (tham khảo) | v2 | 0,834 [0,798; 0,869] | 0,935 | 37,3% | 72,3% | 2,9% | 31,1% | 0,811 | docs/test_ext_result_v2.md |
| test_v2 | v1 | 0,841 [0,803; 0,876] | 0,893 | 50,5% | 81,6% | 9,4% | 57,9% | 0,796 | docs/test_v2_result.md |
| test_v2 | v2 | 0,878 [0,846; 0,908] | 0,960 | 45,0% | 80,6% | 1,3% | 31,1% | 0,856 | docs/test_v2_result.md, docs/v3_log.md §6 |
| test_v2 | v3 | 0,893 [0,861; 0,923] | 0,963 | 52,2% | 79,9% | 2,6% | 41,8% | 0,823 | docs/test_v2_result_v3.md, runs/v3-aug-manh-bo-sung/test_v2/metrics.json |
| dev_ext | v3 | 0,852 [0,797; 0,896] | 0,929 | 47,8% | 75,3% | 4,4% | 49,1% | 0,783 | docs/v3_log.md §3 |

So theo cặp (bootstrap 2000 lần, rng 42):

| So sánh | Chỉ số | Chênh [CI 95%] | Nguồn |
|---|---|---|---|
| v2 − v1, test_v2 | top-1 | +3,7 [+0,5; +7,2] | docs/test_v2_result.md |
| v2 − v1, test_v2 | OOS lọt | −26,8 [−38,4; −14,7] | như trên |
| v2 − v1, test_v2 | (a)+(b) | −1,0 [−4,7; +2,7] | như trên |
| v2 − v1, dev_ext | (a)+(b) | −3,8 [−9,9; +2,2] (lý do quy tắc giữ v1) | như trên |
| v3 − v2, test_v2 | top-1 | +1,5 [−1,2; +4,2] | docs/v3_log.md §6 |
| v3 − v2, test_v2 | (a)+(b) | −0,7 [−4,5; +2,5] | như trên |
| v3 − v2, test_v2 | OOS lọt | +10,7 [+2,1; +19,7] | như trên |

## 7. Cặp dễ nhầm và lớp yếu

| Số liệu | Giá trị | Nguồn |
|---|---|---|
| Cặp dễ nhầm v3, test_v2 | mít–sầu riêng 1/29; bông cải xanh–súp lơ 0/26; bầu–dưa leo 0/24; chôm chôm–vải 0/20; nhãn–vải 0/14 | docs/v3_log.md §6, docs/test_v2_result_v3.md §2c |
| Mít/sầu riêng theo dạng, v3 test_v2 | mít nguyên quả 12/12, mít múi 1/2; sầu riêng nguyên quả 5/6, múi 8/9 | docs/test_v2_result_v3.md §2d |
| Lớp yếu v1, test_ext (đúng/n) | bầu 2/14, bí đỏ 2/11, củ cải trắng 3/11, khoai tây 5/11, tỏi 5/11, ớt 6/13, sầu riêng 8/18 | docs/test_result.md §2a |
| Lớp yếu v3, test_v2 (đúng/n) | bầu 1/9, rau muống 4/6, ổi 6/10, khổ qua 11/15 | docs/test_v2_result_v3.md §2a |
| Phân tích lỗi v1 test_ext: 58/101 ảnh sai top-1 (7 lớp yếu nhất) + 4 ảnh ngoài phạm vi bị nhận thẳng | 58 ảnh: A giống/kiểu khác train 22; B bối cảnh/vật che 22; C đã cắt/bóc/chế biến 6; D màu/hình trùng lớp khác 3; E ảnh bất thường 3; F nhãn đáng ngờ 2. 4 ảnh ngoài phạm vi: D | docs/phan_tich_loi_test_ext.csv |

## 8. Chọn model

| Số liệu | Giá trị | Nguồn |
|---|---|---|
| Quy tắc v1 → v2 (chốt trước, trên dev_ext) | giữ v1 | docs/v2_log.md §5 |
| Quyết định sau kiểm thử | dùng v2 (lý do nguyên văn) | docs/v2_log.md §9, docs/freeze_v2.md §8 |
| Quy tắc v2 → v3 (chốt trước, trên dev_ext) | v3 đạt cả 3 điều kiện → chọn v3, trước khi chạy test_v2 | docs/v3_log.md §4 |

## 9. Dinh dưỡng

| Số liệu | Giá trị | Nguồn |
|---|---|---|
| Kích thước CSDL | 551 giá trị; 30 loại × 21 chất (630 ô) → 79 ô trống (suy ra) | data_meta/nutrition.csv, docs/PROGRESS.md (2026-12-07) |
| Kiểm tra chất lượng | 30 tệp; mã số trùng 0; năng lượng tính lại lệch > 20%: 0; 12 giá trị > 10 × trung vị (đã soát, 2 ô thay ở dòng dưới) | docs/nutrition_check.md, docs/PROGRESS.md (2026-12-08) |
| Thay 2 ô bằng USDA | bí đỏ mangan 16 → 0,125 mg (FDC 168448); khoai lang magie 201 → 25 mg (SR Legacy) | data_meta/nutrition_thay_the.csv |
| Thông tin 21 chất | theo MSD Manual | data_meta/nutrient_info.csv, docs/nutrient_info_review.md |
| Mức tham chiếu | WHO ≥ 400 g rau và trái cây/ngày; khoai tây, khoai lang không cộng | docs/PROGRESS.md (D.14, 2026-12-06) |

## 10. Ứng dụng

| Số liệu | Giá trị | Nguồn |
|---|---|---|
| Model trong app | v3, LiteRT FP32, 17 052 028 byte | docs/v3_log.md §5, docs/freeze_v3.md |
| LiteRT so với PyTorch | trùng top-1/top-3/quyết định 100% trên val_sạch 5 007 và dev_ext 233 | docs/export_report_v3.md, docs/export_report_v3_dev_ext.md |
| APK 1.2.0 / 1.2.1 | 55 243 614 / 55 243 778 byte, chỉ arm64, không quyền INTERNET | docs/v3_log.md §8 |
| Tốc độ trên điện thoại (model tạm, release, 4 luồng) | suy luận trung bình 20–32 ms/lần (3 đợt, mỗi đợt 50 lần); nạp model 202 ms; cả quy trình ảnh 4000×3000 ≈ 1,1 s | docs/app_report.md |
| Đối chiếu trên điện thoại (model tạm) | 12/12 ảnh trùng quyết định với Python | docs/device_check_report.md |
| Kiểm thử tự động | flutter test 141 passed (1.2.1) | docs/v3_log.md (App 1.2.1) |
