# Chạy kiểm tra rò rỉ val + hiệu chỉnh/từ chối trên Kaggle

Notebook:
- `kaggle/val_audit.ipynb` — chỉ kiểm tra rò rỉ val (Phần B).
- `kaggle/calibrate.ipynb` — chạy cả kiểm tra rò rỉ (để có val_kho/val_de) **và** hiệu chỉnh + từ chối (Phần C).
  **Chỉ cần chạy notebook này** nếu muốn cả hai.

Cả hai không huấn luyện lại; chỉ dùng `best.pt` của run `baseline-mnv3`. Không dùng test, không dùng de_danh OOS.

## 1. Cập nhật gói mã
Có file mã mới (src/infer_common.py, val_leak_audit.py, calibrate.py). Mở dataset `datn-code` → **New Version** →
tải `kaggle_upload.zip` mới (23 file).

## 2. Đưa checkpoint baseline vào notebook (chọn 1 cách)
- **Cách A (khuyên dùng)**: trong notebook mới → **Add Input** → **Your Work / Notebooks** → chọn notebook baseline
  đã chạy (bản có output `runs/baseline-mnv3/best.pt` hoặc `runs_baseline-mnv3.zip`).
- **Cách B (chắc chắn nhất)**: Datasets → New Dataset → kéo thả `kaggle_ckpt_baseline-mnv3.zip` (ở thư mục gốc dự
  án, 15.9 MB: `baseline-mnv3/best.pt`, `config.json`, `env.json`, `metrics.csv`; tạo lại bằng cách nén các file đó
  từ `runs/baseline-mnv3/`). Đặt tên vd. `datn-baseline-ckpt`, Private → Create → Add Input dataset đó.

Ô 1 tự tìm `best.pt` trong thư mục tên `baseline-mnv3`, hoặc giải nén từ `runs_baseline-mnv3.zip`.

## 3. Thêm dữ liệu và chạy
1. **Add Input** đủ: `datn-code` + 5 bộ ảnh (link trong kaggle/HUONG_DAN.md) + checkpoint (bước 2).
2. Settings: **GPU** bật; Internet không bắt buộc (không tải trọng số, chỉ cần nếu image chưa có timm).
3. Chạy **Ô 1**: phải thấy `checkpoint: ...`, bảng check_paths với TỔNG thiếu = 0 (hoặc "dùng ROOTS = ...auto").
4. **Save & Run All**. Thời gian chưa đo; ước tính chủ yếu là đọc ~43 000 ảnh một lần (train + val + oos_val),
   đặc trưng được lưu đệm trong `runs/baseline-mnv3/cache/` nên Ô 3 dùng lại phần val.

## 4. Tải kết quả về máy
Tab **Output** → tải `ket_qua_baseline-mnv3.zip`, giải nén **vào thư mục gốc dự án** `c:\DATN\code\`
(zip đã có sẵn đường dẫn tương đối):
- `runs/baseline-mnv3/audit/`, `runs/baseline-mnv3/calib/`, `runs/baseline-mnv3/cache/` (đệm đặc trưng, ~80 MB)
- `data_meta/val_audit.csv`, `data_meta/calib_split.csv`, `data_meta/thresholds.json`
- `docs/val_leak_audit.md`, `docs/calibration_report.md`

Có đệm đặc trưng thì có thể chạy lại báo cáo trên máy (không cần GPU), ví dụ:
`python -I src/calibrate.py --run_dir runs/baseline-mnv3 --data_roots data_meta/data_roots.json`.

## Giả định chưa kiểm chứng
- Output notebook baseline gắn vào được và nằm dưới `/kaggle/input/...` (Ô 1 tìm theo tên file, không giả định đường dẫn).
- Đã thử trên máy bằng thư mục giả lập: tìm gói mã, tìm `best.pt` (cả dạng thư mục lẫn dạng zip), ô nén kết quả.
