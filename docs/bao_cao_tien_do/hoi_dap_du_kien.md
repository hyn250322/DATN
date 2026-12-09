# Câu hỏi dự kiến của thầy và câu trả lời ngắn

Mỗi câu trả lời có dẫn tệp nguồn; bảng số đầy đủ ở `so_lieu_chinh.md`. Chỗ có dấu "(SV bổ sung)" là thông tin chỉ SV biết, repo không ghi.

---

**1. Vì sao top-1 trên val gần 98% mà trên test chỉ khoảng 75%?**

Val cùng phân bố với train: cùng 5 bộ Kaggle, cùng phông nền và cùng cách chụp. Riêng bộ S4 gần như chụp ở một chợ, trong một phiên. Ngay cả sau khi bỏ 1 203 ảnh val gần trùng train, val_sạch vẫn đạt 0,978. Như vậy val chủ yếu đo khả năng nhận lại cùng bối cảnh chụp (docs/gioi_han_du_lieu.md).

test_ext là ảnh Wikimedia/iNaturalist của các tác giả khác, chụp ngoài đời: v1 đạt top-1 0,746 (docs/test_result.md). v1 sai top-1 101/397 ảnh trong phạm vi.

Em đã xem và phân loại nguyên nhân cho 58/101 ảnh sai đó, là toàn bộ ảnh sai của 7 lớp yếu nhất: khoai tây, tỏi, bí đỏ, ớt, bầu, củ cải trắng, sầu riêng (docs/phan_tich_loi_test_ext.csv):

| Nhóm nguyên nhân | Số ảnh |
|---|---|
| A. Giống / kiểu khác train | 22 |
| B. Bối cảnh / vật che | 22 |
| C. Đã cắt / bóc / chế biến | 6 |
| D. Màu / hình trùng lớp khác | 3 |
| E. Ảnh bất thường | 3 |
| F. Nhãn đáng ngờ | 2 |

Ngoài ra em xem thêm 4 ảnh ngoài phạm vi bị nhận thẳng; cả 4 đều thuộc nhóm D. 43 ảnh sai của các lớp còn lại chưa phân loại, nên tỉ lệ trên không đại diện cho mọi lỗi.

Hình h3 minh họa khoảng cách này.

**2. Vì sao không dùng ảnh tự chụp làm tập test như đề cương?**

Đến nay chưa chụp được tập ảnh tự chụp. Lý do: (SV bổ sung). Quy trình đã sẵn sàng:

- script nhập và chia ảnh theo nơi chụp, khóa tập test;
- chế độ thu thập trong app bản debug (docs/huong_dan_anh_tu_chup.md).

Để vẫn có đánh giá độc lập, em dùng 2 tập ảnh công khai chia theo tác giả: test_ext 488 ảnh và test_v2 471 ảnh. Em xin ý kiến thầy về việc này (câu hỏi 1 trong báo cáo).

**3. Tập test có bị rò rỉ từ train không?**

- Train/val chia theo nhóm trùng, không chia từng ảnh. Kiểm tra theo nhóm, SHA và pHash đều 0 rò rỉ (docs/split_report.md).
- test_ext và test_v2 được lọc trùng với mọi tập khác bằng SHA, pHash ≤ 6 và cosine đặc trưng ≥ 0,95 (docs/external_data_report.md, docs/test_v2_result.md §0).
- Tác giả ở test_v2 không xuất hiện ở tập nào khác. test_v2 được khóa bằng SHA trước khi chọn ảnh train v2 (docs/test_v2_lock.md).

Có hai điểm phải nói rõ:

- test_ext đã "nhiễm" sau khi em mở xem ảnh lỗi để phân tích (docs/freeze.md §8). Vì vậy số của v2 trên test_ext chỉ để tham khảo.
- test_v2 đã góp phần vào quyết định chọn v2 (câu 4).

**4. Vì sao đổi từ v1 sang v2, rồi sang v3?**

*v1 → v2.* Quy tắc chọn chốt trước chỉ xét top-1 và (a)+(b) trên dev_ext, theo đó giữ v1. Trên test_v2, v1 để lọt 57,9% ảnh ngoài phạm vi, vượt trần 50%. v2 tốt hơn có ý nghĩa thống kê:

- top-1: +3,7 điểm [+0,5; +7,2];
- OOS lọt: −26,8 điểm [−38,4; −14,7].

Em chọn v2 **sau khi đã xem test_v2**. Đây là quyết định ngoài quy tắc và được ghi nguyên văn trong docs/v2_log.md §9.

*v2 → v3.* v3 bổ sung ảnh có mục tiêu cho 6 lớp. v3 được chọn đúng theo quy tắc chốt trước trên dev_ext, trước khi chạy test_v2 (docs/v3_log.md §4). Bằng chứng thứ tự: commit `785a1ed` ghi quyết định lúc 16:57 ngày 09/12, test_v2 chạy lúc 17:10 (data_meta/test_runs.csv).

**5. v3 có tốt hơn v2 không?**

Trên test_v2:

- top-1 tương đương: +1,5 điểm [−1,2; +4,2];
- (a)+(b) tương đương: −0,7 điểm [−4,5; +2,5];
- **v3 để lọt ảnh lạ nhiều hơn**: +10,7 điểm [+2,1; +19,7] (docs/v3_log.md §6).

Các lớp được bổ sung có cải thiện, ví dụ khoai lang 5/12 → 11/12. Nhưng bầu giảm từ 4/9 xuống 1/9. Quy tắc chọn trên dev_ext (51 ảnh ngoài phạm vi) không phát hiện được chênh lệch về OOS lọt.

**6. App xử lý ảnh không phải rau quả thế nào?**

Không có lớp "khác". Thử thêm lớp này (B2) thì không cải thiện: top-1 −0,5 [−4,9; +3,8] không có ý nghĩa thống kê, AUROC từ chối trên dev_ext ngang B1 (0,728 so với 0,731; docs/model_comparison.md §9). App dùng độ tin cậy sau hiệu chỉnh nhiệt độ để chia 3 mức:

- ≥ 0,9907: nhận;
- từ 0,8733 đến dưới 0,9907: "có thể là" (hiện 3 lớp đứng đầu để người dùng chọn);
- dưới 0,8733: từ chối và đề nghị chụp lại.

Kết quả với ảnh ngoài phạm vi trên test_v2 (v3):

- 2,6% bị nhận thẳng;
- 41,8% lọt vào "nhận" hoặc "có thể là"; phần lọt chủ yếu rơi vào "có thể là", nơi người dùng phải tự chọn.

Đây là hạn chế chính.

**7. Temperature scaling để làm gì, khớp trên tập nào?**

Để độ tin cậy gần với xác suất đúng thực tế. T khớp trên val_sạch (v3: T = 0,5921). Ngưỡng 3 mức chọn trên dev_ext với 2 ràng buộc: OOS nhận thẳng ≤ 15% và OOS lọt ≤ 50%. Không dùng tập test để khớp hay chọn ngưỡng (docs/v3_log.md §3).

Trên test_v2, ECE của v3 sau hiệu chỉnh là 0,038.

**8. Mô hình phân biệt các cặp dễ nhầm thế nào?**

Số đo của v3 trên test_v2: mít–sầu riêng nhầm 1/29; bông cải xanh–súp lơ 0/26; bầu–dưa leo 0/24; chôm chôm–vải 0/20; nhãn–vải 0/14.

Số ảnh nhỏ. Riêng mít múi chỉ có 2 ảnh, đúng 1/2 (docs/test_v2_result_v3.md §2c–2d). Vì vậy chưa đủ để kết luận mô hình phân biệt tốt các cặp này.

**9. Vì sao chọn MobileNetV3-Large?**

Trên dev_ext, MobileNetV3-Large có top-1 cao nhất trong 3 kiến trúc: 0,769, so với EfficientNet-Lite0 0,758 và MobileNetV3-Small 0,681. Tốc độ trên CPU vẫn nhanh (trung vị 32 ms, model 17,1 MB). Nguồn: docs/model_comparison.md.

Khác biệt với EfficientNet-Lite0 nhỏ và khoảng tin cậy chồng nhau, nên tiêu chí tốc độ cũng góp phần vào lựa chọn.

**10. Nguồn dinh dưỡng có tin cậy không?**

Mọi số lấy từ công cụ "Giá trị dinh dưỡng thực phẩm" của Viện Dinh dưỡng. Mỗi giá trị ghi mã số thực phẩm, URL và ngày truy cập. Ô nào nguồn không có thì để trống: 551/630 ô có số.

Em đã kiểm tra tự động (docs/nutrition_check.md):

- mã số không trùng;
- năng lượng tính lại không lệch quá 20%;
- 12 giá trị lớn hơn 10 lần trung vị được soát.

Có 2 giá trị nghi lỗi nhập liệu ở nguồn, nên thay bằng USDA và đánh dấu * trong app (data_meta/nutrition_thay_the.csv):

- bí đỏ, mangan: 16 mg, gấp khoảng 100 lần các bảng quốc tế;
- khoai lang, magie: 201 mg.

**11. App có tư vấn ăn uống không?**

Không. App chỉ hiện số liệu tham khảo mỗi 100 g ăn được và mức WHO ≥ 400 g rau và trái cây mỗi ngày làm mốc chung. App không đưa lời khuyên cá nhân hóa, không nói "ăn được/độc". Lời lưu ý hiện ở lần mở đầu và trong màn Giới thiệu. Thông tin vai trò của từng chất lấy theo MSD Manual.

**12. App chạy ngoại tuyến thật không? Nhanh không?**

APK không xin quyền INTERNET (kiểm tra bằng aapt khi build, docs/v3_log.md §8). Model và CSDL nằm trong APK.

Tốc độ mới đo với model tạm cùng kiến trúc, trên Xiaomi bản release (docs/app_report.md):

- suy luận trung bình 20–32 ms/lần;
- cả quy trình với ảnh 4000×3000 khoảng 1,1 s, phần lớn là giải mã và thu nhỏ ảnh.

Model v3 chưa đo lại trên máy (đã đưa vào kế hoạch tuần 10).

**13. Số liệu có thể tái lập không?**

- Seed cố định 42.
- Mỗi lần chạy lưu cấu hình và kết quả ở runs/<tên>/.
- Mỗi model chốt có tệp freeze (docs/freeze*.md) ghi SHA-256 checkpoint và ngưỡng.
- Lần chạy test ghi log ở data_meta/test_runs.csv.
- Logits test được lưu, nên các chỉ số tính lại được mà không cần đọc lại ảnh.

**14. Vì sao test_v2 cho số cao hơn test_ext?**

Chưa kiểm chứng. Giả thuyết: test_v2 có bước duyệt tay loại ảnh quá xa hoặc có nhiều lớp, nên có thể dễ hơn (docs/test_v2_result.md §6). Vì vậy em báo cả hai tập, không chỉ báo số cao.

**15. Đã dùng công cụ AI thế nào?**

Em dùng Claude Code (trợ lý lập trình) để viết mã, chạy thí nghiệm và soạn nháp tài liệu. Em quyết định các lựa chọn chính, kiểm tra số liệu dựa trên tệp kết quả, và tự cài thử app trên điện thoại. (SV điều chỉnh cho đúng thực tế và hỏi thầy về cách khai báo.)
