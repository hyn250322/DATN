**TẠM (2026-12-07): mới có baseline và B1; B2 chưa chạy được** (kernel kẹt ở trạng thái QUEUED hơn 7 giờ, người dùng đã hủy; sẽ đẩy lại). Đề xuất cuối giữa baseline / B1 / B2 viết sau khi có B2.

So sánh B1 với baseline trên dev_ext (dev_ext dùng để chọn phương án → số lạc quan):

- **top-1:** B1 0,797 [0,736; 0,852], baseline 0,769 [0,709; 0,830].
  - So theo cặp trên cùng 182 ảnh (bootstrap 2000 lần, seed 42): B1 − baseline = +2,7 điểm %, CI 95% [−2,2; +7,7]. Chênh lệch chưa có ý nghĩa thống kê.
  - 13 ảnh chỉ B1 đúng, 8 ảnh chỉ baseline đúng.
  - top-3: 0,912 so với 0,901. macro-F1: 0,776 so với 0,761.
- **Từ chối ảnh ngoài phạm vi:** AUROC msp 0,731 so với 0,660; margin 0,732 so với 0,657; energy 0,706 so với 0,673.
  - Đây là cải thiện lớn nhất của B1, nhưng chỉ đo trên 51 ảnh ngoài phạm vi (19 nhóm).
  - FPR@TPR95 (msp) vẫn cao: 91% so với 86% của baseline.
- **Chế độ 3 mức** (cùng ràng buộc):
  - (a)+(b) trong phạm vi: B1 78,6%, baseline 71,4%.
  - Ngoài phạm vi chấp nhận thẳng: 13,6% so với 14,5%.
  - Ngoài phạm vi lọt qua (chấp nhận + có thể là): 50,0% so với 49,1%.
- **Hiệu chỉnh:** ECE dev_ext sau temperature scaling 0,092 so với 0,090, gần như nhau. T của B1 = 0,575 (< 1), là điều bình thường với label smoothing 0,1: mô hình bị làm "mềm" khi train nên cần làm sắc lại.
- **Tốc độ:** cùng kiến trúc và cùng số tham số (4,24 M, 17,1 MB FP32). Đo lại cùng lúc (200 lần) thì trung vị B1 38,0 ms, baseline 37,9 ms. Một lần đo trước đó cho B1 63 ms là do máy đang bận.
- **Huấn luyện:** B1 chạy đủ 15/15 epoch, epoch tốt nhất là epoch cuối (val top-1 0,982), có thể chưa hội tụ hẳn. Thời gian cả kernel 64 phút.
- **Mít / sầu riêng theo dạng ảnh** (B1, rất ít ảnh):

  | | Nguyên quả | Múi |
  |---|---|---|
  | Mít | 2/3 | 5/5 |
  | Sầu riêng | 5/6 | 1/3 |

- **Cặp nhầm nhiều nhất của B1:** bầu → ổi 3/8, bí đỏ → đu đủ 2/5, bầu → đu đủ 2/8. Bầu vẫn là lớp yếu nhất.

Nhận định tạm (chưa phải đề xuất cuối): nếu B2 không tốt hơn rõ ràng trên dev_ext, B1 là ứng viên hợp lý hơn baseline. B1 có cùng chi phí suy luận, top-1 nhỉnh hơn (chưa có ý nghĩa thống kê) và từ chối tốt hơn.
