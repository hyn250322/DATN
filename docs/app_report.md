# Báo cáo ứng dụng Flutter

Model **TẠM** `0.1.0-tam` (`baseline-mnv3_fp32.tflite`, mobilenetv3_large_100), ngưỡng từ chối tạm 0,9961. Mọi số dưới đây
đo trên **một** máy: Xiaomi 14T (2406APNFAG), Android 15 (SDK 35), MediaTek MT6897, arm64-v8a, page size 4096.
Mục ghi "CHƯA ĐO" là chưa có số, không suy ra.

## 1. Chức năng (theo đề cương) và trạng thái kiểm tra

| Chức năng | Đã chạy trên máy thật | Cách kiểm tra |
|---|---|---|
| Nạp model + config từ assets, không viết cứng thông số | có | `tool/device_check.dart`, `docs/device_check_report.md` |
| Chụp ảnh / chọn từ thư viện, nhận diện, độ tin cậy, 3 gợi ý | có (chọn từ thư viện; camera mở được, chưa chụp ảnh thật) | thao tác qua adb |
| Từ chối khi MSP < ngưỡng ("Không nhận ra rau củ quả trong N loại hỗ trợ") | có | ảnh tổng hợp, MSP 24,3% |
| Thẻ dinh dưỡng 9 chất, ô thiếu "chưa có dữ liệu", nguồn Viện Dinh dưỡng | có | thẻ súp lơ xanh (mã số 4100) |
| So với mức tham chiếu WHO ≥ 400 g/ngày (nhập số gam) | có | 150 g -> 37,5% |
| Tra cứu theo tên (có/không dấu, tên gọi khác) | có | "khom" -> dứa; "bong cai" -> lớp 9, 10 |
| Lịch sử (SQLite): lưu, mở lại, xóa từng mục / xóa hết | có | sqflite thật + giao diện |
| Ngoại tuyến | có (APK release không có quyền INTERNET) | `src/check_release_apk.py` |
| Chế độ thu thập (chỉ bản debug), xuất zip theo `ingest_own.py` | có | `src/check_app_export.py --pull` |

## 2. Khớp với Python (trên máy, `src/device_check.py`, 50 ảnh val_sạch seed 42, không dùng test)

| Chỉ số | Kết quả |
|---|---|
| App (tiền xử lý Dart + LiteRT) trùng top-1 với Python | 50/50 |
| Trùng quyết định từ chối ở ngưỡng 0,9961 | 50/50 |
| Lệch tensor Dart–Python lớn nhất: 5 ảnh đầu / 50 ảnh | 0,7146 / 1,2723 (PNG: 0; JPEG lệch do bộ giải mã) |
| Lệch MSP lớn nhất | 0,019760 |
| Cùng tensor: lệch logit LiteRT trên máy – PyTorch | ≤ 0,000032 |
| SQLite trên máy so với sqlite3 Python (6 câu SQL, 6 truy vấn tìm, 3 thẻ) | trùng hết |

## 3. Đo trên điện thoại

| Chỉ số | Kết quả | Ghi chú |
|---|---|---|
| Dung lượng APK release (`--target-platform android-arm64`) | 80 094 189 byte | gồm thư viện native x86_64 (20,5 MB) và armeabi-v7a (7,9 MB) của plugin |
| Dung lượng APK release sau khi đặt `abiFilters = arm64-v8a` (06/12/2026) | 54 116 384 byte | chỉ còn lib/arm64-v8a (34,13 MB nén); **phạm vi ứng dụng: Android arm64** (người dùng chốt; máy thử Xiaomi 14T arm64) |
| Khởi động lạnh tới khung hình đầu (`am start -W` TotalTime, release, tắt hẳn app trước mỗi lần) | 12/11: lần đầu sau cài 707 ms; 5 lần sau 454 / 477 / 442 / 396 / 380 ms (TB 430 ms) | khung hình đầu là màn chờ |
| Từ `main()` tới khi model + CSDL nạp xong (`APP_READY`, release, cùng 6 lần trên) | 221; 216 / 222 / 217 / 148 / 169 ms (5 lần sau: TB 194 ms) | không gồm thời gian khởi tạo engine trước `main()`; hai số đo song song, không cộng được |
| Thời gian suy luận, 50 lần sau 5 lần khởi động (release, `Classifier.logits`, LiteRT 4 luồng, không gồm tiền xử lý) | lần 1: TB 31,89 ± 10,60 ms (trung vị 28,78; p90 44,92; min 14,86; max 51,73); lần 2: TB 21,72 ± 6,03 (trung vị 20,22); lần 3: TB 20,29 ± 3,34 (trung vị 20,19) | dao động lớn giữa và trong các lần (có thể do điều tốc CPU; chưa xác minh). Máy cắm USB, pin 42% |
| Toàn bộ đường đi trên ảnh JPEG 4000×3000 tự sinh (giải mã + tiền xử lý Dart + suy luận + quyết định), 5 lần | TB 1106 / 1093 / 1094 ms ở 3 lần chạy | phần lớn là giải mã JPEG và resize bằng Dart; chưa đo tách từng bước trên máy |
| Nạp model (`Classifier.load`, release) | 202 ms | debug: 160–228 ms |
| Thời gian suy luận, 50 lần (APK **debug**) | 26,43 / 41,35 / 45,62 ms (TB ở 3 lần) | chỉ để tham khảo |

## 4. Kiểm tra APK release (`src/check_release_apk.py`): ĐẠT

- Quyền: chỉ `com.datn.rau_cu_qua.DYNAMIC_RECEIVER_NOT_EXPORTED_PERMISSION` (AndroidX tự thêm, nội bộ). Không có INTERNET.
- Mã chế độ thu thập không có trong bản release: 7 chuỗi chỉ có ở phần đó không còn trong `libapp.so`; chuỗi phần thường có đủ.
- Model trong APK đúng sha256 theo config; có `nutrition.sqlite`.

## 5. Test tự động

- `flutter test`: 72 passed (tiền xử lý so ảnh chuẩn Python, config, quyết định, dinh dưỡng, tìm kiếm, lịch sử, thu thập, xóa
  GPS, zip, widget các màn: trang chủ, kết quả, dinh dưỡng, tìm kiếm, lịch sử, thu thập).
- `pytest`: 80 passed.

## 6. Giới hạn và việc chưa làm

- Model và ngưỡng là TẠM; mọi số độ chính xác ở đây là trên ảnh val công khai (50 ảnh), không phải đánh giá trên ảnh tự chụp.
- Chưa chụp ảnh thật bằng camera trong app; chưa thử ảnh HEIC; chưa thử ảnh có GPS thật khi xuất zip thu thập.
- WHO ≥ 400 g: chưa có URL nguồn trong CSDL; app so cho mọi loại kể cả khoai tây, khoai lang (chờ người dùng xác nhận theo
  tài liệu gốc).
- Zip thu thập nằm trong bộ nhớ trong của app, lấy về qua `adb run-as` (`python src/check_app_export.py --pull`).

## 7. Cách đo

- Khởi động: `adb shell am force-stop` rồi `am start -W -n com.datn.rau_cu_qua/.MainActivity` (TotalTime) + dòng `APP_READY <ms>`
  app in ra logcat (lib/main.dart).
- Suy luận: `flutter build apk --release -t tool/device_check.dart`, chế độ chỉ đo trễ (không có manifest đầu vào): tensor tự
  sinh, 5 lần khởi động + 50 lần đo; ảnh 4000×3000 tự sinh mã hóa JPEG quality 90 (1 762 837 byte). Kết quả thô:
  `runs/baseline-mnv3/device_check/latency_release.json`, `latency_release_lap.json`.

## 8. Giao diện bản 2 (12/11/2026)

Theo thiết kế bản 2 người dùng gửi (7 màn): màu #0F5132 (chủ đạo), #C6F15C (nhấn), #FFC83D (vàng), #F2F7EE (nền); phông
Be Vietnam Pro đóng gói trong `app/assets/fonts/` (5 độ đậm, tải một lần từ repo google/fonts, giấy phép SIL OFL 1.1, tệp
`OFL.txt` có trong APK); app không tải gì từ mạng.

- Thanh dưới: Trang chủ, Tra cứu, nút chụp ở giữa, Xếp hạng, Lịch sử.
- Chức năng mới: **So sánh hai loại** và **Xếp hạng theo chất** (Vitamin C, Kali, Chất xơ, Canxi, Sắt), chỉ dùng
  `nutrition.sqlite`; ô thiếu hiện "–"; loại không có số cho chất đó không được xếp hạng.
- **Rau quả hôm nay**: cộng số gam người dùng nhập trong ngày (giờ máy), lưu bảng `an_uong` (CSDL app v3). Câu hiển thị trung
  tính (người dùng chọn): "Bằng N% mức tham chiếu WHO (ít nhất 400 g rau và trái cây mỗi ngày, người trưởng thành)", không nói
  "còn thiếu".
- Tự quyết (chờ duyệt): hình đại diện mỗi loại là vòng tròn màu theo nhóm + chữ cái đầu (dự án chưa có hình minh họa);
  "Điểm khác chính" khi so sánh chỉ liệt kê chất mỗi loại cao hơn (chênh > 10% giá trị lớn hơn) và chất chênh không quá 10%;
  quy đổi theo khẩu phần (vd. "150 g ≈ 36 kcal, 60 mg vitamin C") là phép nhân số liệu 100 g.

| Kiểm tra (12/11) | Kết quả |
|---|---|
| `flutter test` | 81 passed (widget test các màn mới chạy trên dữ liệu thật xuất từ nutrition.sqlite) |
| `pytest` | 80 passed |
| `device_check` trên máy (SQL thật) | 50/50 top-1, 50/50 quyết định; xếp hạng 5 chất, năng lượng 30 loại, bảng an_uong: trùng sqlite3 Python |
| CSDL app nâng cấp trên máy | v2 -> v3 (thêm an_uong, giữ dữ liệu cũ) |
| Thao tác giao diện trên máy (adb) | nhận diện ảnh bắp cải -> thẻ kết quả, thêm 150 g -> trang chủ 150 / 400 g (38%), lịch sử "đã thêm 150 g"; ảnh tổng hợp -> "Mình chưa chắc đây là gì" (cà rốt 24%); xếp hạng, tra cứu, so sánh hiển thị đúng số trong CSDL |
| APK release (`src/check_release_apk.py`) | ĐẠT: 80 564 977 byte, không INTERNET, không còn chuỗi của chế độ thu thập, có 5 tệp phông + OFL.txt, model đúng sha256 |
| Khởi động lạnh release (TotalTime / APP_READY) | lần đầu sau cài 885 / 278 ms; 5 lần sau 378–477 / 153–255 ms |
