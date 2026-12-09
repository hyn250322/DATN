# Danh sách hình

Hình h2–h5 vẽ bằng `docs/bao_cao_tien_do/ve_hinh.py` (matplotlib), đọc số trực tiếp từ các tệp ở cột Nguồn, không nhập số tay. Chạy lại từ gốc repo: `python -I -X utf8 docs/bao_cao_tien_do/ve_hinh.py <thư mục chứa home.png, rank.png, sheet.png>`. Cần thư mục runs/ và data/ trên máy SV. Nhãn trong sơ đồ h1 chép từ các tệp ở cột Nguồn.

| Tệp | Nội dung | Nguồn số liệu / ảnh |
|---|---|---|
| h1_quy_trinh.png | Sơ đồ quy trình: dữ liệu → lọc trùng, chia nhóm → huấn luyện → hiệu chỉnh, ngưỡng → đánh giá → LiteRT → app | docs/dedupe_report.md, docs/split_report.md, docs/v3_log.md |
| h2_test_v2_v1_v2_v3.png | So sánh v1/v2/v3 trên test_v2: top-1, (a)+(b), OOS lọt, OOS nhận thẳng | runs/<run>/test_v2/metrics.json (v1, v2, v3); docs/test_v2_result.md, docs/v3_log.md §6 |
| h3_val_va_anh_ngoai.png | top-1 của v1 trên val_sạch, dev_ext, test_ext, test_v2 (khoảng cách val ↔ ảnh ngoài đời) | runs/b1-aug-manh/{dev_ext/summary.json, test_ext/metrics.json, test_v2/metrics.json}; docs/test_result.md |
| h4_ma_tran_nham_rut_gon_v3.png | Ma trận nhầm lẫn rút gọn của v3 trên test_v2 (các lớp yếu và cặp dễ nhầm, các lớp còn lại gộp thành "lớp khác") | runs/v3-aug-manh-bo-sung/test_v2/confusion_matrix.csv |
| h5_vi_du_loi_test_ext.png | 6 ảnh lỗi của v1 trên test_ext theo nhóm nguyên nhân A–F, chú thích tác giả và giấy phép từng ảnh | docs/phan_tich_loi_test_ext.csv; ảnh Wikimedia (xem bảng dưới) |
| h6_app_trang_chu.png | App 1.2.1 — Trang chủ | chụp màn hình điện thoại 09/12/2026 |
| h7_app_xep_hang.png | App 1.2.1 — Xếp hạng | như trên |
| h8_app_chon_chat.png | App 1.2.1 — danh sách chọn chất (Xếp hạng) | như trên |
| h9_app_gioi_thieu.png | App — Giới thiệu | thu nhỏ từ docs/figures/nutrilens/gioi_thieu.png |
| h10_app_logo.png | Logo / màn chờ | thu nhỏ từ docs/figures/nutrilens/splash_2_logo.png |

**h5 không đưa lên git**, chỉ giữ trên máy. Hình chứa ảnh của tập test_ext (ảnh bên thứ ba). Khi trình chiếu, giữ nguyên chú thích tác giả và giấy phép:

| Ảnh | Nhóm | Tác giả, giấy phép |
|---|---|---|
| EXT-07-0027 | A, bí ngô Halloween → cà chua | Raysonho, CC0 |
| EXT-14-0014 | A, bầu hồ lô → ổi | Bùi Thụy Đào Nguyên, CC BY-SA 3.0 |
| EXT-28-0013 | C, múi đóng gói → dưa leo | 3H622 Hoo, CC BY-SA 4.0 |
| EXT-OOS-0071 | D, bí ngòi → dưa leo, nhận thẳng | cogdogblog, CC0 |
| EXT-03-0007 | E, cắt nền → chuối | Juan Tabanera, CC0 |
| EXT-12-0003 | F, ớt chuông phía trước → cà chua | Tangx784, CC BY-SA 4.0 |

Ghi chú: h6–h8 có bong bóng chat Messenger ở mép trái. Nên chụp lại sau khi tắt bong bóng chat.

## Màn hình còn thiếu, cần chụp thêm trên điện thoại

1. Kết quả mức **nhận** (chi tiết dinh dưỡng 21 chất, có nguồn).
2. Màn **Có thể là** (3 lựa chọn).
3. Màn **từ chối** (mẹo chụp lại).
4. **So sánh** hai loại.
5. **Lịch sử**.
6. Trang **thông tin chất** (sau khi bấm ⓘ ở Xếp hạng).
7. **Tra cứu theo tên** (gõ không dấu).
8. Khối **Rau quả hôm nay** sau khi đã thêm số gam.
