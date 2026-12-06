# Nhận xét kết quả kiểm tra rò rỉ val + hiệu chỉnh/từ chối (2026-10-27)

Ghi tay (không sinh tự động). Số liệu gốc: `docs/val_leak_audit.md`, `docs/calibration_report.md` (sinh bởi
`src/val_leak_audit.py`, `src/calibrate.py`), `runs/baseline-mnv3/{audit,calib}/`. Chạy trên Kaggle (T4); chạy lại
calibrate trên máy từ đệm logits cho **đúng cùng** T = 1.3432 và 3 ngưỡng (kiểm tra tái lập). Chưa dùng test.

## 1. Rò rỉ val: có, rõ nhất ở ảnh cos ≥ 0.95

- Tau mặc định (p90 cos khác lớp = 0.6275) xếp 96.8% val vào val_de → **không phân biệt được gì nhiều**; val_kho
  (199 ảnh, top-1 0.653) chủ yếu là ảnh không điển hình (tranh vẽ, đã nấu, clipart, ảnh ghép, quả non) — xem
  `audit/pairs_kho.jpg`. Không nên đọc val_kho là "ảnh khó thật".
- Tau = 0.95: **1 203 / 6 210 ảnh val (19.4%)** có ảnh train cùng lớp với cos ≥ 0.95 (S4 649, S6 274, S12 187,
  S7 66, S9 27). Xem bằng mắt 20 cặp ngẫu nhiên (seed 42; `audit/check_cos95_1.jpg`, `_2.jpg`): **20/20 là cùng
  cảnh / cùng vật thể** (ảnh chụp liên tiếp, lệch khung nhẹ) mà pHash ≤ 6 bỏ sót. Có cặp **khác bộ**: val S12-002852
  ↔ train S4-010524 (S12 chứa lại ảnh S4). Trên 1 203 ảnh này top-1 = 1.0000.

| Bộ | val không gần trùng (cos < 0.95): n | top-1 | val gần trùng (cos ≥ 0.95): n | top-1 |
|---|---|---|---|---|
| S4 | 1 100 | 0.9973 | 649 | 1.0000 |
| S6 | 1 936 | 0.9587 | 274 | 1.0000 |
| S7 | 586 | 0.9932 | 66 | 1.0000 |
| S9 | 846 | 0.9610 | 27 | 1.0000 |
| S12 | 539 | 0.9981 | 187 | 1.0000 |
| Tất cả | 5 007 | **0.9758** (macro-F1 0.9730) | 1 203 | 1.0000 |

- Bỏ ảnh gần trùng, top-1 tổng giảm 0.9805 → 0.9758; S4 và S12 **vẫn ≥ 99.7%**. Với S4, phân bố cos cùng lớp rất
  cao ngay cả ở p10 (0.858) → gần như mọi ảnh val S4 giống một ảnh train (cùng chợ, cùng phiên). Nghĩa là "dễ"
  của S4/S12 không chỉ do gần trùng mà do cả bộ đồng nhất; val công khai **không đo được** khả năng tổng quát hóa
  sang ảnh tự chụp.
- Lớp thấp nhất khi bỏ ảnh gần trùng: khoai lang 70/80 (0.875), hành tây 62/68 (0.912), đu đủ 207/223 (0.928),
  xoài 287/304 (0.944), rau muống 40/42, ớt 147/154, sầu riêng 74/77, vải 207/214 (n nhỏ → sai số lớn).

## 2. Hiệu chỉnh

T = 1.3432 (mô hình hơi quá tự tin). Trên val_B: ECE 0.0105 → 0.0066, NLL 0.1073 → 0.0929; độ chính xác không đổi
(0.9771). ECE vốn đã thấp vì gần như mọi ảnh val có MSP ≈ 1; reliability diagram ở các bin tin cậy thấp chỉ có
vài ảnh nên dao động mạnh (`calib/calibration.png`).

## 3. Từ chối ảnh ngoài phạm vi (MSP sau hiệu chỉnh; OOS trọng số theo tên)

| So sánh | AUROC | FPR OOS @TPR 90% | FPR OOS @TPR 95% |
|---|---|---|---|
| val_B vs OOS_B (tất cả 129 tên) | 0.9516 | 11.3% | 30.4% |
| val_B vs OOS_B gần (18 tên) | 0.9397 | 16.2% | 36.9% |
| val_B vs OOS_B xa (111 tên) | 0.9536 | 10.5% | 29.4% |
| val_B **không gần trùng** (cos < 0.95, 2 504) vs OOS_B | 0.9415 | 15.5% | 36.5% |
| val_B gần trùng (cos ≥ 0.95, 597) vs OOS_B | 0.9939 | 1.3% | 2.2% |

- Ảnh gần trùng làm số từ chối trông tốt hơn: dùng phần không gần trùng thì FPR @TPR 95% là 36.5% (không phải 30.4%).
- OOS "gần" khó từ chối hơn OOS "xa" (FPR cao hơn 5–7 điểm %), đúng hướng dự kiến.

## 4. Ngưỡng đề xuất (data_meta/thresholds.json — CHƯA CHỐT)

| Tên | Ngưỡng MSP | TPR val_B | FPR OOS_B (gần / xa) | acc ảnh chấp nhận | Kiểm tra chéo val_A + OOS_A: TPR / FPR |
|---|---|---|---|---|---|
| uu_tien_khong_bo_sot | 0.8887 | 95.0% | 30.4% (36.9 / 29.4) | 0.9949 | 95.6% / 29.3% |
| can_bang (Youden J) | 0.9961 | 85.5% | 6.1% (10.0 / 5.5) | 0.9977 | 86.1% / 6.3% |
| uu_tien_khong_nhan_nham (FPR ≤ 1%) | 0.9999 | 63.3% | 1.0% (1.4 / 0.9) | 0.9985 | 62.7% / 1.2% |

Kiểm tra chéo trên val_A + OOS_A cho số gần như nhau → ngưỡng không bị khớp quá vào val_B. Nhưng:
- Ngưỡng chọn trên val_B **có** 19% ảnh gần trùng → TPR thực trên ảnh mới có thể thấp hơn.
- Hai ngưỡng cao (0.9961, 0.9999) nằm sát 1.0: rất nhạy với sai số số học, với lượng tử hóa khi chuyển sang
  LiteRT/ONNX (Việc 9) và với ảnh tự chụp. Phải đo lại sau khi chuyển mô hình và trên ảnh ngoài phạm vi tự chụp.
- OOS_A và OOS_B cùng tên (chia trong từng tên) → chưa đo được loại OOS hoàn toàn mới.

## 5. Việc cần bạn quyết (chưa làm)
1. Xử lý 1 203 ảnh val gần trùng train (cos ≥ 0.95): (a) chỉ báo cáo riêng như trên; (b) gộp vào nhóm theo đặc
   trưng (thêm dup_group theo cos) rồi chia lại train/val; (c) bỏ khỏi val khi báo cáo chính. Chia lại sẽ đổi
   train → phải huấn luyện lại.
2. S4 có nên coi là một (vài) nhóm chụp lớn khi chia (group_id theo lớp × bộ), để val không chứa ảnh cùng phiên?
3. Chọn ngưỡng làm việc (hoặc chờ đo trên ảnh tự chụp).

## 6. Quyết định của người dùng (2026-10-27)
1. Gần trùng: phương án (c). **Số val chính = val_sạch** (bỏ 1 203 ảnh val có cos_max cùng lớp tới train ≥ 0.95;
   còn 5 007 ảnh; danh sách cố định theo `data_meta/val_audit.csv`, đặc trưng baseline-mnv3, dùng chung cho mọi mô
   hình). Val đầy đủ (6 210) giữ làm tham khảo. Không chia lại, không huấn luyện lại baseline. Báo thêm số khi bỏ S4
   và S12. Giới hạn ghi ở `docs/gioi_han_du_lieu.md`.
2. Ngưỡng từ chối CHƯA chốt. Mặc định tạm thời: `can_bang` (MSP 0.9961; ghi trong `data_meta/thresholds.json` khóa
   `_mac_dinh_tam_thoi`). Chốt sau khi có ảnh dev tự chụp. Mọi số từ chối hiện tại là **trên val + OOS_val công khai**.
3. Phần D (soát nhãn): bỏ qua, chờ `data_meta/label_review.csv`.

Baseline trên các tập này (`src/compare_eval.py`, từ đệm logits Kaggle; `runs/baseline-mnv3/compare/summary.json`):

| Tập | n | top-1 | top-3 | macro-F1 |
|---|---|---|---|---|
| val_sạch (số chính) | 5 007 | 0.9758 | 0.9934 | 0.9730 |
| val đầy đủ (tham khảo) | 6 210 | 0.9805 | 0.9947 | 0.9760 |
| val_sạch không S4, S12 | 3 368 | 0.9653 | 0.9902 | 0.9414 |
| val đầy đủ không S4, S12 | 3 735 | 0.9687 | 0.9912 | 0.9428 |

Ghi chú: top-3 val đầy đủ ở đây 0.9947 so với 0.9945 trong baseline_report (eval_val.py) — chênh 1 ảnh/6 210, do hai
đường suy luận khác nhau dưới fp16 (model(x) so với forward_head + classifier trên đệm); top-1 và macro-F1 trùng khớp.
