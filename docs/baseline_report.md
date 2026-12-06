# Báo cáo mô hình cơ sở (Việc 7) — mobilenetv3_large_100, chỉ đánh giá trên VAL

Run: `runs/baseline-mnv3/` (chạy trên Kaggle, Tesla T4, AMP). Nguồn số liệu: `metrics.csv`, `eval/eval_report.md`,
`eval/val_predictions.csv`, `eval/confusable_pairs.md`, `eval/confusion_matrix.csv|png`. **Chưa đụng tập test.**
Mọi số dưới đây là trên val công khai — cùng phân phối với train (xem mục 7, Giới hạn).

## 1. Cấu hình

| Mục | Giá trị |
|---|---|
| Mô hình | timm `mobilenetv3_large_100.ra_in1k` (pretrained ImageNet-1k), 30 lớp |
| Ảnh | 224 px; train: RandomResizedCrop(0.6–1.0), lật ngang, ColorJitter nhẹ; val: resize 256 + center crop 224 |
| Tối ưu | AdamW lr 5e-4, weight decay 0.05, cosine theo epoch, batch 64, 10 epoch, early stopping patience 3 (không kích hoạt) |
| Cân bằng lớp | cap 800 ảnh/lớp/epoch, lấy lại mỗi epoch (seed 42·1000+epoch); không class_weight |
| Dữ liệu | train 24 856 ảnh (19 524 ảnh/epoch sau cap), val 6 210 ảnh |
| Môi trường | Python 3.13.15, torch 2.11.0+cu128, torchvision 0.26.0, timm 1.0.29, Tesla T4 (env.json; git_commit = null vì gói Kaggle không có .git) |
| Thời gian | epoch 1: 798.9 s (gồm lần đầu đọc ảnh từ đĩa); epoch 2–10: 129–193 s; tổng ≈ 30 phút |

## 2. Kết quả tổng (checkpoint tốt nhất: epoch 8)

| Chỉ số | Val (n = 6 210) |
|---|---|
| top-1 | **0.9805** (6 089 / 6 210) |
| top-3 | 0.9945 |
| macro-F1 | 0.9760 |
| val loss (NLL) | 0.0861 |

Ảnh sai: 121. Trong đó mô hình rất tự tin: p(dự đoán) ≥ 0.9 ở 35 ảnh, ≥ 0.99 ở 14 ảnh (S6: 10, S9: 4) — các ảnh
này nên được soát nhãn trước khi kết luận là lỗi mô hình (xem `docs/high_loss_review.md`).

## 3. Đường cong train / val

![Đường cong](figures/baseline_curves.png)

| epoch | train loss | train top-1 | val loss | val top-1 | val top-3 | lr | thời gian (s) |
|---|---|---|---|---|---|---|---|
| 1 | 0.3769 | 0.8964 | 0.1680 | 0.9538 | 0.9882 | 5.0e-4 | 798.9 |
| 2 | 0.1272 | 0.9619 | 0.1689 | 0.9539 | 0.9902 | 4.9e-4 | 192.5 |
| 3 | 0.0764 | 0.9763 | 0.1239 | 0.9663 | 0.9921 | 4.5e-4 | 149.5 |
| 4 | 0.0603 | 0.9820 | 0.1263 | 0.9678 | 0.9911 | 4.0e-4 | 139.2 |
| 5 | 0.0424 | 0.9857 | 0.1188 | 0.9702 | 0.9928 | 3.3e-4 | 134.2 |
| 6 | 0.0256 | 0.9918 | 0.0904 | 0.9767 | 0.9937 | 2.5e-4 | 129.0 |
| 7 | 0.0147 | 0.9956 | 0.0912 | 0.9783 | 0.9945 | 1.7e-4 | 131.1 |
| **8** | 0.0099 | 0.9969 | 0.0861 | **0.9805** | 0.9945 | 1.0e-4 | 132.8 |
| 9 | 0.0061 | 0.9984 | 0.0904 | 0.9792 | 0.9940 | 4.9e-5 | 131.4 |
| 10 | 0.0056 | 0.9982 | 0.0848 | 0.9800 | 0.9945 | 1.3e-5 | 129.6 |

Nhận xét: train top-1 lên 0.998 trong khi val dừng quanh 0.978–0.981 từ epoch 7; chênh lệch epoch 8–10 nhỏ hơn
1 ảnh/1000 (0.9792–0.9805 ≈ chênh 8 ảnh), nằm trong dao động ngẫu nhiên — "epoch 8 tốt nhất" không có nghĩa
chắc chắn tốt hơn epoch 10.

## 4. Theo bộ nguồn

| Bộ | n val | đúng | độ chính xác | Ghi chú |
|---|---|---|---|---|
| S4 | 1 749 | 1 746 | 0.9983 | ≥ 99% — cảnh báo |
| S6 | 2 210 | 2 130 | 0.9638 | 80/121 lỗi nằm ở S6 |
| S7 | 652 | 648 | 0.9939 | ≥ 99% — cảnh báo |
| S9 | 873 | 840 | 0.9622 | 33 lỗi |
| S12 | 726 | 725 | 0.9986 | ≥ 99% — cảnh báo |

Cùng một lớp, độ chính xác khác hẳn theo bộ, ví dụ xoài: S7 95/95, S12 141/141 nhưng S6 32/40, S9 59/68;
cam: S12 118/118 nhưng S6 55/60. Nghĩa là con số tổng phụ thuộc mạnh vào tỉ lệ bộ nguồn trong val, không chỉ
vào loại quả. Giải thích có thể (CHƯA kiểm chứng): S4 = một chợ, ảnh chụp liên tiếp (gần trùng nhưng vượt ngưỡng
pHash 6); S12 nền trắng một quả; S7 cùng kiểu ảnh siêu thị — mô hình có thể học bối cảnh/kiểu chụp của bộ.
Phần B (`src/val_leak_audit.py`) sẽ đo việc này bằng độ tương đồng đặc trưng.

## 5. Theo lớp (khoảng tin cậy Wilson 95%)

| class_id | lớp | n | đúng | độ chính xác | KTC 95% |
|---|---|---|---|---|---|
| 1 | cà chua | 436 | 436 | 1.0000 | 0.991–1.000 |
| 2 | cà rốt | 240 | 237 | 0.9875 | 0.964–0.996 |
| 3 | khoai tây | 256 | 253 | 0.9883 | 0.966–0.996 |
| 4 | hành tây | 71 | 65 | **0.9155** | 0.828–0.961 |
| 5 | tỏi | 74 | 72 | 0.9730 | 0.907–0.993 |
| 6 | dưa leo | 334 | 329 | 0.9850 | 0.965–0.994 |
| 7 | bí đỏ | 199 | 199 | 1.0000 | 0.981–1.000 |
| 8 | bắp cải | 226 | 225 | 0.9956 | 0.975–0.999 |
| 9 | bông cải xanh | 259 | 257 | 0.9923 | 0.972–0.998 |
| 10 | súp lơ | 294 | 291 | 0.9898 | 0.970–0.997 |
| 11 | cà tím | 303 | 298 | 0.9835 | 0.962–0.993 |
| 12 | ớt | 163 | 156 | **0.9571** | 0.914–0.979 |
| 13 | khổ qua | 209 | 208 | 0.9952 | 0.973–0.999 |
| 14 | bầu | 125 | 125 | 1.0000 | 0.970–1.000 |
| 15 | củ cải trắng | 182 | 182 | 1.0000 | 0.979–1.000 |
| 16 | khoai lang | 80 | 70 | **0.8750** | 0.785–0.931 |
| 17 | rau muống | 50 | 48 | 0.9600 | 0.865–0.989 |
| 18 | chuối | 446 | 441 | 0.9888 | 0.974–0.995 |
| 19 | cam | 178 | 173 | 0.9719 | 0.936–0.988 |
| 20 | xoài | 344 | 327 | **0.9506** | 0.922–0.969 |
| 21 | dưa hấu | 76 | 75 | 0.9868 | 0.929–0.998 |
| 22 | thanh long | 120 | 117 | 0.9750 | 0.929–0.991 |
| 23 | dứa | 128 | 125 | 0.9766 | 0.933–0.992 |
| 24 | đu đủ | 280 | 264 | **0.9429** | 0.909–0.965 |
| 25 | ổi | 206 | 203 | 0.9854 | 0.958–0.995 |
| 26 | chôm chôm | 250 | 248 | 0.9920 | 0.971–0.998 |
| 27 | mít | 152 | 148 | 0.9737 | 0.934–0.990 |
| 28 | sầu riêng | 82 | 79 | 0.9634 | 0.898–0.987 |
| 29 | nhãn | 215 | 213 | 0.9907 | 0.967–0.997 |
| 30 | vải | 232 | 225 | 0.9698 | 0.939–0.985 |

## 6. Lớp yếu và cặp nhầm

**Lớp thấp nhất** (theo lớp × bộ):
- khoai lang 70/80 (0.875; chỉ có ảnh S6): 6/80 bị đoán là khoai tây.
- hành tây 65/71 (0.916; chỉ S6).
- đu đủ 264/280 (0.943): S4 115/117, S6 81/86, S9 68/77; nhầm sang xoài 5, ổi 3, dưa leo 3.
- xoài 327/344 (0.951): S6 32/40, S9 59/68, S7 95/95, S12 141/141; nhầm sang đu đủ 6.
- ớt 156/163 (0.957): S6 29/33, S9 78/81, S7 49/49.

**Các lớp ít ảnh đã đánh dấu yếu ở Việc 3**: rau muống 48/50 (0.960; KTC 0.865–0.989), sầu riêng 79/82 (0.963;
0.898–0.987), tỏi 72/74, dưa hấu 75/76, hành tây và khoai lang như trên. Với n = 50–82, một ảnh đổi đúng/sai làm
độ chính xác đổi 1.2–2 điểm %, nên **không xếp hạng được** các lớp này với nhau một cách tin cậy.

**15 cặp nhầm nhiều nhất** (thật → dự đoán, số ảnh): xoài→đu đủ 6; khoai lang→khoai tây 6; đu đủ→xoài 5;
vải→nhãn 3; vải→chôm chôm 3; đu đủ→ổi 3; đu đủ→dưa leo 3; cam→khoai lang 3; chôm chôm→vải 2; ổi→xoài 2;
đu đủ→khoai tây 2; dứa→mít 2; xoài→ổi 2; xoài→cam 2; chuối→xoài 2.

**Các cặp dễ nhầm đã định trước** (quy tắc 11; ma trận con trong `runs/baseline-mnv3/eval/confusable_pairs.md`):

| Cặp | Nhầm trong cặp | Chi tiết |
|---|---|---|
| bông cải xanh – súp lơ | 2/553 = 0.36% | bông cải→súp lơ 1/259; súp lơ→bông cải 1/294 |
| mít – sầu riêng | 1/234 = 0.43% | mít→sầu riêng 0/152; sầu riêng→mít 1/82 |
| nhãn – vải | 3/447 = 0.67% | nhãn→vải 0/215; vải→nhãn 3/232 |
| chôm chôm – vải | 5/482 = 1.04% | chôm chôm→vải 2/250; vải→chôm chôm 3/232 |
| bầu – dưa leo | 0/459 = 0.00% | dưa leo→bầu 0/334; bầu→dưa leo 0/125 |

Số nhầm trong các cặp này rất nhỏ (0–5 ảnh), nên tỉ lệ có sai số tương đối lớn; và vì val cùng phân phối với
train, các con số này **không** cho thấy mô hình phân biệt được các cặp này trên ảnh tự chụp. Cặp nhầm thực tế
nhiều nhất trên val lại là xoài–đu đủ và khoai lang–khoai tây (không nằm trong danh sách định trước).

## 7. Giới hạn (đọc trước khi dùng các số trên)

1. **Val cùng phân phối với train**: val được chia ngẫu nhiên (theo dup_group) từ cùng 5 bộ công khai. Ảnh cùng
   chợ/cùng phiên chụp/cùng kiểu nền có thể nằm ở cả train và val (dedupe chỉ bắt gần trùng pHash ≤ 6). Số trên
   val vì vậy nhiều khả năng **cao hơn** độ chính xác trên ảnh tự chụp; không dùng nó để kết luận về ứng dụng.
2. **Val nhỏ ở các lớp yếu**: n = 50–82 ảnh ở rau muống, hành tây, tỏi, dưa hấu, khoai lang, sầu riêng → KTC 95%
   rộng 6–15 điểm %. Các lớp lớn (200–446 ảnh) hẹp hơn nhưng vẫn ±1–3 điểm %.
3. **S4 (99.83%), S7 (99.39%), S12 (99.86%) ≥ 99%**: nghi ảnh quá dễ hoặc rò rỉ gần trùng giữa train–val
   (vd. S4 chụp liên tiếp). Chưa kiểm chứng — chờ `val_leak_audit.py` (Phần B).
4. **Nhãn chưa soát**: 14 ảnh sai với p ≥ 0.99 (S6, S9) có thể là nhãn gốc sai chứ không phải lỗi mô hình; đã
   thấy ở Việc 3 S9 có ~5–15% ảnh nghi sai nhãn trên mẫu 20 ảnh.
5. **Một lần chạy, một seed**: không có độ lệch giữa các lần chạy; chênh lệch < ~0.5 điểm % giữa các epoch/cấu
   hình không nên diễn giải.
6. Chưa có hiệu chỉnh độ tin cậy, chưa có từ chối ảnh ngoài phạm vi (Phần C).

## 8. Tệp liên quan
- `runs/baseline-mnv3/` (gitignore): best.pt, last.pt, metrics.csv, log.txt, config.json, env.json, eval/.
- `docs/high_loss_review.md`: 30 ảnh loss cao nhất mỗi lớp (chép từ run) — để bạn soát nhãn, đặc biệt S9
  (S9 chiếm 24/30 ở thanh long, 23/30 khổ qua, 18/30 ớt, 17/30 dứa, 15/30 mít; sầu riêng 30/30 vì lớp này chỉ có ảnh S9).
- `docs/figures/baseline_curves.png`.
