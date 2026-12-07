**Đề xuất mô hình chốt: baseline-mnv3 (mobilenetv3_large_100.ra_in1k).** Chờ người dùng duyệt; chưa export, chưa ghi thresholds.json.

Lý do (chỉ dựa trên số đo ở trên):

1. **Độ chính xác dev_ext ngang cmp-effl0, hơn rõ cmp-mnv3s.** So sánh theo cặp trên cùng 182 ảnh (bootstrap 2000 lần, seed 42):
   - baseline − cmp-effl0 = +1,1 điểm %, CI 95% [−5,0; +6,6]. Không phân biệt được: 15 ảnh chỉ baseline đúng, 13 ảnh chỉ effl0 đúng.
   - baseline − cmp-mnv3s = +8,8 điểm %, CI 95% [+2,2; +15,4]. Có 29 ảnh chỉ baseline đúng và 13 ảnh chỉ mnv3s đúng.
   - top-3 trên dev_ext: baseline 0,901, effl0 0,868, mnv3s 0,846.
2. **Nhanh hơn cmp-effl0 trên CPU** (PyTorch, 1 luồng): trung vị 32,2 ms so với 48,2 ms. File FP32 của baseline lớn hơn (17,1 MB so với 13,9 MB), nhưng vẫn nhỏ so với dung lượng ứng dụng.
3. **Ưu thế từ chối của cmp-effl0 nhỏ và nằm trong sai số.** AUROC msp 0,689 so với 0,660, chênh khoảng 0,03. AUROC energy gần như bằng nhau: 0,679 so với 0,673. dev_ext chỉ có 51 ảnh ngoài phạm vi (19 nhóm). ECE sau hiệu chỉnh cũng gần nhau: 0,083 so với 0,090.
4. **cmp-mnv3s nhanh nhất** (15,8 ms; 6,3 MB) nhưng kém nhất ở mọi chỉ số dev_ext:
   - top-1 0,681;
   - AUROC msp 0,652;
   - ECE sau hiệu chỉnh 0,120;
   - FPR@TPR95 96%.

   Tốc độ của baseline (~32 ms trên CPU máy tính) chưa phải điểm nghẽn nên không cần đổi độ chính xác lấy tốc độ.

Nhận xét lớp tụt mạnh nhất so với val_sạch (mục 2a). Mỗi lớp chỉ 4–9 ảnh nên đây là dấu hiệu, chưa phải kết luận.

- **14 bầu** tụt nhiều nhất ở cả 3 mô hình: 0,12–0,25 trên dev_ext, so với ~1,0 trên val_sạch. Baseline nhầm sang dưa leo 2/8, mnv3s nhầm sang cà chua 2/8.
- **7 bí đỏ** tụt 60–80 điểm. Baseline nhầm sang cam 2/5.
- **15 củ cải trắng** tụt 50–75 điểm, nhưng chỉ có 4 ảnh.
- Tiếp theo là **8 bắp cải**, **28 sầu riêng**, **3 khoai tây**.
- Các lớp tụt mạnh đều ở mức ≥ 0,95 trên val_sạch. Điều này gợi ý ảnh train/val của các lớp này ít đa dạng (cùng nguồn, cùng kiểu chụp) hơn ảnh Wikimedia/iNaturalist. Chưa kiểm chứng giả thuyết này.
- Chuối, ổi, súp lơ trắng không tụt ở cả 3 mô hình.

Lưu ý:

- **Từ chối ảnh ngoài phạm vi trên ảnh khác nguồn yếu ở cả 3 mô hình.** AUROC dev_ext chỉ 0,65–0,69, so với 0,92–0,94 trên OOS_val cùng nguồn. Với baseline, ngưỡng msp can_bang vẫn chấp nhận khoảng 54% ảnh ngoài phạm vi (trọng số theo nhóm). Chọn mô hình nào cũng không giải quyết được việc này; cần xem lại cách từ chối trước khi chốt ngưỡng cho ứng dụng.
- **Ngưỡng ở mục 5 là lạc quan** vì được chọn và đo trên cùng dev_ext. Quy tắc uu_tien_khong_nhan_nham (FPR ≤ 1%) chỉ chấp nhận 0,5–15% ảnh trong phạm vi, nên không dùng được trong thực tế.
- **cmp-effl0 và cmp-mnv3s có epoch tốt nhất là epoch cuối (10/10)**, tức có thể chưa hội tụ hẳn. Baseline dừng ở epoch tốt nhất 8/10. Ba mô hình dùng cùng cấu hình, nên so sánh vẫn công bằng theo ngân sách huấn luyện.
- Ở epoch 1 của cmp-mnv3s, val_loss = nan (val_top1 vẫn 0,838). Từ epoch 2 trở đi bình thường. Nguyên nhân có thể là tràn số khi dùng AMP fp16; chưa kiểm tra thêm.
- Tốc độ đo bằng PyTorch trên CPU máy tính, chưa phải LiteRT trên điện thoại. Thứ tự tốc độ cần đo lại sau khi export.
- dev_ext có 5 ảnh iNaturalist, trong đó có ảnh CC BY-NC. Các ảnh này chỉ dùng để đánh giá trong đồ án.
- Thời gian GPU ở mục 1 là thời gian chạy cả kernel (cài đặt, tải trọng số, train, đánh giá val), đo bằng đồng hồ trong notebook. Chưa đối chiếu với số giờ quota hiển thị trên Kaggle. Mỗi kernel được cấp 2 × T4 nhưng train.py chỉ dùng 1.
