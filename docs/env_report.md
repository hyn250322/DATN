# Phần cứng, môi trường và ước tính thời gian huấn luyện (2026-10-26)

## 0. Đã cài (2026-10-26, người dùng đồng ý)
`python -m pip install timm pytest` (dry-run trước: chỉ thêm 4 gói, không đổi torch) →
**timm 1.0.30**, **pytest 9.1.1** (kèm iniconfig 2.3.1, pluggy 1.7.0). torch giữ nguyên 2.9.1+cpu, torchvision 0.24.1+cpu.
Chưa cài onnx / onnxruntime. Trọng số `mobilenetv3_large_100.ra_in1k` đã tải về cache Hugging Face khi chạy thử.

Mục 1–5 ghi lúc chưa cài gì (trước mục 0). Số liệu lấy bằng lệnh thật trên máy (PowerShell CIM, `nvidia-smi`, import thư viện,
đo tốc độ bằng script).

## 1. Phần cứng

| Mục | Giá trị |
|---|---|
| CPU | Intel Core i5-5200U @ 2.20 GHz, 2 nhân / 4 luồng (torch dùng 2 luồng) |
| RAM | 7.9 GB tổng; trống lúc đo: 1.35 GB |
| GPU | Intel HD Graphics 5500 (1024 MB, đồ họa tích hợp). **Không có GPU NVIDIA**: `nvidia-smi: command not found`; `torch.cuda.is_available() = False` |
| Ổ C trống | 43.5 GB (đã dùng 220.2 GB) |
| Python | 3.12.10, pip 25.0.1 |

## 2. Thư viện

| Thư viện | Trạng thái |
|---|---|
| torch | 2.9.1+cpu (bản CPU) |
| torchvision | 0.24.1+cpu |
| timm | **chưa có** |
| scikit-learn | 1.7.2 |
| pillow | 12.0.0 |
| onnx | **chưa có** |
| onnxruntime | **chưa có** |
| numpy / scipy / pandas | 1.26.2 / 1.16.3 / 2.2.3 |
| matplotlib | 3.10.7 |
| tqdm | 4.67.1 |
| pytest | **chưa có** |
| huggingface_hub, safetensors, pyyaml, psutil | có (timm cần 3 thư viện đầu để tải trọng số pretrained) |

Cần cài (chờ bạn đồng ý):
- **timm** — bắt buộc cho Phần C (`mobilenetv3_large_100`). Trọng số pretrained ImageNet tải từ Hugging Face Hub
  lần đầu (cần mạng).
- **pytest** — đã có trong requirements.txt nhưng chưa cài; hiện test đang chạy bằng stub.
- onnx, onnxruntime — chỉ cần ở Việc 9 (chuyển mô hình), chưa cần bây giờ.

## 3. Đo tốc độ trên CPU máy này

Script đo (scratchpad, không lưu vào repo): `torchvision.models.mobilenet_v3_large(weights=None, num_classes=30)` —
cùng kiến trúc với timm `mobilenetv3_large_100`, khởi tạo ngẫu nhiên (không cần tải trọng số), AdamW, batch 16
(batch nhỏ vì RAM trống ~1.35 GB), trung bình 4 bước sau 1 bước khởi động.

| Phép đo | ms / ảnh |
|---|---|
| Huấn luyện (forward + backward + AdamW), 224 px | 213.7 |
| Huấn luyện, 160 px | 162.0 |
| Huấn luyện, 128 px | 63.0 |
| Chỉ forward (eval), 224 px, batch 32 | 31.2 |
| Giải mã JPEG + RandomResizedCrop + lật + ColorJitter (200 ảnh train thật, 1 tiến trình) | 16.4 |

Số ảnh mỗi epoch: train với cap 800/lớp = **19 524** ảnh (24 856 nếu không cap); val = **6 210** ảnh.

## 4. Ước tính thời gian

Ước tính = số ảnh × ms đo được; cộng thêm giải mã ảnh (2 nhân phải chia cho cả nạp dữ liệu và tính toán, nên
lấy gần đúng là cộng thẳng). Chưa tính chậm thêm do thiếu RAM hoặc máy nóng.

| Phương án (trên máy này) | Mỗi epoch (train 19 524 + val 6 210) | 10 epoch |
|---|---|---|
| Fine-tune toàn mạng, 224 px | ~70 phút train + ~5 phút nạp ảnh + ~5 phút val ≈ **80 phút** | **~13–14 giờ** |
| Fine-tune, 160 px | ≈ 53 + 5 + 4 ≈ **60 phút** | ~10 giờ |
| Fine-tune, 128 px | ≈ 20 + 5 + 3 ≈ **30 phút** | ~5 giờ |
| Cache đặc trưng (đóng băng backbone, chỉ train lớp cuối) | 1 lượt forward cho 31 066 + 11 788 oos_val ảnh ≈ 42 854 × (31 + ~16) ms ≈ **35 phút, chạy một lần**; train lớp cuối: vài phút | — |

Nhận xét:
- Chạy fine-tune 224 px trên máy này khả thi nhưng rất chậm (~13–14 giờ cho 10 epoch), RAM trống thấp nên chỉ dùng
  được batch nhỏ, và máy gần như không dùng được việc khác trong lúc chạy.
- Cache đặc trưng nhanh nhất nhưng không có tăng cường dữ liệu theo epoch và thường cho kết quả thấp hơn fine-tune;
  hợp làm mốc so sánh nhanh, không thay được baseline theo yêu cầu (fine-tune + tăng cường).
- Giảm xuống 128 px nhanh gấp ~3 lần nhưng lệch với yêu cầu 224 px và với kích thước đầu vào khi triển khai.

## 5. Phương án Colab / Kaggle (GPU)

Tốc độ trên GPU **chưa đo** (không có GPU ở đây); sẽ đo ở epoch đầu tiên khi chạy.

| | Kaggle Notebook | Google Colab |
|---|---|---|
| Dữ liệu ảnh | 5 bộ đều là dataset công khai trên Kaggle → gắn trực tiếp vào notebook (Add data), **không phải tải ảnh lên** | phải tải lên Drive hoặc tải lại từ Kaggle API trong Colab |
| Cần tải lên | data_meta/*.csv + src/ (vài chục MB) | ảnh gốc train+val **2.02 GB** (S4 292 MB, S6 149 MB, S7 1 073 MB, S9 69 MB, S12 439 MB) + oos_val **0.46 GB** = **~2.5 GB**; hoặc bản thu nhỏ cạnh ngắn 256 px JPEG q90 ước tính **~0.76 GB** (17.8 KB/ảnh, đo trên 300 ảnh mẫu) — bản thu nhỏ cần tạo thêm file trong data/processed/, không xóa ảnh gốc |
| Việc cần làm trong train.py | tham số `data_root` để đổi đường dẫn `data/raw/kaggle/<owner>__<name>/...` sang `/kaggle/input/<tên bộ>/...` (cấu trúc thư mục sau giải nén cần kiểm tra lại trên Kaggle) | tương tự, trỏ tới thư mục trên Drive |

Đề xuất: **Kaggle Notebook** (không phải tải ảnh lên, GPU miễn phí có giới hạn giờ/tuần). Trên máy này chỉ chạy
thử 1 epoch với tập con nhỏ để kiểm tra mã (đúng tiêu chí Việc 7 trong TASKS.md: "Mã train/evaluate chạy 1 epoch thử").
