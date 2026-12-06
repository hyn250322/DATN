# So sánh mô hình trên Kaggle (kaggle/compare.ipynb)

Huấn luyện 3 mô hình mới, cùng cấu hình baseline (10 epoch, seed 42, cap 800/lớp/epoch, 224 px), rồi đánh giá trên
val_sạch / val / OOS_val (không dùng test, không dùng de_danh OOS):

| run | mô hình timm | label smoothing |
|---|---|---|
| cmp-mnv3l-ls01 | mobilenetv3_large_100.ra_in1k | 0.1 |
| cmp-effl0 | tf_efficientnet_lite0.in1k | 0 |
| cmp-mnv3s | mobilenetv3_small_100.lamb_in1k | 0 |

Baseline (mobilenetv3_large_100, LS 0) đã đánh giá trên máy từ đệm logits → không chạy lại.

## Ước tính thời gian GPU (CHƯA ĐO cho effnet-lite0 / mnv3-small)
Từ baseline trên T4: 10 epoch ≈ 30 phút; trích logits val + oos_val ≈ 10 phút. Ước tính ≈ 40 + 50 + 40 = **~2.2 giờ**
(dưới mức 3 giờ). Nếu ảnh được đọc lại từ đĩa chậm ở mỗi run như epoch 1 của baseline (~13 phút), có thể tới ~2.8 giờ.

## Các bước
1. Cập nhật dataset `datn-code`: **New Version** → tải `kaggle_upload.zip` mới (có `data_meta/val_audit.csv`, các script mới).
2. Notebook mới → **Add Input**: `datn-code` + 5 bộ ảnh (như kaggle/HUONG_DAN.md). Không cần checkpoint baseline.
3. Settings: **GPU T4**, **Internet BẬT** (tải trọng số pretrained của tf_efficientnet_lite0 và mobilenetv3_small_100).
4. **Save & Run All**. Ô 2 in danh sách run cần chạy và ước tính phút GPU.
5. Tab Output → tải `ket_qua_compare.zip`, giải nén vào `c:\DATN\code\` (có `runs/<run>/best.pt`, metrics, log, compare/).

## Bị ngắt giữa chừng (resume)
`train.py` lưu `last.pt` mỗi epoch. Ở lần chạy sau: **Add Input** → output của phiên trước (notebook này) → Ô 1 tự chép
`runs/<run>/` vào /kaggle/working; Ô 3 gọi `--resume` cho run chưa xong và bỏ qua run đã có `done.json`.
(Lưu ý: ô nén kết quả bỏ last.pt; muốn resume được thì phiên trước phải còn output `runs/<run>/last.pt` trong /kaggle/working.)

## Sau khi tải về (trên máy)
```
python -I src/bench_cpu.py --run_dir runs/baseline-mnv3 runs/cmp-mnv3l-ls01 runs/cmp-effl0 runs/cmp-mnv3s   # tùy chọn
python -I src/model_comparison.py     # -> docs/model_comparison.md
```
