import 'package:flutter_test/flutter_test.dart';
import 'package:rau_cu_qua/nutrition/nutrition_repo.dart';

import 'fakes.dart';

/// Giả lập truy vấn: chỉ kiểm tra cách ánh xạ. Câu SQL thật chỉ chạy trên điện thoại (không thêm gói sqflite cho máy tính).
/// Bảng `chat` lấy từ CSDL thật (test/fixtures/nutrition_db.json).
NutritionRepo repo({required List<Map<String, Object?>> lop, List<Map<String, Object?>> chat = const []}) =>
    NutritionRepo((sql, args) async {
      if (sql.contains('FROM chat ORDER BY thu_tu')) return fakeQuery(sql, args);
      if (sql.contains('FROM lop')) return lop;
      if (sql.contains('FROM chat_dinh_duong')) return chat;
      if (sql.contains('FROM khuyen_nghi_loai_tru')) {
        return [
          {'ma': 'rau_trai_cay_ngay', 'class_id': '3', 'ly_do': 'củ giàu tinh bột'},
          {'ma': 'khac', 'class_id': '9', 'ly_do': 'không thuộc mức này'},
        ];
      }
      return [
        {
          'ma': 'rau_trai_cay_ngay',
          'mo_ta': 'Ít nhất 400 g',
          'gia_tri': 400.0,
          'don_vi': 'g',
          'doi_tuong': 'người trưởng thành',
          'to_chuc': 'WHO',
          'nguon_url': null,
        },
      ];
    });

Map<String, Object?> row(String chat, String goc, double v, {String? note, String dv = 'g'}) => {
  'chat': chat,
  'don_vi': dv,
  'gia_tri': v,
  'gia_tri_goc': goc,
  'ma_so_vdd': '4005',
  'nguon_url': 'https://example.invalid',
  'ngay_truy_cap': '2026-10-26',
  'ghi_chu': note,
};

void main() {
  test(
    '21 chất theo bảng chat; "0,0" là số 0 giữ nguyên văn; không có dòng -> null; số hàng nghìn giữ nguyên',
    () async {
      final c = await repo(
        lop: [
          {'ten_viet': 'cà chua', 'co_du_lieu': 1},
        ],
        chat: [
          row('chat_dam', '0,6', 0.6),
          row('chat_beo', '0,0', 0),
          row('beta_caroten', '1.512', 1512, dv: 'mcg'),
        ],
      ).card('1');
      final dm = kDb['chat']!.map((r) => r['ma']).toList();
      expect(c.rows.map((r) => r.chat).toList(), dm);
      expect(c.rows.length, 21);
      expect(c.row('chat_dam').giaTriGoc, '0,6');
      expect(c.row('chat_beo').giaTriGoc, '0,0');
      expect(c.row('chat_beo').giaTri, 0);
      expect(c.row('beta_caroten').giaTriGoc, '1.512');
      expect(c.row('beta_caroten').giaTri, 1512);
      expect(c.row('beta_caroten').ghiChuChat, 'tiền chất vitamin A');
      expect(c.row('vit_c').giaTriGoc, isNull); // trang không có -> "–"
      expect(c.row('vit_c').giaTri, isNull);
      expect(c.row('vit_c').ten, 'Vitamin C');
      expect(c.row('vit_c').donVi, 'mg'); // đơn vị lấy từ bảng chat khi thiếu số
      expect(c.nguon.length, 1);
      expect(c.choDoiChieu, isFalse);
    },
  );

  test('so sánh dùng mã chất, bỏ chất thiếu số', () async {
    Future<NutritionCard> the(List<Map<String, Object?>> chat) => repo(
      lop: [
        {'ten_viet': 'x', 'co_du_lieu': 1},
      ],
      chat: chat,
    ).card('1');
    final a = await the([row('chat_dam', '2', 2), row('chat_beo', '0,0', 0), row('kali', '100', 100, dv: 'mg')]);
    final b = await the([row('chat_dam', '1', 1), row('chat_beo', '0,0', 0)]);
    final ss = soSanh(a, b);
    expect(ss.aCaoHon, ['chat_dam']);
    expect(ss.gan, ['chat_beo']);
    expect(ss.bCaoHon, isEmpty);
  });

  test('gần bằng: chênh dưới 10% theo giá trị lớn hơn; đúng 10% là khác; cả hai 0 là gần bằng', () async {
    Future<NutritionCard> the(List<Map<String, Object?>> chat) => repo(
      lop: [
        {'ten_viet': 'x', 'co_du_lieu': 1},
      ],
      chat: chat,
    ).card('1');
    final a = await the([row('chat_dam', '10', 10), row('chat_beo', '0', 0), row('chat_xo', '9,1', 9.1)]);
    final b = await the([row('chat_dam', '9', 9), row('chat_beo', '0,0', 0), row('chat_xo', '10', 10)]);
    final ss = soSanh(a, b);
    expect(ss.aCaoHon, ['chat_dam']); // 10 và 9: chênh đúng 10% -> không phải gần bằng
    expect(ss.gan, ['chat_beo', 'chat_xo']); // 0 và 0; 9,1 và 10: 9%
    expect(ss.bCaoHon, isEmpty);
  });

  test('khuyến nghị mang danh sách loại trừ của đúng mức đó', () async {
    final r = (await repo(lop: []).recommendations()).single;
    expect(r.loaiTru, {'3': 'củ giàu tinh bột'});
  });

  test('ghi chú "chờ PDF gốc" bật cờ chờ đối chiếu', () async {
    final c = await repo(
      lop: [
        {'ten_viet': 'sầu riêng', 'co_du_lieu': 1},
      ],
      chat: [row('sat', '1', 1, note: 'chờ PDF gốc', dv: 'mg')],
    ).card('28');
    expect(c.choDoiChieu, isTrue);
  });

  test('lớp chưa có số liệu không sinh số', () async {
    final c = await repo(
      lop: [
        {'ten_viet': 'gừng', 'co_du_lieu': 0},
      ],
    ).card('6');
    expect(c.coDuLieu, isFalse);
    expect(c.rows.every((r) => r.giaTriGoc == null), isTrue);
  });

  test('class_id lạ báo lỗi', () async {
    expect(repo(lop: []).card('999'), throwsArgumentError);
  });

  test('URL WHO trống vẫn đọc được', () async {
    final r = await repo(lop: []).recommendations();
    expect(r.single.nguonUrl, isNull);
    expect(r.single.toChuc, 'WHO');
  });

  group('tìm theo tên', () {
    // Giống các dòng lop trong data_meta/nutrition.sqlite (lớp 9, 10 có tên gọi khác).
    final lop = [
      {'class_id': '1', 'ten_viet': 'cà chua', 'ten_goi_khac': null, 'co_du_lieu': 1},
      {'class_id': '8', 'ten_viet': 'bắp cải', 'ten_goi_khac': null, 'co_du_lieu': 0},
      {'class_id': '9', 'ten_viet': 'súp lơ xanh', 'ten_goi_khac': 'bông cải xanh, broccoli', 'co_du_lieu': 1},
      {'class_id': '10', 'ten_viet': 'súp lơ trắng', 'ten_goi_khac': 'bông cải trắng, cauliflower', 'co_du_lieu': 0},
    ];
    Future<List<String>> ids(String q) async => (await repo(lop: lop).searchByName(q)).map((h) => h.classId).toList();

    test('"bông cải" tìm được cả súp lơ xanh và súp lơ trắng', () async {
      expect(await ids('bông cải'), ['9', '10']);
      expect(await ids('bông cải xanh'), ['9']);
      expect(await ids('broccoli'), ['9']);
      expect(await ids('Cauliflower'), ['10']);
    });

    test('tên hiển thị mới, không dấu, hoa thường, thừa khoảng trắng', () async {
      expect(await ids('súp lơ'), ['9', '10']);
      expect(await ids('  SUP   LO trang '), ['10']);
      expect(await ids('bong cai'), ['9', '10']);
      expect(await ids('cải'), ['8', '9', '10']); // "bắp cải" cũng chứa "cải"
    });

    test('rỗng: cả danh sách theo class_id; không khớp: rỗng', () async {
      expect(await ids('   '), ['1', '8', '9', '10']);
      expect(await ids('sầu riêng'), isEmpty);
    });

    test('kết quả mang tên gọi khác để hiển thị', () async {
      final h = (await repo(lop: lop).searchByName('broccoli')).single;
      expect(h.tenViet, 'súp lơ xanh');
      expect(h.tenGoiKhac, ['bông cải xanh', 'broccoli']);
      expect(h.coDuLieu, isTrue);
    });
  });

  test('boDau: đủ bảng chữ có dấu, cả chuỗi NFD', () {
    expect(boDau('ÀÁẠẢÃÂẦẤẬẨẪĂẰẮẶẲẴ ÈÉẸẺẼÊỀẾỆỂỄ ÌÍỊỈĨ'), 'aaaaaaaaaaaaaaaaa eeeeeeeeeee iiiii');
    expect(boDau('ÒÓỌỎÕÔỒỐỘỔỖƠỜỚỢỞỠ ÙÚỤỦŨƯỪỨỰỬỮ ỲÝỴỶỸ Đ'), 'ooooooooooooooooo uuuuuuuuuuu yyyyy d');
    expect(boDau('súp lờ'), 'sup lo'); // dấu tổ hợp
  });

  test('thẻ dinh dưỡng có tên gọi khác', () async {
    final c = await repo(
      lop: [
        {'ten_viet': 'súp lơ xanh', 'co_du_lieu': 1, 'ten_goi_khac': 'bông cải xanh, broccoli'},
      ],
    ).card('9');
    expect(c.tenGoiKhac, ['bông cải xanh', 'broccoli']);
  });

  test('khuyến nghị: mức tham chiếu lấy từ CSDL, tỉ lệ là phép chia', () async {
    final r = (await repo(lop: []).recommendations()).single;
    expect(r.giaTri, 400.0);
    expect(r.donVi, 'g');
    expect(r.tiLe(150), closeTo(0.375, 1e-12));
  });

  test('parseGrams: chấp nhận dấu phẩy và "g", từ chối âm/chữ', () {
    expect(parseGrams('150'), 150);
    expect(parseGrams(' 80,5 g'), 80.5);
    expect(parseGrams('0'), 0);
    expect(parseGrams(''), isNull);
    expect(parseGrams('-5'), isNull);
    expect(parseGrams('abc'), isNull);
  });
}
