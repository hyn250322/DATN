# Chạy huấn luyện cơ sở trên Kaggle Notebook

Gói mã: `kaggle_upload.zip` (sinh bằng `python -I src/make_kaggle_package.py`; chỉ có src/, data_meta/ cần thiết,
requirements.txt — không có ảnh, token, CLAUDE.md). Notebook: `kaggle/baseline.ipynb`.

## 1. Tạo private dataset chứa mã
1. Kaggle → **Datasets** → **New Dataset**.
2. Kéo thả `kaggle_upload.zip` (Kaggle tự giải nén). Đặt tên, ví dụ `datn-code`. Visibility: **Private**.
3. **Create**. Khi sửa mã/metadata sau này: chạy lại `make_kaggle_package.py`, vào dataset → **New Version** → tải zip mới.

## 2. Tạo notebook
1. **Code** → **New Notebook** → File → **Import Notebook** → chọn `kaggle/baseline.ipynb`.
2. Bên phải, **Add Input** (Add Data), thêm:
   - dataset `datn-code` vừa tạo (Your Datasets);
   - 5 bộ ảnh công khai:
     | Mã | Kaggle |
     |---|---|
     | S4 | misrakahmed/vegetable-image-dataset |
     | S6 | abhisheksubhashswami/fruits-and-vegetables |
     | S7 | jingyazhang97/native-southeast-asian-produce-22-classes-v2 |
     | S9 | marquis03/fruits-100 |
     | S12 | muhriddinmuxiddinov/fruits-and-vegetables-dataset |
3. **Settings**: Accelerator = **GPU** (T4 hoặc P100); **Internet = On** (để tải trọng số pretrained của timm từ
   Hugging Face, và cài timm nếu image chưa có).

## 3. Kiểm tra đường dẫn trước (khuyên làm)
Chạy riêng **Ô 1**. Nó in danh sách `/kaggle/input` và bảng "tồn tại / thiếu" theo bộ.
- Nếu thiếu ảnh nhưng mỗi bộ thiếu có đúng 1 "gợi ý root": ô tự ghi `/kaggle/working/data_roots_kaggle_auto.json`,
  kiểm tra lại, và nếu TỔNG thiếu = 0 thì Ô 2, Ô 3 dùng file đó (in "dùng ROOTS = ..."). Nên chép nội dung file này
  về `data_meta/data_roots_kaggle.json` trong repo cho lần sau.
- Nếu vẫn thiếu: ô dừng với RuntimeError; **dán toàn bộ đầu ra phía trên lỗi** (không chỉ traceback) và in
  **"gợi ý root"** cho bộ đó. Sửa `root` tương ứng trong
  `data_meta/data_roots_kaggle.json` (sửa trong bản ở repo rồi tạo version mới cho dataset `datn-code`, hoặc sửa
  nhanh file `/kaggle/working/code/data_meta/data_roots_kaggle.json` trong phiên hiện tại rồi chạy lại Ô 1).
- Chỉ chạy tiếp khi **TỔNG thiếu = 0**.

## 4. Chạy
**Save Version** → **Save & Run All (Commit)**. Ô 2 huấn luyện (10 epoch, early stopping); Ô 3 đánh giá trên val;
Ô 4 nén `/kaggle/working/runs/baseline-mnv3` thành `/kaggle/working/runs_baseline-mnv3.zip`.

Nếu phiên bị ngắt giữa chừng: tải `runs/baseline-mnv3/last.pt` (và cả thư mục) về, đưa lại vào phiên mới dưới
`/kaggle/working/runs/baseline-mnv3/` rồi chạy Ô 2 — ô tự thêm `--resume` khi thấy `last.pt`.

## 5. Tải kết quả về máy
1. Mở version đã chạy xong → tab **Output** → tải `runs_baseline-mnv3.zip`.
2. Giải nén vào `c:\DATN\code\runs\baseline-mnv3\` (thư mục runs/ đã nằm trong .gitignore).
3. Chép `runs/baseline-mnv3/high_loss_review.md` vào `docs/high_loss_review.md`.
4. Báo lại để viết docs/baseline_report.md.

## Giả định CHƯA kiểm chứng
- Kaggle gắn mỗi dataset ở `/kaggle/input/<slug>/` với nội dung giống bản giải nén trên máy
  (vd. `/kaggle/input/vegetable-image-dataset/Vegetable Images/train/...`). Một số phiên bản Kaggle có thể dùng
  đường dẫn khác (vd. thêm cấp thư mục theo chủ sở hữu) — Ô 1 sẽ phát hiện.
- Tên slug trong `data_roots_kaggle.json` lấy theo phần sau dấu "/" của tên dataset.
- Image Kaggle có sẵn torch + CUDA; timm có thể có sẵn hoặc được cài ở Ô 1 (cần Internet).
- Tốc độ GPU chưa đo; log ghi thời gian từng epoch (`metrics.csv`, `log.txt`).
