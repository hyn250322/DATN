# Hiệu chỉnh độ tin cậy và từ chối ảnh ngoài phạm vi

Run `baseline-mnv3`, checkpoint epoch 8. Seed 42. 
Không dùng test; không dùng de_danh của OOS. Ngưỡng dưới đây là ĐỀ XUẤT, chưa chốt; mặc định tạm thời = `can_bang` (chốt sau khi có ảnh dev tự chụp). **Mọi số từ chối đo trên val + OOS_val công khai.**

## 1. Chia dữ liệu

- val (6210 ảnh) → val_A 3109 (khớp T) / val_B 3101 (đánh giá + chọn ngưỡng); chia theo nhóm dup_group, stratify theo lớp.
- oos_val (11788 ảnh, 129 tên) → OOS_A 5898 / OOS_B 5890; chia đôi trong từng tên chuẩn hóa. OOS_A chỉ dùng kiểm tra chéo ngưỡng.
- Danh sách chia: `data_meta/calib_split.csv`.
- OOS có trọng số: mỗi tên chuẩn hóa đóng góp ngang nhau (trọng số ảnh = 1 / số ảnh của tên đó).

## 2. Temperature scaling

T = **1.3432** (cực tiểu NLL trên val_A; T > 1 nghĩa là mô hình quá tự tin trước hiệu chỉnh).

| Tập | | n | ECE (15 bin) | NLL | độ tin cậy TB | độ chính xác |
|---|---|---|---|---|---|---|
| val_A | trước | 3109 | 0.0055 | 0.0651 | 0.9882 | 0.9839 |
| val_A | sau | 3109 | 0.0046 | 0.0606 | 0.9820 | 0.9839 |
| val_B | trước | 3101 | 0.0105 | 0.1073 | 0.9866 | 0.9771 |
| val_B | sau | 3101 | 0.0066 | 0.0929 | 0.9802 | 0.9771 |

val_A là tập dùng để khớp T nên số 'sau' trên val_A lạc quan; xem val_B.

Hình (reliability, accuracy–coverage, ROC): `calib/calibration.png`.

## 3. Từ chối bằng MSP sau hiệu chỉnh

TPR = tỉ lệ ảnh trong phạm vi được chấp nhận; FPR = tỉ lệ OOS (trọng số theo tên) được chấp nhận; acc = độ chính xác trên ảnh trong phạm vi được chấp nhận.

| So sánh | n trong | n OOS (tên) | AUROC | @TPR 90%: ngưỡng / FPR / acc | @TPR 95%: ngưỡng / FPR / acc |
|---|---|---|---|---|---|
| val_B vs OOS_B (tất cả) | 3101 | 5890 (129) | 0.9516 | 0.9868 / 0.1129 / 0.9968 | 0.8887 / 0.3042 / 0.9949 |
| val_B vs OOS_B gần | 3101 | 900 (18) | 0.9397 | 0.9868 / 0.1622 / 0.9968 | 0.8887 / 0.3689 / 0.9949 |
| val_B vs OOS_B xa | 3101 | 4990 (111) | 0.9536 | 0.9868 / 0.1049 / 0.9968 | 0.8887 / 0.2938 / 0.9949 |
| val_B_kho vs OOS_B | 108 | 5890 (129) | 0.5636 | 0.4311 / 0.8231 / 0.6598 | 0.3368 / 0.9244 / 0.6275 |
| val_B_de vs OOS_B | 2993 | 5890 (129) | 0.9656 | 0.9934 / 0.0822 / 0.9989 | 0.9656 / 0.1701 / 0.9979 |
| val_B cos<0.95 vs OOS_B | 2504 | 5890 (129) | 0.9415 | 0.9716 / 0.1547 / 0.9951 | 0.8351 / 0.3646 / 0.9916 |
| val_B cos≥0.95 vs OOS_B | 597 | 5890 (129) | 0.9939 | 0.9999 / 0.0129 / 1.0000 | 0.9994 / 0.0222 / 1.0000 |

## 4. Accuracy–coverage (val_B)

| coverage | độ chính xác | ngưỡng MSP |
|---|---|---|
| 100% | 0.9771 | 0.2768 |
| 98% | 0.9882 | 0.6201 |
| 95% | 0.9949 | 0.8887 |
| 90% | 0.9968 | 0.9868 |
| 80% | 0.9980 | 0.9989 |
| 70% | 0.9982 | 0.9998 |

Đầy đủ: `calib/accuracy_coverage.csv`.

## 5. Ngưỡng đề xuất (data_meta/thresholds.json — CHƯA CHỐT)

| Tên | Cách chọn | Ngưỡng MSP | TPR val_B | FPR OOS_B | FPR gần | FPR xa | acc chấp nhận | Kiểm tra chéo A: TPR / FPR / acc |
|---|---|---|---|---|---|---|---|---|
| can_bang | cực đại TPR − FPR_OOS (Youden J) trên val_B + OOS_B | 0.9961 | 0.8549 | 0.0609 | 0.1000 | 0.0546 | 0.9977 | 0.8614 / 0.0625 / 0.9996 |
| uu_tien_khong_nhan_nham | ngưỡng nhỏ nhất có FPR_OOS (trọng số theo tên) ≤ 1% trên OOS_B | 0.9999 | 0.6330 | 0.0099 | 0.0144 | 0.0092 | 0.9985 | 0.6266 / 0.0118 / 0.9995 |
| uu_tien_khong_bo_sot | TPR = 95% ảnh val_B được chấp nhận | 0.8887 | 0.9500 | 0.3042 | 0.3689 | 0.2938 | 0.9949 | 0.9559 / 0.2932 / 0.9973 |

Thứ tự ngưỡng (không bỏ sót ≤ cân bằng ≤ không nhận nhầm): đúng.

## 6. Giới hạn

- val và oos_val đều từ dữ liệu công khai cùng nguồn với train → số liệu từ chối/hiệu chỉnh trên ảnh tự chụp có thể khác nhiều; ngưỡng cần xác nhận lại trên ảnh ngoài phạm vi tự chụp (tập test, chưa dùng).
- OOS_B gồm cùng các tên với OOS_A (chia trong từng tên) → chưa đo khả năng từ chối loại OOS chưa từng gặp.
- Ngưỡng chọn và đánh giá trên cùng val_B + OOS_B → số tại ngưỡng hơi lạc quan; cột kiểm tra chéo trên val_A + OOS_A cho thấy mức chênh.
