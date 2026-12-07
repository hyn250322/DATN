import 'package:flutter_test/flutter_test.dart';
import 'package:rau_cu_qua/intake/intake_repo.dart';
import 'package:rau_cu_qua/nutrition/nutrition_repo.dart';

import 'fakes.dart';

void main() {
  final repo = NutritionRepo(fakeQuery);

  test('xếp hạng: chỉ loại có số, nhiều nhất trước, đúng số nguyên văn', () async {
    final vc = await repo.ranking('vit_c');
    expect(vc.take(3).map((r) => (r.tenViet, r.giaTriGoc)).toList(), [
      ('ớt', '250'),
      ('súp lơ xanh', '88,1'),
      ('ổi', '62'),
    ]);
    expect(vc.length, 29);
    expect(vc.any((r) => r.classId == '26'), isFalse, reason: 'chôm chôm không có số vitamin C');
    final kali = await repo.ranking('kali');
    expect((kali.first.tenViet, kali.first.giaTriGoc), ('sầu riêng', '601'));
    expect(kali.any((r) => r.classId == '22'), isFalse, reason: 'thanh long không có số kali');
    final bc = await repo.ranking('beta_caroten');
    expect(bc.first.giaTriGoc, '6.597'); // cà rốt; dấu chấm là hàng nghìn
    expect(bc.first.giaTri, 6597);
    expect(await repo.ranking('khong_co_chat_nay'), isEmpty);
  });

  test('xếp hạng: bằng nhau thì class_id nhỏ trước', () async {
    final r = NutritionRepo((sql, args) async {
      if (sql.contains('FROM lop')) {
        return [
          for (final id in ['3', '12', '7']) {'class_id': id, 'ten_viet': 'l$id', 'ten_goi_khac': null},
        ];
      }
      return [
        for (final id in ['12', '3', '7'])
          {'class_id': id, 'gia_tri': id == '7' ? 5.0 : 9.0, 'gia_tri_goc': id == '7' ? '5' : '9', 'don_vi': 'mg'},
      ];
    });
    expect((await r.ranking('x')).map((e) => e.classId).toList(), ['3', '12', '7']);
  });

  test('so sánh: ngưỡng 10% theo giá trị lớn hơn, bỏ chất thiếu ở một bên', () async {
    final a = await repo.card('29'), b = await repo.card('30');
    final ss = soSanh(a, b);
    // thứ tự bảng chat
    expect(ss.aCaoHon, ['chat_dam', 'chat_bot_duong', 'vit_c', 'kali', 'canxi', 'kem', 'mangan', 'natri']);
    expect(ss.bCaoHon, ['sat']);
    expect(ss.gan, ['nang_luong', 'chat_xo', 'magie', 'dong', 'nuoc']); // 52/49: 5,8%; 1/1,1: 9,1%
    expect([...ss.aCaoHon, ...ss.bCaoHon, ...ss.gan], isNot(contains('chat_beo'))); // nhãn thiếu
  });

  test('tra cứu có năng lượng nguyên văn và nhóm', () async {
    final h = await repo.searchByName('sup lo');
    expect(h.map((x) => (x.classId, x.kcalGoc, nhomNgan(x.nhom))).toList(), [
      ('9', '39', 'Rau củ'),
      ('10', '34', 'Rau củ'),
    ]);
  });

  test('rau quả hôm nay: cộng theo ngày giờ máy, theo mục lịch sử; số gam phải > 0', () async {
    var t = DateTime(2026, 11, 11, 23, 50);
    final r = IntakeRepo(MemoryIntakeStore(), now: () => t);
    await r.add(classId: '1', gam: 100, lichSuId: 5);
    t = DateTime(2026, 11, 12, 0, 10);
    await r.add(classId: '1', gam: 150, lichSuId: 5);
    await r.add(classId: '22', gam: 80.5);
    expect(await r.tongNgay(), 230.5);
    expect(await r.tongNgay('2026-11-11'), 100);
    expect(await r.theoLichSu(), {5: 250.0});
    expect(() => r.add(classId: '1', gam: 0), throwsArgumentError);
  });

  test('rau quả hôm nay: khoai tây, khoai lang (CSDL thật) vẫn ghi nhưng không cộng vào mức 400 g', () async {
    final rec = (await repo.recommendations()).single;
    expect(rec.loaiTru.keys.toSet(), {'3', '16'});
    final r = IntakeRepo(MemoryIntakeStore(), now: () => DateTime(2026, 12, 6, 12));
    await r.add(classId: '3', gam: 200);
    await r.add(classId: '16', gam: 100);
    await r.add(classId: '1', gam: 150);
    expect(await r.tongNgay(null, rec.loaiTru.keys.toSet()), 150);
    expect(await r.tongNgay(), 450); // không bỏ gì thì vẫn đủ
    expect((await r.all()).length, 3);
    expect(() => r.add(classId: '1', gam: double.nan), throwsArgumentError);
  });
}
