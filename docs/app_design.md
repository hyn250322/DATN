# Thiết kế ứng dụng Flutter (đã chạy trên điện thoại thật; giao diện bản 2 từ 12/11/2026)

**Phạm vi: chỉ Android (arm64).** Không làm iOS, web, desktop. Bắt buộc chạy thử trên điện thoại Android thật.

Ứng dụng chạy ngoại tuyến (APK release không có quyền INTERNET), chỉ mang tính tham khảo (quy tắc 9: không tư vấn y khoa,
không cá nhân hóa, không nói "ăn được/độc").

## 1. Màn hình (giao diện bản 2, theo 7 ảnh thiết kế người dùng gửi)
Thanh dưới: Trang chủ · Tra cứu · [nút chụp] · Xếp hạng · Lịch sử. Màu #0F5132 / #C6F15C / #FFC83D / #F2F7EE, phông Be Vietnam
Pro đóng gói (`assets/fonts/`, OFL 1.1).
1. **Trang chủ:** Chụp ảnh / Thư viện; "Rau quả hôm nay" (tổng gam nhập trong ngày so với mức tham chiếu trong bảng
   `khuyen_nghi_tham_chieu`, câu trung tính "Bằng N% mức tham chiếu WHO ..."); ô So sánh, Xếp hạng; ô tra cứu.
   Bản debug có thêm lối vào chế độ thu thập.
2. **Suy luận:** isolate riêng; mọi thông số đọc từ `model_config.json`.
3. **Kết quả chấp nhận (MSP ≥ ngưỡng) = thẻ loại:** ảnh, tên, nhóm, "Tin cậy N%", "Không đúng?" (2 gợi ý còn lại), 4 ô năng
   lượng / bột đường / đạm / béo, thẻ vitamin-khoáng-xơ, dòng nguồn (Viện Dinh dưỡng, tên trên trang, mã số, ngày truy cập),
   nhập gam -> "Thêm vào hôm nay" (kèm quy đổi theo khẩu phần), nút So sánh. Ô NULL hiện "–", không hiện 0; loại chưa có số
   liệu: "chưa có dữ liệu dinh dưỡng". Sầu riêng (ghi chú "chờ PDF gốc"): không hiện tên trên trang, có dòng "Số liệu chờ đối
   chiếu nguồn".
4. **Kết quả từ chối (MSP < ngưỡng):** "Mình chưa chắc đây là gì", giải thích (số loại lấy từ config), "Có thể là" 3 gợi ý
   (chạm để xem thẻ), mẹo chụp lại, nút Chụp lại / Tìm theo tên. Không tự kết luận.
5. **Tra cứu:** có/không dấu, tên gọi khác (cột `lop.ten_goi_khac` từ `ghi_chu` của classes.csv), lọc Rau củ / Rau lá / Trái
   cây, năng lượng mỗi 100 g hoặc "Chưa có dữ liệu".
6. **Xếp hạng:** theo Vitamin C, Kali, Chất xơ, Canxi, Sắt; chỉ loại có số cho chất đó.
7. **So sánh hai loại:** 9 chất, "–" khi thiếu, "Điểm khác chính" chỉ từ số liệu (chênh > 10% giá trị lớn hơn = cao hơn;
   ≤ 10% = "chênh không quá 10%").
8. **Lịch sử:** thống kê hôm nay, nhóm theo ngày, "đã thêm X g", nhãn % hoặc "Từ chối"; vuốt để xóa (có hỏi lại), xóa tất cả.

## 2. Thư mục `app/`
```
app/
  assets/
    model/   <model>.tflite, model_config.json, labels.csv     # chép bằng src/sync_app_assets.py (kiểm sha256)
    db/      nutrition.sqlite                                  # chép từ data_meta/
    fonts/   Be Vietnam Pro (5 độ đậm) + OFL.txt
  lib/
    main.dart                 # nạp Services, in APP_READY <ms>
    core/      model_config.dart
    classify/  preprocess.dart, classifier.dart, decision.dart
    nutrition/ nutrition_repo.dart (thẻ, tra cứu, xếp hạng, so sánh), open_db.dart
    history/   history_repo.dart, history_db.dart (CSDL ghi được app.sqlite: lich_su v1, thu_thap/cai_dat v2, an_uong v3)
    intake/    intake_repo.dart (rau quả hôm nay)
    collect/   chế độ thu thập (chỉ bản debug)
    ui/        theme.dart, widgets.dart
    screens/   shell, home, detail, reject, search, ranking, history, compare, collect (debug), routes
  tool/        device_check.dart (kiểm tra trên máy thật, không có màn hình)
  test/        fakes.dart (CSDL giả trên dữ liệu thật ở test/fixtures/nutrition_db.json) + test các phần
```
Khóa nối duy nhất: chỉ số đầu ra `i` -> `thu_tu_lop[i]` = `class_id` -> `labels.csv` + SQLite.

Truy vấn SQLite (đã kiểm thử bằng Python trong `tests/test_nutrition_db.py`, hàm `the_dinh_duong`):
- `SELECT ten_viet, ma_so_vdd, co_du_lieu FROM lop WHERE class_id = ?`
- `SELECT chat, gia_tri, gia_tri_goc, don_vi, ma_so_vdd, nguon_url, ngay_truy_cap, ghi_chu FROM chat_dinh_duong WHERE class_id = ?`

Lưu ý thiết kế:
- Tiêu đề thẻ dùng `ten_viet`. `ten_tren_trang` của sầu riêng chưa phải tên thật, giữ nguyên chờ PDF gốc
  (xem `docs/nutrition_report.md`); app không hiển thị chuỗi đó.
- `.gitignore` đang chặn `*.tflite`, nên model trong `app/assets/` không vào git; chép bằng `python src/sync_app_assets.py`
  (kiểm tra sha256 theo config). Muốn đưa model vào git thì cần người dùng quyết định.

## 3. Rủi ro lớn nhất: tiền xử lý trong Dart khác Python
Ngưỡng làm việc 0,9961 nằm sát 1,0 nên lệch nhỏ ở đầu vào cũng có thể đổi quyết định từ chối. Khi huấn luyện dùng Pillow
BICUBIC có khử răng cưa; `copyResize` của gói `image` lấy mẫu không khử răng cưa (đọc mã nguồn 4.12.0), nên app tự viết resize theo
thuật toán Pillow trong `lib/classify/preprocess.dart`.

Đã đo: ảnh không nén trùng tuyệt đối với Python (lệch 0, `app/test/preprocess_golden_test.dart`). JPEG còn lệch do bộ giải mã của
gói `image` khác libjpeg; trên 300 ảnh val_sạch top-1 trùng 100%, quyết định từ chối lệch 3 ảnh (`docs/app_preprocess_report.md`).

Đã chốt giữ test so tensor Dart–Python:
1. Sinh từ Python vài ảnh val kèm tensor và logits chuẩn; `preprocess_golden_test.dart` so tensor Dart với chuẩn.
2. Đo độ chênh top-1 và tỉ lệ chấp nhận khi dùng tiền xử lý Dart, rồi báo. Nếu lệch đáng kể: tự viết resize trong Dart
   cho khớp, hoặc đo lại ngưỡng theo đúng tiền xử lý của app.

## 4. Gói Flutter (đã duyệt có điều kiện; kiểm tra pub.dev 2026-11-05)
Flutter sau khi nâng bằng `flutter upgrade`: xác nhận bằng `flutter --version` (lần này 3.47.9, Dart 3.13.7, stable). Dùng bản
mới nhất của cả 6 gói, đã thêm vào `app/pubspec.yaml`.

| Gói | Bản | Cập nhật | Nhà phát hành | Giấy phép | Android | Kết luận |
|---|---|---|---|---|---|---|
| `flutter_litert` | 3.9.4 | 2026-10-12 | hugo.ml (đã xác minh) | Apache-2.0 | minSdk 21; runtime từ Maven chính thức của Google, có `arm64-v8a` | ĐẠT |
| `image_picker` | 1.2.4 | 2026-10-06 | flutter.dev | Apache-2.0, BSD-3 | có (`image_picker_android`) | ĐẠT |
| `sqflite` | 2.4.5 | 2026-10-21 | tekartik.com | BSD-2 | có (`sqflite_android`) | ĐẠT |
| `path_provider` | 2.1.6 | 2026-06-15 | flutter.dev | BSD-3 | có | ĐẠT |
| `path` | 1.9.1 | 2024-10-17 | dart.dev | BSD-3 | Dart thuần | ĐẠT (cũ nhưng ổn định, gói lõi của Dart) |
| `image` | 4.12.0 | 2026-10-11 | taosengine.com | MIT | Dart thuần | ĐẠT |

Không cần phương án dự phòng `tflite_flutter` 0.12.1. Cả 6 gói đều đạt 160/160 điểm pub.dev.

Điểm phải kiểm chứng khi chạy thật (`flutter_litert`):
- Bản đang dùng có runtime Interpreter LiteRT 1.4.2 và CompiledModel 2.2.0, còn model do `litert-converter` 0.5 sinh ra. Chưa biết
  runtime có đọc được model không: chạy trên điện thoại thật là phép thử quyết định.
- Sửa lại ghi chú cũ: câu "hàm tạo bất đồng bộ bắt buộc trên Android" trong README chỉ nói về `FlexDelegate`; model này không dùng Flex.
- README không nhắc 16 KB page size. Kiểm tra khi build; chỉ ảnh hưởng nếu đưa lên Google Play.
- Thư viện native được tải từ `dl.google.com` ở lần build đầu: lần build đầu cần mạng; app chạy vẫn ngoại tuyến.

## 5. Việc của bạn trước khi build Android
Kết quả `flutter doctor` sau khi nâng còn 2 việc chặn build Android, và chưa có điện thoại kết nối:
1. Thiếu Android SDK Platform 36 (hiện chỉ có 31, 33, 34, 35): cài trong Android Studio, SDK Manager, hoặc chạy `sdkmanager "platforms;android-36"`.
2. Chấp nhận license: `flutter doctor --android-licenses`.
3. Bật USB debugging trên điện thoại, cắm cáp, `flutter devices` phải thấy máy.

Lỗi Visual Studio trong `flutter doctor` chỉ liên quan bản Windows desktop, ngoài phạm vi.

Nguồn: [flutter_litert](https://pub.dev/packages/flutter_litert), [image_picker](https://pub.dev/packages/image_picker), [sqflite](https://pub.dev/packages/sqflite), [path_provider](https://pub.dev/packages/path_provider), [path](https://pub.dev/packages/path), [image](https://pub.dev/packages/image).
