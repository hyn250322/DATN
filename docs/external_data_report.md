# Tập ảnh kiểm thử ngoài (Phần A)

Ngày chốt: 2026-12-07. Ảnh công khai từ Wikimedia Commons (theo danh mục) và iNaturalist (research-grade), dùng để
đánh giá ngoài phân phối huấn luyện. Không phải ảnh tự chụp: tập test chính theo CLAUDE.md vẫn là ảnh tự chụp.

## Quy trình

1. Tải ứng viên: src/external_fetch.py. Wikimedia theo danh mục kiểm bằng API (CC0, CC BY, CC BY-SA), 30 ảnh/lớp, 10 ảnh/nhóm ngoài phạm vi; lọc theo tên danh mục/tệp, cạnh ngắn >= 224. Không dùng mô hình để lọc hay xếp hạng.
2. Lọc trùng (src/external_dedupe.py) với 51 926 ảnh lớp + 74 635 ảnh OOS: sha256, pHash Hamming <= 6, cosine đặc trưng >= 0.95 (model baseline-mnv3) với train/val/oos_val, và trùng giữa các ảnh ngoài (giữ image_id nhỏ nhất).
3. Người dùng duyệt bảng ảnh, ghi ảnh loại vào data_meta/external_review.txt (bản cuối 450 dòng).
4. Bổ sung cho lớp còn dưới 15 ảnh sau duyệt: iNaturalist 15 ảnh/lớp cho 7, 14, 15, 17, 18, 19 (CC0/CC BY/CC BY-NC; lớp quả ưu tiên quan sát có chú thích Fruits or Seeds); Wikimedia thêm 15 ảnh cho lớp 15 (Daikon và danh mục giống củ). Taxon iNat: 15 dùng Raphanus raphanistrum sativus (không có var. longipinnatus), 19 dùng Citrus × aurantium (iNat gộp Citrus sinensis).
5. Chia dev_ext/test_ext 30/70 theo tác giả (cột nhom; cùng tác giả chỉ một phía), phân tầng theo tu_khoa, seed 42, tham lam tất định: src/external_split.py -> data_meta/external_split.csv.

## Số lượng

- Ứng viên 1195, giữ 721, loại 474 (lọc trùng + duyệt tay).
- Giấy phép ảnh giữ: CC BY-SA 4.0 273, CC BY-SA 3.0 135, CC0 113, CC BY 2.0 53, CC BY-SA 2.0 48, CC BY 3.0 34, CC BY 4.0 26, CC BY-NC 24, CC BY 3.0 us 7, CC BY 2.5 2, CC BY 2, CC BY-SA 2.5 1, CC BY-SA 1.0 1, CC BY-SA 3.0 de 1, CC BY 3.0 de 1.
- 541 nhóm tác giả: dev 83, test 458; không nhóm nào nằm hai phía.
- 30 lớp: dev 182, test 397 (dev 31,4%). Ngoài phạm vi: dev 51, test 91 (dev 35,9%).

| tu_khoa | tên | ứng viên | giữ | dev_ext | test_ext |
|---|---|---|---|---|---|
| 1 | cà chua | 30 | 27 | 9 | 18 |
| 2 | cà rốt | 30 | 18 | 5 | 13 |
| 3 | khoai tây | 30 | 16 | 5 | 11 |
| 4 | hành tây | 30 | 17 | 5 | 12 |
| 5 | tỏi | 30 | 17 | 6 | 11 |
| 6 | dưa leo | 30 | 17 | 5 | 12 |
| 7 | bí đỏ | 45 | 16 | 5 | 11 |
| 8 | bắp cải | 30 | 17 | 6 | 11 |
| 9 | súp lơ xanh | 30 | 18 | 5 | 13 |
| 10 | súp lơ trắng | 30 | 16 | 5 | 11 |
| 11 | cà tím | 30 | 16 | 5 | 11 |
| 12 | ớt | 30 | 18 | 5 | 13 |
| 13 | khổ qua | 30 | 20 | 6 | 14 |
| 14 | bầu | 45 | 22 | 8 | 14 |
| 15 | củ cải trắng | 60 | 15 | 4 | 11 |
| 16 | khoai lang | 30 | 17 | 6 | 11 |
| 17 | rau muống | 45 | 14 | 4 | 10 |
| 18 | chuối | 45 | 18 | 5 | 13 |
| 19 | cam | 45 | 18 | 5 | 13 |
| 20 | xoài | 30 | 27 | 8 | 19 |
| 21 | dưa hấu | 30 | 26 | 8 | 18 |
| 22 | thanh long | 30 | 24 | 7 | 17 |
| 23 | dứa | 30 | 16 | 5 | 11 |
| 24 | đu đủ | 30 | 18 | 6 | 12 |
| 25 | ổi | 30 | 19 | 6 | 13 |
| 26 | chôm chôm | 30 | 23 | 7 | 16 |
| 27 | mít | 30 | 24 | 8 | 16 |
| 28 | sầu riêng | 30 | 27 | 9 | 18 |
| 29 | nhãn | 30 | 16 | 6 | 10 |
| 30 | vải | 30 | 22 | 8 | 14 |
| oos_ban_tay | ngoài phạm vi: ban_tay | 10 | 9 | 3 | 6 |
| oos_bi_dao | ngoài phạm vi: bi_dao | 10 | 6 | 3 | 3 |
| oos_bi_ngoi | ngoài phạm vi: bi_ngoi | 10 | 9 | 3 | 6 |
| oos_bon_bon | ngoài phạm vi: bon_bon | 10 | 8 | 4 | 4 |
| oos_buoi | ngoài phạm vi: buoi | 10 | 8 | 2 | 6 |
| oos_chanh | ngoài phạm vi: chanh | 10 | 6 | 3 | 3 |
| oos_cu_den | ngoài phạm vi: cu_den | 10 | 6 | 2 | 4 |
| oos_dia_com | ngoài phạm vi: dia_com | 10 | 8 | 2 | 6 |
| oos_gung | ngoài phạm vi: gung | 10 | 6 | 2 | 4 |
| oos_hong_xiem | ngoài phạm vi: hong_xiem | 10 | 8 | 2 | 6 |
| oos_khoai_mon | ngoài phạm vi: khoai_mon | 10 | 10 | 3 | 7 |
| oos_mang_cut | ngoài phạm vi: mang_cut | 10 | 10 | 3 | 7 |
| oos_muop | ngoài phạm vi: muop | 10 | 7 | 4 | 3 |
| oos_na | ngoài phạm vi: na | 10 | 7 | 3 | 4 |
| oos_ot_chuong | ngoài phạm vi: ot_chuong | 10 | 5 | 1 | 4 |
| oos_quay_cho | ngoài phạm vi: quay_cho | 10 | 9 | 3 | 6 |
| oos_quyt | ngoài phạm vi: quyt | 10 | 8 | 2 | 6 |
| oos_su_su | ngoài phạm vi: su_su | 10 | 6 | 4 | 2 |
| oos_tui_nilon | ngoài phạm vi: tui_nilon | 10 | 6 | 2 | 4 |

## Ghi chú

- Lớp 17 rau muống còn 14 ảnh (dưới 15); người dùng quyết định giữ nguyên, không chia lại (2026-12-07). Lớp 15 củ cải trắng (11 ảnh test_ext) và lớp 17 rau muống (10 ảnh test_ext) có ít ảnh test nên kết quả từng lớp của hai lớp này có độ tin cậy thấp hơn (một ảnh sai đổi độ chính xác 9–10 điểm phần trăm).
- dang_anh của lớp 27, 28: người dùng tự điền vào data_meta/dang_anh_27_28.csv (image_id, class_id, dang_anh; không có cột split, tạo mà không mở ảnh). Một số nhóm ngoài phạm vi lệch tỉ lệ (vd. mướp 4/3, su su 4/2) do ràng buộc tác giả: tác giả judgefloro có 34 ảnh trên nhiều lớp/nhóm, cả 34 ảnh vào dev_ext.
- Cột dang_anh (nguyen_qua / mui) cho lớp 27 mít, 28 sầu riêng CHƯA điền trong tập ngoài.
- Ảnh iNaturalist CC BY-NC chỉ dùng cho đánh giá trong đồ án (phi thương mại), không phân phối lại.

## Khóa test_ext

- test_ext không dùng để chọn mô hình, chọn ngưỡng hay sửa dữ liệu; chỉ chạy một lần cho mỗi bản mô hình chốt (Phần C). dev_ext dùng cho phân tích trong Phần B.
- Sau khi chia, không mở ảnh test_ext (kể cả để vẽ bảng ảnh).
- sha256 data_meta/external_split.csv lúc chốt: b71cb9d60204db3aa25f5a844f682527faeeffa928d248259f453de8a2c49473
- Cấu hình và tóm tắt lần chia: runs/external_split/config.json, summary.json.
