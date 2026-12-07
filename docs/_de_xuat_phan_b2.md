**Đề xuất phương án chốt: B1 `b1-aug-manh`** (mobilenetv3_large_100.ra_in1k + aug mạnh, LS 0.1). Chờ người dùng duyệt; chưa export, chưa viết freeze.md, chưa ghi thresholds.json, chưa đọc test_ext.

**dev_ext đã được dùng để chọn giữa baseline / B1 / B2 và để chọn ngưỡng (kể cả t_cao, t_thap).** Vì vậy số dev_ext của phương án được chọn là lạc quan. dev_ext chỉ có 182 ảnh trong phạm vi và 51 ảnh ngoài phạm vi (19 nhóm), nên phần lớn chênh lệch dưới đây nằm trong sai số.

Số đo (dev_ext, trừ khi ghi khác):

1. **Phân loại: B1 và B2 ngang nhau, cả hai nhỉnh hơn baseline nhưng chưa có ý nghĩa thống kê.**
   - top-1: baseline 0,769, B1 0,797, B2 0,791 (B2 tính argmax trên 31 lớp; đoán "khac" cho ảnh trong phạm vi là sai).
   - So theo cặp (mục 9d):
     - B1 − baseline = +2,7 điểm %, CI [−2,2; +7,7];
     - B2 − baseline = +2,2 [−2,7; +7,1];
     - B2 − B1 = −0,5 [−4,9; +3,8], với 8 ảnh chỉ B2 đúng và 9 ảnh chỉ B1 đúng.
   - macro-F1 của B2 cao nhất (0,809, so với 0,776 của B1). top-3 của B2 trên 31 lớp là 0,879; tính trên 30 lớp là 0,912, bằng B1.
2. **Từ chối: lớp "khac" không cải thiện AUROC trên dev_ext so với B1.**
   - AUROC msp của B2 có quy tắc khac là 0,728, B1 là 0,731. Bỏ quy tắc khac thì B2 chỉ còn 0,656.
   - Trên oos_val (cùng nguồn với de_danh), AUROC của B2 có quy tắc khac là 0,975 so với 0,727 khi không có quy tắc. Mức tăng này không lặp lại trên ảnh khác nguồn, nên con số trên oos_val là lạc quan, đúng như đã lường trước.
   - B2 đoán top-1 = khac cho 35,1% ảnh ngoài phạm vi của dev_ext (trọng số theo nhóm) và 77,6% ảnh của OOS_B.
3. **Chế độ 3 mức (mục 9c): B2 tốt hơn B1 một chút, nhưng chênh lệch nhỏ so với kích thước dev_ext.**
   - Trong phạm vi, (a)+(b): B2 79,1%, B1 78,6%, baseline 71,4%.
   - Chấp nhận đúng thẳng (a): B2 45,6%, B1 36,8%.
   - Ngoài phạm vi lọt qua (chấp nhận + có thể là): B2 44,7%, B1 50,0% (đúng bằng trần). Chấp nhận thẳng: 14,5% so với 13,6%.
   - Theo số ảnh ngoài phạm vi, B2 và B1 lần lượt chấp nhận thẳng 5 và 6 ảnh, xếp vào "có thể là" 17 và 22 ảnh, từ chối 29 và 23 ảnh.
   - Ngưỡng được chọn và đo trên cùng dev_ext cho cả hai mô hình. Mình chưa làm bootstrap cho chênh lệch 3 mức.
4. **Cái giá của lớp "khac" với ảnh trong phạm vi.**
   - 14/182 ảnh trong phạm vi (7,7%) có top-1 = khac nên luôn bị từ chối, gồm:
     - mít: 3/8 ảnh;
     - bầu, xoài: mỗi lớp 2/8;
     - nhãn: 2/6.
   - Trong 14 ảnh đó, nếu bỏ lớp khac thì chỉ 2 ảnh được đoán đúng. Nghĩa là "khac" chủ yếu thay một dự đoán sai bằng một lần từ chối, đây là hướng có lợi.
   - Tuy vậy, với B2 thì TPR không thể vượt 92,3%: quy tắc "uu_tien_khong_bo_sot" (TPR 95%) và FPR@TPR95 không đạt được.
   - Mít theo dạng ảnh:

     | | Mít nguyên quả | Mít múi |
     |---|---|---|
     | B2 | 1/3 | 4/5 |
     | B1 | 2/3 | 5/5 |

     Sầu riêng như nhau ở hai mô hình: nguyên quả 5/6, múi 1/3.
5. **Hiệu chỉnh: B2 kém nhất.**
   - ECE sau temperature scaling: B2 0,106, B1 0,092, baseline 0,090.
   - NLL của B2 tăng sau scaling (0,966 → 0,987), trong khi B1 giảm (0,855 → 0,835). Như vậy T khớp trên val_sạch (0,631) không chuyển tốt sang dev_ext với B2.
   - val_sạch top-1: B2 0,971, B1 0,978.
6. **Chi phí:**
   - Cùng kiến trúc; B2 thêm 1 đầu ra (+1.281 tham số).
   - Trung vị CPU 38,0 / 39,3 / 41,3 ms (baseline / B1 / B2), chênh lệch nằm trong nhiễu của lần đo.
   - B2 cần thêm tập khac_train (4.159 ảnh de_danh) và phụ thuộc vào việc tập này đại diện cho ảnh ngoài phạm vi thực tế. Trên dev_ext, điều này chưa được chứng minh (xem điểm 2).

Lý do chọn B1:
- B1 có top-1 cao nhất và hiệu chỉnh tốt nhất trong hai phương án aug mạnh.
- Từ chối theo AUROC của B1 bằng B2 nhưng không cần lớp phụ.
- Ưu điểm của B2 chỉ thấy ở chế độ 3 mức, với ngưỡng chọn trên chính dev_ext và chênh lệch cỡ vài ảnh / một nhóm ngoài phạm vi. Ưu điểm đó phải đổi lấy hiệu chỉnh kém hơn và 7,7% ảnh trong phạm vi bị từ chối cứng.

**Phương án thay thế hợp lý:** B2, nếu bạn ưu tiên giảm ảnh ngoài phạm vi lọt qua ở chế độ 3 mức hơn là hiệu chỉnh và đơn giản. Khi đó cần ghi rõ trong báo cáo rằng lợi ích của B2 chưa có ý nghĩa thống kê trên dev_ext.

Lưu ý chung:
- Từ chối ảnh ngoài phạm vi khác nguồn vẫn yếu ở cả ba mô hình (AUROC dev_ext ≤ 0,73). Dù chọn mô hình nào, chế độ 3 mức vẫn để khoảng 45–50% ảnh ngoài phạm vi lọt vào "chấp nhận" hoặc "có thể là".
- Huấn luyện:
  - B1: epoch tốt nhất là epoch cuối 15/15, có thể chưa hội tụ hẳn.
  - B2: epoch tốt nhất 13/15. Kernel chạy 62 phút (phiên bản 3, bấm chạy trên web, được cấp T4 ×2, train.py dùng 1).
- Cặp nhầm nhiều nhất của B1: bầu → ổi 3/8, bí đỏ → đu đủ 2/5, bầu → đu đủ 2/8. Bầu vẫn là lớp yếu nhất.
