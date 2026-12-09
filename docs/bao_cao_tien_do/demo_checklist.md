# Kịch bản demo app NutriLens (5 phút)

Máy: Xiaomi đã cài **NutriLens 1.2.1** (model v3). Tên nút và màn lấy theo mã app (`app/lib/screens/`).

## Chuẩn bị (trước buổi gặp)

- [ ] Sạc pin ≥ 60%, tắt thông báo (chế độ Không làm phiền), tắt bong bóng chat Messenger.
- [ ] Bật **chế độ máy bay** để chứng minh app chạy ngoại tuyến.
- [ ] Mang theo rau quả thật thuộc các lớp đúng nhiều trên test_v2 (v3, docs/test_v2_result_v3.md §2a). Ví dụ:
  - chuối (14/15);
  - cà rốt (15/15);
  - hành tây (15/15);
  - ớt (15/15);
  - cà chua (13/15).

  Tránh bầu (1/9), ổi (6/10), rau muống (4/6).
- [ ] Mang thêm 1 đồ vật không phải rau quả (cốc, bút, chìa khóa) để demo từ chối.
- [ ] Chép 8 ảnh demo vào thư mục `Pictures/NutriLens_demo` của điện thoại. Cách chép: cắm cáp USB, chọn chế độ truyền tệp, kéo thả bằng File Explorer.

  Ảnh lấy từ **dev_ext** (tập chọn ngưỡng, không phải tập test). Mức dự kiến lấy theo kết quả v3 trong `app/test/fixtures/ba_muc_dev_ext.json`, tính bằng Python. Kết quả LiteRT trùng 100% trên dev_ext. Trên điện thoại, độ tin cậy có thể lệch nhẹ do khâu giải mã ảnh, nên chọn ảnh xa ngưỡng.

| Mục đích | Tệp (`data/raw/external/wikimedia/`) | Nội dung | Độ tin cậy v3 → mức | Tác giả, giấy phép |
|---|---|---|---|---|
| Nhận | EXT-18-0013.jpg | chuối | 0,9988 → nhận | Pdpics.com, CC0 |
| Nhận | EXT-09-0024.jpg | súp lơ xanh | 0,9981 → nhận | Alabama Extension, CC0 |
| Nhận | EXT-30-0019.jpg | vải | 0,9990 → nhận | Judgefloro, CC0 |
| Có thể là | EXT-11-0002.jpg | cà tím | 0,9824 → có thể là (top-1 đúng) | Fructibus, CC0 |
| Có thể là | EXT-16-0004.jpg | khoai lang | 0,9372 → có thể là (top-1 đúng) | Fructibus, CC0 |
| Từ chối | EXT-OOS-0160.jpg | hai bàn tay cầm đồ chơi bấm | 0,3869 → từ chối | Disabled And Here/Gritchelle Fallesgon, CC BY 4.0 |
| Từ chối | EXT-OOS-0126.jpg | củ dền | 0,3238 → từ chối | pamsai, CC BY-SA 2.0 |
| Từ chối | EXT-OOS-0062.jpg | na | 0,5325 → từ chối | Judgefloro, CC0 |

  Nguồn trang gốc: cột `url_trang` trong `data_meta/external_metadata.csv`. Ngưỡng v3: nhận ≥ 0,99069; có thể là ≥ 0,87334 (`data_meta/thresholds_v3.json`).
- [ ] Mở app thử một lượt ở nhà. Nếu lần đầu mở có hộp lời lưu ý thì đọc trước để giới thiệu.
- [ ] Xóa bớt lịch sử cũ, chỉ giữ vài mục cho màn Lịch sử gọn.
- [ ] Laptop mang theo: tệp APK 1.2.1, `docs/bao_cao_tien_do/hinh/`, bản ghi màn hình dự phòng (mục cuối).

## Kịch bản 5 phút

| Thời gian | Thao tác | Nói gì |
|---|---|---|
| 0:00–0:30 | Mở app khi đang bật chế độ máy bay → **Trang chủ** | Chạy ngoại tuyến; model 17 MB nằm trong APK; 30 loại |
| 0:30–1:30 | Bấm nút **Chụp ảnh** (giữa thanh dưới) → chụp chuối/cà rốt thật → màn kết quả | Mức "nhận": độ tin cậy ≥ 0,9907 sau hiệu chỉnh; chi tiết 21 chất mỗi 100 g, có nguồn Viện Dinh dưỡng và mã thực phẩm |
| 1:30–2:00 | Trong chi tiết: nhập số gam (ví dụ 150) → **Thêm vào hôm nay** | Tính theo tỉ lệ số liệu 100 g; cộng vào mốc 400 g/ngày của WHO (khoai tây, khoai lang không cộng) |
| 2:00–2:40 | Trang chủ → **Thư viện** → `EXT-11-0002` (cà tím) → màn **Có thể là** → chọn lớp đúng | Độ tin cậy giữa 2 ngưỡng → hiện 3 lớp đứng đầu để người dùng xác nhận, không khẳng định |
| 2:40–3:10 | **Thư viện** → `EXT-OOS-0160` (bàn tay), hoặc chụp cốc/bút thật → màn từ chối | Độ tin cậy thấp → từ chối, gợi ý **Chụp lại**; giải thích ảnh lạ vẫn có thể lọt vào "có thể là" (41,8% trên test_v2) |
| 3:10–3:40 | Tab **Tra cứu** → gõ "xoai" (không dấu) → mở xoài → **So sánh với loại khác** → chọn cam | Tìm không dấu, tên gọi khác; so sánh 21 chất cạnh nhau |
| 3:40–4:20 | Tab **Xếp hạng** → bấm ô chọn chất → chọn **Kali** → bấm nút ⓘ | Xếp 30 loại theo một chất; trang thông tin chất (theo MSD Manual), có lời lưu ý; dấu * = số thay bằng USDA |
| 4:20–4:45 | Tab **Lịch sử** | Lưu ảnh thu nhỏ, kết quả, mức; xóa được |
| 4:45–5:00 | Trang chủ → khối **Rau quả hôm nay** → nút ⓘ **Giới thiệu** (góc trên trang chủ) | Tổng gam hôm nay so với 400 g; app chỉ mang tính tham khảo, không tư vấn y khoa |

## Phương án dự phòng

| Tình huống | Xử lý |
|---|---|
| Chụp rau quả thật bị nhận sai hoặc vào "có thể là" | Nói thẳng đây là hạn chế đã đo (top-1 v3 trên test_v2 0,893). Nếu lớp đúng có trong 3 lựa chọn thì chọn, để minh họa cơ chế 3 mức. Sau đó chuyển sang ảnh **Thư viện** đã chuẩn bị. |
| Chụp bị từ chối dù là rau quả | Chụp lại gần hơn, nền trơn, đủ sáng, một vật (đúng mẹo trên màn từ chối). Vẫn không được thì dùng ảnh Thư viện. |
| Ảnh Thư viện cho mức khác dự kiến | Mức dự kiến tính trên máy tính; trên điện thoại độ tin cậy có thể lệch nhẹ. Đổi sang ảnh dự phòng khác cùng mục đích trong bảng. |
| App treo hoặc không mở | Đóng hẳn app rồi mở lại. Vẫn lỗi thì cài lại APK 1.2.1 từ laptop: `adb install -r app-release.apk`. Nếu adb báo offline thì chạy `adb reconnect offline`. |
| Điện thoại hết pin hoặc hỏng | Chiếu bản ghi màn hình dự phòng và các hình trong `hinh/` trên laptop. |

- [ ] **Bản ghi màn hình dự phòng:** quay trước toàn bộ kịch bản trên điện thoại bằng chức năng ghi màn hình của máy, rồi chép sang laptop.
