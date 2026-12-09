# Báo cáo tiến độ đồ án tốt nghiệp

## a. Thông tin

| | |
|---|---|
| Đề tài | Ứng dụng di động nhận diện rau củ quả bằng học sâu hỗ trợ tra cứu thông tin dinh dưỡng |
| Sinh viên | ………………………… MSSV: ………… |
| GVHD | ThS. Nguyễn Vũ Thái |
| Thời gian thực hiện | 12/10/2026 – 09/01/2027 (13 tuần); nộp 11–13/01/2027 |
| Ngày báo cáo | ……/12/2026 — **tuần 9/13** (07–13/12/2026) |

Mọi số trong báo cáo dẫn được về tệp trong repo; bảng tra nhanh kèm đường dẫn: `so_lieu_chinh.md`.

## Tóm tắt

- **Tiến độ:** tuần 9/13. Dữ liệu, mô hình và các chức năng chính của app đã xong; đang hoàn thiện giao diện và kiểm thử; chưa viết báo cáo.
- **Mô hình:** v3 (đang dùng trong app) đạt top-1 0,893 và (a)+(b) 79,9% trên test_v2; v1 đạt top-1 0,746 trên test_ext, là tập khác nên không so trực tiếp.
- **Ứng dụng:** NutriLens 1.2.1 chạy ngoại tuyến trên Android, nhận diện 30 loại theo 3 mức, tra cứu 21 chất dinh dưỡng.
- **Hạn chế chính:** 41,8% ảnh ngoài phạm vi chưa bị từ chối (v3, test_v2); lớp bầu chỉ đúng 1/9; chưa có tập kiểm thử tự chụp.
- **Cần thầy cho ý kiến:** dùng ảnh công khai làm tập kiểm thử, cách trình bày v1/v2/v3, khai báo công cụ AI (mục g).

## b. Tiến độ so với kế hoạch

Kế hoạch tuần lấy theo `docs/GIAOVIEC.md` (lập từ đề cương; bản đề cương không lưu trong repo). Ngày hoàn thành lấy từ `docs/PROGRESS.md`.

| Hạng mục (tuần dự kiến) | Trạng thái | Ghi chú |
|---|---|---|
| Khảo sát, tải, lọc trùng, chia dữ liệu (tuần 2–4) | Xong | 20/10, sớm hơn kế hoạch |
| CSDL dinh dưỡng (tuần 4, 7) | Xong | 21 chất × 30 loại; xong 06–08/12 (trễ) |
| Huấn luyện, so sánh 3 kiến trúc (tuần 5) | Xong | cơ sở 27/10; so sánh đủ 07/12 (trễ) |
| Hiệu chỉnh độ tin cậy, từ chối (tuần 6) | Xong | kiểm tra rò rỉ val 27/10; ngưỡng 3 mức 07/12 |
| Chuyển sang LiteRT (tuần 7) | Xong | model tạm 05/11; v1 07/12; v2, v3 09/12 |
| Khung app, tích hợp model, lịch sử, ngoại tuyến (tuần 8, 10) | Xong | 11/11, sớm hơn kế hoạch |
| Thẻ dinh dưỡng, tra cứu, so sánh, xếp hạng (tuần 9) | Xong | 12/11; mở rộng 06–09/12 |
| Hoàn thiện giao diện (tuần 11) | Đang làm | app 1.2.1 (09/12) |
| Kiểm thử cuối (tuần 12) | Đang làm | đã chạy trên ảnh công khai độc lập (mục d); chưa có ảnh tự chụp, chưa có bảng kiểm thử chức năng app, chưa đo lại tốc độ trên điện thoại với model v3 |
| Chụp ảnh kiểm thử tự chụp (tuần 3–4, việc của SV) | Chưa | quy trình nhập, chia, khóa test đã có; thư mục ảnh tự chụp đang trống |
| Khung báo cáo thực nghiệm (tuần 4) | Chưa gộp | kết quả đang nằm ở các tệp `docs/*.md` riêng |
| Viết báo cáo, slide (tuần 13) | Chưa | |

**Giai đoạn không có tiến độ:** từ 13/11 đến 04/12/2026, nhật ký `docs/PROGRESS.md` không có mục nào (mục trước ghi 12/11, mục sau ghi 05/12). Lý do: ………………………… (SV điền). Phần trễ được bù trong 05–09/12.

## c. Kết quả đã đạt

**Dữ liệu.** 30 lớp. Ngày 20/10, sau kiểm kê dữ liệu, đổi 5 lớp: bỏ cải xanh, bưởi, gừng, xà lách, bắp ngô; thêm súp lơ trắng, bầu, củ cải trắng, nhãn, vải. Nguồn: 5 bộ Kaggle có giấy phép (CC0, CC BY-SA 4.0, Apache 2.0), 51 926 ảnh. Sau khi lọc trùng (SHA-256 + pHash ≤ 6) còn 31 071 ảnh. Chia theo nhóm trùng thành train 24 856 / val 6 210, 0 rò rỉ theo nhóm, SHA và pHash. Kiểm tra bằng độ tương đồng đặc trưng thấy 1 203 ảnh val (19,4%) cùng cảnh với ảnh train. Bỏ các ảnh này còn **val_sạch 5 007 ảnh**.

**Mô hình học sâu.** So sánh 3 kiến trúc trên dev_ext. MobileNetV3-Large đạt top-1 0,769, EfficientNet-Lite0 0,758, MobileNetV3-Small 0,681; trung vị CPU lần lượt 32 / 48 / 16 ms. Chọn **MobileNetV3-Large**. B1 (tăng cường ảnh mạnh) đạt top-1 dev_ext 0,797, được chọn làm **v1**. B2 (thêm lớp "khác") chênh lệch so với B1 −0,5 điểm [−4,9; +3,8], là **kết quả âm**, không dùng. Sau đó bổ sung dữ liệu có mục tiêu: **v2** +1 216 ảnh, **v3** +350 ảnh cho 6 lớp. Kết quả trên ảnh công khai ngoài đời (chia theo tác giả, lọc trùng với mọi tập khác; mỗi model chốt chạy mỗi tập test một lần):

| Tập (n trong / ngoài phạm vi) | Model | top-1 | top-3 | (a) nhận thẳng đúng | (a)+(b) | OOS lọt | OOS nhận thẳng |
|---|---|---|---|---|---|---|---|
| test_ext (397 / 91) | v1 | 0,746 | 0,851 | 37,3% | 74,1% | 45,9% | 4,4% |
| test_v2 (402 / 69) | v1 | 0,841 | 0,893 | 50,5% | 81,6% | 57,9% | 9,4% |
| test_v2 | v2 | 0,878 | 0,960 | 45,0% | 80,6% | 31,1% | 1,3% |
| test_v2 | **v3 (app)** | **0,893** | 0,963 | 52,2% | 79,9% | 41,8% | 2,6% |

(a)+(b): ảnh trong phạm vi được nhận đúng, hoặc có lớp đúng trong danh sách "có thể là". OOS lọt: ảnh ngoài phạm vi (OOS) không bị từ chối.

So theo cặp v3 − v2 trên test_v2: top-1 +1,5 điểm [−1,2; +4,2]; OOS lọt **+10,7 điểm [+2,1; +19,7]**, tức v3 từ chối ảnh lạ kém hơn v2.

Cặp dễ nhầm (v3, test_v2, nhầm/tổng): mít–sầu riêng 1/29; bông cải xanh–súp lơ 0/26; bầu–dưa leo 0/24; chôm chôm–vải 0/20; nhãn–vải 0/14. Theo dạng múi: mít đúng 1/2, sầu riêng đúng 8/9. Số ảnh nhỏ.

**Cơ chế 3 mức, hiệu chỉnh.** Độ tin cậy được hiệu chỉnh bằng temperature scaling (v3: T = 0,59, khớp trên val_sạch). Từ 0,9907 trở lên thì **nhận**; từ 0,8733 đến dưới 0,9907 thì báo **"có thể là"** và hiện 3 lớp đứng đầu; thấp hơn thì **từ chối**. Ngưỡng chọn trên dev_ext với ràng buộc OOS nhận thẳng ≤ 15% và OOS lọt ≤ 50%.

**Dữ liệu dinh dưỡng.** 30 loại × 21 chất, mỗi 100 g ăn được, lấy từ công cụ của Viện Dinh dưỡng; mỗi giá trị ghi mã số thực phẩm, URL và ngày truy cập. Có 551/630 ô có số, ô thiếu để trống. Kiểm tra tự động: mã không trùng, năng lượng tính lại không lệch > 20%, soát 12 giá trị > 10 lần trung vị. Thay 2 giá trị nghi lỗi nguồn (mangan của bí đỏ, magie của khoai lang) bằng số USDA, có ghi nguồn và đánh dấu * trong app. Thông tin 21 chất lấy theo MSD Manual, kèm lời lưu ý tham khảo.

**App NutriLens (Flutter, Android arm64; 1.2.0 dùng model v3, 1.2.1 thiết kế lại màn Xếp hạng).** Chức năng: chụp hoặc chọn ảnh, nhận diện theo 3 mức; chi tiết 21 chất kèm nguồn; trang thông tin chất; tra cứu theo tên (không dấu, tên gọi khác); so sánh 2 loại; xếp hạng theo chất; lịch sử; "Rau quả hôm nay" so với 400 g/ngày (WHO); Giới thiệu và lời lưu ý. App chạy hoàn toàn ngoại tuyến (APK không có quyền INTERNET). Model LiteRT 17,1 MB, APK 55,2 MB. Kiểm tra trên máy tính: LiteRT trùng 100% với PyTorch trên val_sạch và dev_ext. Trên điện thoại mới đối chiếu 12 ảnh với model tạm (trùng 12/12).

## d. Thay đổi so với đề cương (xin ý kiến thầy)

1. **Tập kiểm thử là ảnh công khai độc lập, không phải ảnh tự chụp** (chưa có ảnh tự chụp). test_ext lấy từ Wikimedia/iNaturalist, chia theo tác giả. test_v2 lấy từ Open Images V7 và Flickr, tác giả không có ở tập khác, khóa bằng SHA trước khi dùng. test_ext đã bị "nhiễm" sau khi mở xem ảnh lỗi của v1 để phân tích, nên số của v2 trên test_ext chỉ để tham khảo.
2. **Số chất dinh dưỡng tăng lên 21.** Thêm chức năng so sánh, xếp hạng theo chất, trang thông tin chất.
3. **Đổi 5 lớp** sau khi kiểm kê dữ liệu (mục c).
4. **Quyết định chọn model sau kiểm thử (v2).** Quy tắc chốt trước (chỉ xét top-1 và (a)+(b) trên dev_ext) giữ v1. Sau khi xem test_v2, em chọn v2 vì quy tắc bỏ sót tiêu chí từ chối ảnh lạ (v1 có OOS lọt 57,9%, vượt trần 50%), và v2 tốt hơn có ý nghĩa thống kê về top-1 (+3,7 [+0,5; +7,2]) và OOS lọt (−26,8 [−38,4; −14,7]). Hệ quả: số test_v2 của v2 không còn hoàn toàn độc lập. v3 được chọn đúng theo quy tắc chốt trước, trước khi chạy test_v2.

## e. Hạn chế đã biết

- **Khoảng cách val ↔ ảnh ngoài đời:** v1 đạt top-1 0,978 trên val_sạch nhưng 0,746 trên test_ext. Một bộ train (S4) gần như chụp ở một chợ, một phiên.
- **Lớp yếu.** Trên test_ext (v1): bầu 2/14, bí đỏ 2/11, củ cải trắng 3/11, khoai tây 5/11, tỏi 5/11, sầu riêng 8/18, ớt 6/13. Trên test_v2 (v3): bầu 1/9, rau muống 4/6, ổi 6/10.
- **Ảnh lạ còn lọt:** 41,8% ảnh ngoài phạm vi vào mức "có thể là" hoặc được nhận (v3, test_v2), chủ yếu ở mức "có thể là".
- **test_v2 có thể dễ hơn test_ext:** test_v2 có bước duyệt tay loại ảnh quá xa hoặc có nhiều lớp. Đây là giả thuyết, chưa kiểm chứng.
- **Dữ liệu bí đỏ train ban đầu đồng nhất:** 797 ảnh từ 2 bộ, không có bí hồ lô. v3 đã bổ sung, nhưng chưa kiểm tra được trên ảnh tự chụp.
- **Nhãn test có thể nhiễu:** 2 ảnh lỗi test_ext được xếp nhóm "nhãn đáng ngờ".
- **Ước lượng chưa chắc:** số ảnh mỗi lớp trên test nhỏ (test_ext 10–19 ảnh, test_v2 6–15 ảnh), khoảng tin cậy rộng.

## f. Kế hoạch còn lại (đến 09/01/2027)

| Tuần | Việc |
|---|---|
| 9 (07–13/12) | Gặp GVHD; chốt hướng tập test; (nếu thầy yêu cầu) chụp ảnh tự chụp và chạy test một lần với v3 |
| 10 (14–20/12) | Hoàn thiện app: bảng kiểm thử chức năng, đo tốc độ và dung lượng trên máy với v3; viết chương 3 (dữ liệu, phương pháp) và chương 4 (thực nghiệm: v1/v2/v3, cặp dễ nhầm, phân tích lỗi) |
| 11 (21–27/12) | Chương 1 (tổng quan) và chương 2 (cơ sở lý thuyết học sâu, MobileNetV3, hiệu chỉnh, từ chối) |
| 12 (28/12–03/01) | Chương 5 (ứng dụng) và kết luận; sửa theo góp ý; làm slide |
| 13 (04–10/01) | Chuẩn bị và tập demo; hoàn thiện báo cáo |
| 11–13/01 | Nộp |

## g. Câu hỏi xin ý kiến thầy

1. Thầy có chấp nhận tập kiểm thử là ảnh công khai độc lập (test_ext, test_v2) thay cho ảnh tự chụp không? Nếu cần ảnh tự chụp, quy mô tối thiểu là bao nhiêu (kế hoạch ban đầu: 15–20 ảnh/loại, 100–150 ảnh ngoài phạm vi)?
2. Nên trình bày v1/v2/v3 thế nào: đủ cả quá trình (kể cả quyết định sau kiểm thử ở v2) hay chỉ model cuối kèm phụ lục?
3. Báo cáo có cần mục khai báo việc sử dụng công cụ AI hỗ trợ lập trình và viết không? Nếu có, theo mẫu nào?
4. Cấu trúc chương em dự kiến (mục f) đã phù hợp chưa?
5. Phần dinh dưỡng cần chi tiết đến đâu: chỉ mô tả nguồn và cách kiểm tra, hay cần bảng số liệu đầy đủ trong phụ lục?
6. Việc đổi 5 lớp so với đề cương và tăng số chất lên 21 có cần thủ tục gì không?
7. Kết quả âm (lớp "khác", v3 kém v2 về từ chối ảnh lạ) có nên đưa vào chương thực nghiệm không?
