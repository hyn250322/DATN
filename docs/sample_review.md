# Xem ảnh mẫu theo lớp – bộ

Ngày: 2026-10-20. Mỗi cặp lớp–bộ: 20 ảnh ngẫu nhiên (seed=42) trong thư mục có trang_thai = chac_chan,
gộp mọi tập con gốc. Ảnh ghép: `docs/samples/<class_id>_<bo>.jpg`; danh sách đường dẫn từng ô: `.txt` cùng tên.
Sinh bởi `python -I src/contact_sheet.py --classes 27 28 29 30 10 14 15 17 26 13`.

Cách đọc: số liệu dưới đây là **đếm bằng mắt trên 20 ảnh mẫu** (ước lượng thô, sai số lớn với n=20), không phải
đo trên toàn lớp. "Sai nhãn/lẫn loại" = ảnh tôi cho là không phải loại đó; "không điển hình" = đúng loại nhưng
dạng khác hẳn ảnh người dùng sẽ chụp (tranh vẽ, đã nấu, màu lạ...). Số trong ngoặc là số ô trên contact sheet.

Dạng ảnh: nguyen_qua (quả/củ nguyên, kể cả trên cây) · mui (múi/thịt quả tách riêng) · cat_lat (bổ đôi/cắt) ·
nhieu_qua (đống/chùm nhiều quả) · che_bien (đã nấu/chế biến).

## Tóm tắt

| Lớp – bộ | Sai nhãn/lẫn loại (ước lượng) | Không điển hình | Watermark/chữ | Bao bì | Dạng chính | Nhận xét chính |
|---|---|---|---|---|---|---|
| 27 mít – S6 | 0/20 | 1 (tranh vẽ) | ~7/20 | 0 | nguyen_qua 11, mui 4, nguyên+múi/bổ 5 | ảnh stock web |
| 27 mít – S9 | 1–3/20 (5–15%) | 1–2 | ~1/20 | 0 | nguyen_qua 20/20 (gần hết trên cây) | không có ảnh múi |
| 28 sầu riêng – S9 | 1/20 (5%) | 0 | ~8/20 | 0 | nguyên 7, bổ/mở vỏ thấy múi 10, múi cận 2 | lớp duy nhất 1 bộ |
| 29 nhãn – S6 | 0/20 | 1 | ~6/20 | 0 | nhieu_qua/chùm, nhiều ảnh trên cây | |
| 29 nhãn – S7 | 0/20 | 0 | ~2/20 | 5/20 hộp nhựa | nhieu_qua | ảnh chợ/siêu thị Đông Nam Á |
| 29 nhãn – S9 | 2–3/20 (10–15%) | 0 | ~6/20 | 0 | nhieu_qua, vài ảnh bóc vỏ | có ảnh nghi quả khác |
| 30 vải – S6 | 0–1/20 | 2–3 | ~7/20 | 0 | chùm trên cây, vài ảnh bóc vỏ | có ảnh quảng cáo bột chiết xuất |
| 30 vải – S7 | 0/20 | 0 | ~2/20 | 2/20 (thùng/khay, biển giá) | nhieu_qua | sạch, giống bối cảnh chợ |
| 10 súp lơ – S4 | 0/20 | 2 (súp lơ hỏng) | 0 | 0 | nguyen_qua | chụp điện thoại tại 1 chợ, ít đa dạng |
| 10 súp lơ – S6 | 0/20 | 5–6 | ~3/20 | 2/20 (bọc nilon có nhãn) | nguyen_qua, vài cat_lat | lẫn súp lơ tím/cam, romanesco, đã nấu |
| 14 bầu – S4 | 0/20 | 0 | 0 | 0 | nguyen_qua | 1 chợ, cùng người/chậu |
| 14 bầu – S6 | 0/20 | 0 | 0 | 0 | nguyen_qua | **trông như chính ảnh S4** |
| 15 củ cải trắng – S4 | 0/20 | 0 | 0 | 0 | nguyen_qua, bó nhiều củ | củ cải trắng dài (daikon) |
| 15 củ cải trắng – S6 | 0/20 | 0 | 0 | 0 | nguyen_qua | **trông như chính ảnh S4** |
| 17 rau muống – S7 | 0/20 | 0 | ~2/20 shutterstock + 2 biển giá | 3/20 túi nilon | bó rau, nền trắng nhiều | lớp yếu (251 ảnh) |
| 26 chôm chôm – S6 | 0/20 | 0 | ~0–1/20 | 0 | nhieu_qua; 9/20 có quả bóc vỏ | |
| 26 chôm chôm – S7 | 0/20 | 0 | ~3/20 (logo nhỏ) | 0 | nhieu_qua, đống ở chợ | |
| 26 chôm chôm – S9 | 0/20 | 2 (quả xanh/vàng) | ~3/20 | 0 | nhieu_qua, nhiều ảnh bóc vỏ | |
| 13 khổ qua – S4 | 0/20 | giống loại Ấn Độ (khổ qua nhỏ gai) | 2/20 dấu thời gian | 0 | nhieu_qua | ảnh liên tiếp gần như trùng (18, 19, 20) |
| 13 khổ qua – S6 | 0/20 | như S4 | 2/20 dấu thời gian | 0 | nhieu_qua | **trông như chính ảnh S4** (5 ≈ S4-4; 17, 20 ≈ S4-18..20) |
| 13 khổ qua – S9 | 0/20 | ~5 (3 quả chín đỏ/cam, 1 tranh vẽ, 1 ảnh chế) | ~4/20 + 1 chữ Trung | 0 | nguyen_qua/nhieu_qua | đa dạng giống hơn |

## Chi tiết từng cặp

### 27 mít
- **S6** (549 ảnh): đúng loại 20/20 (ô 13 là tranh vẽ vector mít + múi). Dạng: nguyên quả 11 (1, 3, 7, 8, 9, 10, 11, 12, 14, 17, 19 — phần lớn trên cây),
  chỉ múi 4 (2, 4, 5, 18), nguyên/bổ đôi kèm múi 5 (6, 13, 15, 16, 20). Watermark stock (alamy, CanStock, Dreamstime, Shutterstock): 2, 6, 7, 8, 11, 15, 20; ô 15 có chữ "Health Benefits of Jackfruit".
  **Tỉ lệ ước lượng: nguyên quả ~55%, múi ~20%, nguyên+múi ~25%.**
- **S9 fruits-100** (450 ảnh): mít thật ở phần lớn ảnh, nhưng **không có ảnh múi nào** (20/20 nguyên quả, đa số trên cây hoặc đống quả ở chợ).
  Nghi sai: ô 2 (một quả tròn vàng trơn, giống họ cam/bưởi hơn là mít), ô 14 (cây cảnh trong chậu, quả nhỏ, khó xác định), ô 6 (ảnh ghép nhiều khung).
  Ảnh độ phân giải thấp. **Kết luận: S9 đúng là mít ở khoảng 17–19/20; chỉ cho dạng nguyên quả.**

### 28 sầu riêng (chỉ có S9)
- **S9** (450 ảnh): ảnh sầu riêng thật ở 19/20; ô 18 nhiều khả năng là **mãng cầu xiêm** (quả xanh thuôn, gai mềm) → sai nhãn.
  Dạng: nguyên quả kín 7 (3, 4, 8, 9, 10, 14, 19); quả bổ/mở vỏ thấy múi 10 (1, 2, 5, 7, 11, 12, 13, 15, 16, 17); múi cận cảnh 2 (6, 20).
  Watermark Dreamstime nhiều (4, 5, 8, 11, 13, 15, 16, 17). **Tỉ lệ ước lượng: nguyên quả ~35–40%, có múi (mở vỏ hoặc múi) ~60%; hầu như không có múi đã bóc rời đóng hộp.**
- Lớp này chỉ 450 ảnh từ một bộ → yếu, và toàn ảnh stock.

### 29 nhãn
- **S6**: đúng 20/20 (ô 8 là chùm hoa/quả non, khó nhận). Nhiều ảnh trên cây (3, 4, 5, 8, 11, 17, 19). Watermark: 6, 7, 15, 16, 17, 18.
- **S7**: đúng 20/20; hộp nhựa siêu thị 2, 8, 17, 18, 20 (ô 2 có tem mã vạch); ô 11 bày ở chợ cạnh na. Watermark chữ Trung ở ô 9.
- **S9**: nghi sai ô 1 (quả cam nhỏ, giống quất/kim quất), ô 4 (chùm quả vàng nhỏ trên cây lá kép, không giống nhãn), ô 5 (quả nâu to trên giấy kẻ ô, giống hồng xiêm). Watermark: 3, 6, 8, 11, 13, 16.

### 30 vải
- **S6**: vải 19–20/20; ô 2 và 14 là quả xanh chưa chín; ô 18 là ảnh quảng cáo bột chiết xuất (JinTai, có chữ phủ); ô 7 có chữ "How To Grow A Lychee Tree From Seed". Watermark: 6, 10, 12, 14, 19.
- **S7**: 20/20 đúng, sạch; biển giá ở chợ (10, 16). Đáng chú ý: một số quả vải ở S7 (4, 5) có màu vàng xanh, dễ nhầm với chôm chôm/nhãn ở ảnh nhỏ.

### 10 súp lơ
- **S4**: 20/20 súp lơ trắng, chụp ở chợ (có vẻ cùng một nơi); ô 16, 18 là súp lơ hỏng/thâm trên nền trắng; ô 3 là cảnh quầy có cả cà chua, cà rốt, bông cải xanh (nhiều đối tượng).
- **S6**: súp lơ ở 20/20, nhưng không điển hình: ô 9 (súp lơ tím/cam/vàng), 10 (romanesco xanh), 16–17 (đã nấu — che_bien), 18–19 (bọc nilon có nhãn "Ocean Mist", "Iceland LARGE CAULIFLOWER"), 20 (đặt cạnh bông cải xanh — lẫn cặp dễ nhầm trong cùng ảnh). Cắt lát: 1, 4. Watermark: 3, 8, 11.

### 14 bầu
- **S4**: 20/20 bầu dài xanh, chụp ở chợ, cùng người/cùng chậu xanh/cùng cân; rất ít đa dạng.
- **S6**: 20/20 bầu, **cùng bối cảnh, cùng người, cùng chậu với S4** → nhiều khả năng S6 đã gộp ảnh S4 vào lớp này (1050 = 1000 train + 50 test). Chờ kết quả dedupe (Phần C) để xác nhận.

### 15 củ cải trắng
- **S4**: 20/20 củ cải trắng dài (daikon), không thấy củ cải đỏ tròn. Cùng chợ.
- **S6**: 20/20 củ cải trắng, **bối cảnh giống S4** (tấm bìa, khay đỏ/xanh) → nghi trùng S4, chờ dedupe.

### 17 rau muống (chỉ có S7)
- **S7**: 20/20 rau muống. Nền trắng (ảnh sản phẩm) khoảng 10/20; túi nilon 3, 17, 19; biển giá 14, 19; Shutterstock 2, 4. Lá ở ô 15 hơi tròn nhưng vẫn là rau muống.
  Lớp chỉ có 251 ảnh (1 bộ) → yếu nhất.

### 26 chôm chôm
- **S6**: 20/20; 9/20 có quả bóc vỏ thấy cùi trắng (3, 4, 7, 11, 12, 14, 17, 18, 20) → dễ nhầm với vải/nhãn đã bóc. Ô 16 quả xanh non.
- **S7**: 20/20; đống quả ở chợ, logo nhỏ ở 2, 14, 15.
- **S9**: 20/20; quả xanh/vàng ở 3, 7, 20; nhiều ảnh bóc vỏ (4, 5, 9, 11, 13–18). Watermark: 3, 6, 8.

### 13 khổ qua
- **S4**: 20/20 khổ qua, nhưng là loại nhỏ nhiều gai (giống Ấn Độ), khác khổ qua dài phổ biến ở Việt Nam. Ô 18, 19, 20 gần như cùng một khung hình (ảnh chụp liên tiếp). Dấu thời gian "2019/10/7" trên ô 7, 8.
- **S6**: giống S4 (cùng giống, cùng rổ, dấu thời gian 2019/10/7 ở ô 2, 7, 12); ô 5 ≈ S4 ô 4; ô 17, 20 ≈ S4 ô 18–20 → nghi trùng S4.
- **S9**: đa dạng giống hơn (dài, nhiều kích cỡ), ảnh web. Không điển hình: quả chín đỏ/cam bổ (8, 15, 18), tranh vẽ (2), ảnh chế có chữ "Bitter Melons" (13), chữ Trung (6), nền trong suốt (5). Watermark: 3, 16, 19.

## Đề xuất (chưa làm, chờ bạn quyết)
1. **S4 ↔ S6 có vẻ trùng nhau** ở bầu, củ cải trắng, khổ qua (và có thể súp lơ, bí đỏ, cà chua, cà rốt...). Nếu dedupe xác nhận, số ảnh *thật* của các lớp này sẽ giảm đáng kể. Ảnh S4 lại ít đa dạng (một chợ, ảnh liên tiếp) → nên coi mỗi lớp của S4 gần như một "nhóm chụp", cần cẩn thận khi chia train/val.
2. **Sầu riêng** (450, 1 bộ, có 1 ảnh mãng cầu xiêm) và **rau muống** (251, 1 bộ) là hai lớp yếu nhất. Phương án: (a) giữ và chấp nhận; (b) xem lại S2/S8 hoặc một bộ khác chỉ cho 2 lớp này; (c) bạn cho phép chụp bổ sung (CLAUDE.md có ngoại lệ cho lớp thiếu ảnh nghiêm trọng).
3. **Mít**: dạng múi chỉ có ở S6 (~45% ảnh mẫu có múi); S9 toàn quả nguyên. **Sầu riêng**: chủ yếu quả bổ/mở vỏ; gần như không có múi bóc rời/đóng hộp. Để báo cáo theo dạng (nguyen_qua/mui), cần gán dang_anh — đề xuất gán tay cho mít và sầu riêng (~1000 + 450 ảnh) hoặc chỉ trên tập val.
4. **Ảnh không điển hình** (tranh vẽ, đã nấu, quảng cáo, súp lơ màu, romanesco, khổ qua chín đỏ): đề xuất lọc bằng tay sau dedupe, nhưng chỉ ghi nhãn trong metadata (không xóa).
5. **Nghi sai nhãn ở S9** (mít ô 2, sầu riêng ô 18, nhãn ô 1, 4, 5 → khoảng 5–15%): S9 cần soát kỹ hơn trước khi dùng.
6. Watermark stock (S6, S9 nhiều): mô hình có thể học watermark; cân nhắc so sánh độ chính xác có/không có ảnh watermark (chưa làm).
