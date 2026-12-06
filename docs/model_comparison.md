# So sánh mô hình (Việc 7)

Sinh bởi `src/model_comparison.py`. Không dùng test tự chụp; không dùng de_danh của OOS. Số chính: **val_sạch** (bỏ ảnh val có cos ≥ 0.95 tới train theo `data_meta/val_audit.csv`, cố định cho mọi mô hình). Mọi số từ chối đo **trên val + OOS_val công khai**, chưa phải ảnh tự chụp.

Cấu hình chung: 10 epoch (early stopping patience 3 theo top-1 val đầy đủ, như baseline), seed 42, cap 800 ảnh/lớp/epoch, 224 px, AdamW lr 5e-4 wd 0.05, cosine, không class_weight. Chọn epoch tốt nhất theo val đầy đủ (giữ giống baseline đã chạy) — val_sạch chỉ dùng để báo cáo.

## 1. Bảng chính

| Run | Mô hình | epoch tốt nhất / đã chạy | top-1 sạch | top-3 sạch | macro-F1 sạch | top-1 đầy đủ | top-1 sạch không S4/S12 | macro-F1 sạch không S4/S12 |
|---|---|---|---|---|---|---|---|---|
| baseline-mnv3 | mobilenetv3_large_100, LS 0 (baseline, đã có) | 8 / 10 | 0.9758 | 0.9934 | 0.9730 | 0.9805 | 0.9653 | 0.9414 |
| cmp-mnv3l-ls01 | mobilenetv3_large_100, LS 0.1 | chưa chạy | | | | | | |
| cmp-effl0 | tf_efficientnet_lite0, LS 0 | chưa chạy | | | | | | |
| cmp-mnv3s | mobilenetv3_small_100, LS 0 | chưa chạy | | | | | | |

n: val 6210, val_sạch 5007, val_sạch không S4/S12 3368; từ chối: val_B_sạch 2504 vs OOS_B 5890 ảnh (129 tên).

## 2. Kích thước và độ trễ CPU (máy này, 1 luồng)

`src/bench_cpu.py`, 2026-10-27 18:31:31: Intel64 Family 6 Model 61 Stepping 4, GenuineIntel, Windows-10-10.0.19045-SP0, torch 2.9.1+cpu, timm 1.0.30, 1 luồng; đầu vào 1×3×224×224, khởi động 10 lần, đo 100 lần. PyTorch eager — chưa phải LiteRT/ONNX trên điện thoại.

| Mô hình | tham số (M) | FP32 (MB) | trễ TB ± lệch chuẩn (ms) | trung vị (ms) | p90 (ms) |
|---|---|---|---|---|---|
| mobilenetv3_large_100.ra_in1k | 4.24 | 17.1 | 34.6 ± 2.6 | 33.6 | 37.4 |
| tf_efficientnet_lite0.in1k | 3.41 | 13.9 | 49.6 ± 3.7 | 48.9 | 52.7 |
| mobilenetv3_small_100.lamb_in1k | 1.55 | 6.3 | 16.3 ± 1.8 | 15.7 | 18.6 |

## 3. Hiệu chỉnh và từ chối

T khớp trên val_A_sạch; ECE 15 bin trên val_B_sạch. Từ chối: val_B_sạch vs OOS_B, OOS trọng số theo tên; msp/margin dùng softmax(logits/T), energy = logsumexp(logits).

| Run | T | ECE trước → sau | NLL trước → sau | AUROC msp | AUROC energy | AUROC margin | điểm tốt nhất | FPR@TPR95 (điểm tốt nhất): tất cả / gần / xa |
|---|---|---|---|---|---|---|---|---|
| baseline-mnv3 | 1.3447 | 0.0130 → 0.0084 | 0.1328 → 0.1149 | 0.9415 | 0.9382 | 0.9393 | msp | 0.3641 / 0.4544 / 0.3495 |
| cmp-mnv3l-ls01 | chưa chạy | | | | | | | |
| cmp-effl0 | chưa chạy | | | | | | | |
| cmp-mnv3s | chưa chạy | | | | | | | |

## 4. Cặp dễ nhầm (val_sạch; quy tắc 11)

Tỉ lệ nhầm trong nhóm = ảnh của nhóm bị đoán sang lớp khác TRONG nhóm / tổng ảnh nhóm. Chỉ số đo được.

| Run | bông cải xanh–súp lơ | bầu–dưa leo | chôm chôm–vải | mít–sầu riêng | nhãn–vải |
|---|---|---|---|---|---|
| baseline-mnv3 | 2/415 | 0/273 | 5/452 | 1/227 | 3/413 |

## 5. Theo bộ nguồn (val_sạch, top-1)

| Run | S4 | S6 | S7 | S9 | S12 |
|---|---|---|---|---|---|
| baseline-mnv3 | 0.9973 (n=1100) | 0.9587 (n=1936) | 0.9932 (n=586) | 0.9610 (n=846) | 0.9981 (n=539) |

## 6. Nhận xét và đề xuất

Chưa có đề xuất: mới có baseline (cmp-* chưa chạy trên Kaggle). Đề xuất 1 mô hình để xuất LiteRT/ONNX sẽ viết sau khi
có đủ 4 dòng, dựa trên: top-1/macro-F1 val_sạch và không S4/S12, cặp dễ nhầm, AUROC từ chối, độ trễ CPU và kích thước.
Chưa xuất mô hình (Việc 9).
