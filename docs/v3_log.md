# Nhật ký v3 (vòng cuối, hạn 2026-12-11)

## 0. Phạm vi và quy tắc (người dùng, 2026-12-09)

- Chạy tự động như v2. Không đụng v1, v2, test_ext, test_v2 (test_v2 chỉ đọc ở bước 6, một lần cho v3).
- Train v3 = train v2 (train cũ + data_meta/v2_train_extra.csv ok) TRỪ 4 ảnh nhiễu V2W-07-0165, V2I-07-0186,
  V2W-07-0008, V2W-07-0155 (nêu trong kiểm tra bí đỏ 2026-12-09), CỘNG ảnh bổ sung v3:
  - 7 bí đỏ: 80–120 ảnh butternut / bí hồ lô (Cucurbita moschata) và bí tròn kiểu kabocha; KHÔNG thêm bí ngô cam
    Halloween. Bí hồ lô là lớp 7, khác bầu hồ lô (lớp 14).
  - 16 khoai lang, 29 nhãn, 15 củ cải trắng, 17 rau muống, 30 vải: mỗi lớp 60–100 ảnh.
  - Nguồn train: Wikimedia, iNaturalist, Openverse/Flickr (Openverse được phép cho train lần này). Không Open Images.
    Bắt buộc loại mọi tác giả có trong test_v2, test_ext, dev_ext; lọc trùng pHash ≤ 6 + cosine ≥ 0,95 với mọi tập.
  - Lọc bằng CLIP + Claude tự xem; contact sheet runs/v3_data/review/.
- Train Kaggle cấu hình giống hệt v2 (seed 42); QUEUED > 20 phút thì dừng báo người dùng.
- T trên val_sạch; t_cao/t_thap trên dev_ext theo đúng quy tắc v1/v2.
- Quy tắc chọn model (bước 4) chốt trong log này TRƯỚC khi chạy test_v2.
- Bước 7 (8 ảnh bí đỏ tự chụp, giả thuyết ghi trước trong docs/kiem_tra_bi_do_tu_chup.md).

## 1. Dữ liệu train bổ sung v3

## 4. Quy tắc chọn model cho app (CHỐT 2026-12-09 ≈ 04:25, TRƯỚC khi có bất kỳ số nào của v3 và trước test_v2)

Nguyên văn yêu cầu: "chọn v3 nếu top-1 v3 ≥ top-1 v2 − 1 điểm VÀ (a)+(b) v3 ≥ (a)+(b) v2 − 2 điểm VÀ OOS lọt v3 ≤
OOS lọt v2 + 5 điểm; ngược lại giữ v2."

- Đo trên dev_ext, mỗi model với T và t_cao/t_thap của chính nó (v2: data_meta/thresholds_v2.json; v3:
  data_meta/thresholds_v3.json, chọn bằng đúng quy tắc ba_muc của v1/v2). "Điểm" = điểm phần trăm (0,01).
- OOS lọt = chấp nhận + "có thể là" trên 51 ảnh ngoài phạm vi, trọng số mỗi nhóm = 1 (như ba_muc).
- Mốc v2 (runs/v2-aug-manh-bo-sung/dev_ext/summary.json, chưa làm tròn):
  top-1 = 0.8351648351648352; (a)+(b) = 0.7472527472527473; OOS lọt = 0.4824561403508773.
- Ngưỡng chọn v3: top-1 v3 ≥ 0.8251648351648352; (a)+(b) v3 ≥ 0.7272527472527472; OOS lọt v3 ≤ 0.5324561403508773.
  So trên số chưa làm tròn. test_v2 KHÔNG dùng để chọn.
