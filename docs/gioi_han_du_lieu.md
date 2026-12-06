# Giới hạn của dữ liệu công khai (để ghi vào báo cáo)

Ghi nhận từ kiểm tra rò rỉ val (docs/val_leak_audit.md, docs/audit_calib_findings.md). Không suy diễn thêm ngoài số đo.

1. **S4 (misrakahmed) gần như là một chợ / một phiên chụp.** Ngay cả ảnh val S4 ít giống train nhất vẫn có cos cùng
   lớp ~0.86 (p10 = 0.858) với một ảnh train; 649/1 749 ảnh val S4 có cos ≥ 0.95. Trên val_sạch S4 vẫn đạt top-1
   0.9973. Kết quả trên S4 vì vậy chủ yếu đo khả năng nhận lại cùng bối cảnh chụp, không phải tổng quát hóa.
2. **S12 (muhriddinmuxiddinov) chứa lại ảnh của S4** (ví dụ cặp val S12-002852 ↔ train S4-010524, cos ≥ 0.95, cùng
   cảnh). 187/726 ảnh val S12 gần trùng train; trên val_sạch S12 vẫn 0.9981.
3. pHash ≤ 6 (Việc 3) không bắt được ảnh chụp liên tiếp lệch khung nhẹ: 1 203 / 6 210 ảnh val (19.4%) có ảnh train
   cùng lớp với cos ≥ 0.95; xem bằng mắt 20 cặp ngẫu nhiên: 20/20 cùng cảnh/vật thể.
4. Hệ quả: số chính báo cáo trên **val_sạch** (bỏ các ảnh trên) và kèm số **không tính S4, S12**; cả hai vẫn là dữ liệu
   công khai cùng phân bố với train → không thay thế được tập test tự chụp.
5. Từ chối ảnh ngoài phạm vi: OOS_val cùng nguồn công khai và cùng các tên với OOS dùng chọn ngưỡng → số từ chối
   hiện tại chỉ là "trên val + OOS_val công khai"; cần đo lại trên ảnh tự chụp (dev để chốt ngưỡng, test một lần).
