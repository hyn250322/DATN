# Xuất model sang LiteRT trên Kaggle (kaggle/export.ipynb)

**CHƯA CHẠY.** Người dùng đã đồng ý cài `litert-torch==0.10.0` trong phiên Kaggle (không cài gì trên máy). Chạy xong gửi `docs/export_report.md`.
Lý do chạy trên Kaggle: công cụ không có bản Windows, xem `docs/export_options.md`.

## Các bước
1. Dataset `datn-code`: **New Version** → tải `kaggle_upload.zip` mới (có `model/`, `src/export_model.py`, `src/verify_export.py`).
2. Notebook mới → File → Import Notebook → `kaggle/export.ipynb`.
3. **Add Input**: `datn-code`, 5 bộ ảnh (bảng trong `kaggle/HUONG_DAN.md`), dataset checkpoint `datn-baseline-ckpt` đã tạo ở bước calibrate.
4. Settings: **Internet BẬT** (để pip cài). GPU không cần.
5. **Save & Run All**. Chưa đo thời gian: gồm cài gói, chuyển đổi và so sánh 1 000 ảnh từng ảnh một.
6. Tab Output → tải `ket_qua_export.zip`, giải nén vào `c:\DATN\code\`:
   `model/baseline-mnv3_fp32.tflite`, `model/model_config.json` (thêm tên tệp + sha256), `docs/export_report.md`,
   `runs/baseline-mnv3/export_verify/`.

## Nếu lỗi
Gửi tôi đầu ra của ô bị lỗi. Ô chuyển đổi và ô kiểm tra in đủ lỗi; ô nén vẫn chạy nếu chỉ riêng bước kiểm tra không đạt.
Nếu LiteRT không xuất được, tôi báo rõ và hỏi trước khi cài bộ ONNX (phương án C).

## Giả định chưa kiểm chứng
- `pip install litert-torch==0.10.0` không xung đột với môi trường có sẵn của Kaggle.
- Tên API lấy từ tài liệu: `litert_torch.convert(...).export(...)`, `ai_edge_litert.interpreter.Interpreter(model_path=, num_threads=)`.
  Chưa chạy được vì máy này không cài được.
- Độ trễ trong báo cáo là CPU của Kaggle, không phải máy bạn hay điện thoại.
