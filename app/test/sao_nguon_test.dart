import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:rau_cu_qua/nutrition/nutrition_repo.dart';
import 'package:rau_cu_qua/screens/compare_screen.dart';
import 'package:rau_cu_qua/screens/detail_screen.dart';
import 'package:rau_cu_qua/screens/gioi_thieu_screen.dart';
import 'package:rau_cu_qua/screens/ranking_screen.dart';
import 'package:rau_cu_qua/ui/sao_nguon.dart';
import 'package:rau_cu_qua/ui/theme.dart';

import 'fakes.dart';

/// Ô dinh dưỡng có cột `nguon` khác NULL (số thay do nghi lỗi nguồn gốc, src/thay_the_dinh_duong.py): dấu * và nguồn.
Future<void> pump(WidgetTester t, Widget w) async {
  await t.binding.setSurfaceSize(const Size(800, 3000));
  addTearDown(() => t.binding.setSurfaceSize(null));
  await t.pumpWidget(
    MaterialApp(
      theme: appTheme(),
      home: Scaffold(body: w),
    ),
  );
  await t.pumpAndSettle();
}

const usdaMangan = 'USDA FoodData Central, FDC 168448 (Pumpkin, raw)';

void main() {
  final repo = NutritionRepo(fakeQuery);

  test('CSDL: đúng 2 ô có nguồn khác, số Viện vẫn giữ ở gia_tri_goc_vdd', () {
    final thay = kDb['chat_dinh_duong']!.where((r) => r['nguon'] != null).toList();
    expect(thay.map((r) => (r['class_id'], r['chat'], r['gia_tri_goc'], r['gia_tri_goc_vdd'])).toList(), [
      ('7', 'mangan', '0,125', 16.0),
      ('16', 'magie', '25', 201.0),
    ]);
    expect(thay.every((r) => (r['ghi_chu'] as String).contains('Bảng TPTP VN 2007')), isTrue);
  });

  test('repo: card và xếp hạng mang nguồn + ghi chú; ô Viện có nguon null', () async {
    final c = await repo.card('7');
    final mn = c.row('mangan');
    expect((mn.giaTriGoc, mn.giaTri, mn.nguon), ('0,125', 0.125, usdaMangan));
    expect(mn.ghiChuNguon, contains('mã 4003'));
    expect(c.row('sat').nguon, isNull);
    expect(c.row('sat').ghiChuNguon, isNull);
    final mg = (await repo.ranking('magie')).firstWhere((r) => r.classId == '16');
    expect((mg.giaTriGoc, mg.giaTri), ('25', 25.0));
    expect(mg.nguon, contains('Sweet potato, raw, unprepared'));
    expect((await repo.ranking('magie')).where((r) => r.nguon != null).length, 1);
  });

  testWidgets('chi tiết bí đỏ: một dấu * ở mangan; chạm thì hiện nguồn và ghi chú', (t) async {
    await pump(t, DetailScreen(services: fakeServices(), classId: '7'));
    expect(find.byKey(const Key('sao_nguon')), findsOneWidget);
    expect(find.text('0,125 mg'), findsOneWidget);
    await t.ensureVisible(find.byKey(const Key('sao_nguon')));
    await t.tap(find.byKey(const Key('sao_nguon')));
    await t.pumpAndSettle();
    expect(find.text('Nguồn số liệu'), findsOneWidget);
    expect(find.text(usdaMangan), findsOneWidget);
    expect(find.textContaining('nghi lỗi nhập liệu'), findsOneWidget);
    await t.tap(find.text('Đóng'));
    await t.pumpAndSettle();
    expect(find.text('Nguồn số liệu'), findsNothing);
  });

  testWidgets('chi tiết cà chua: không có dấu *', (t) async {
    await pump(t, DetailScreen(services: fakeServices(), classId: '1'));
    expect(find.byKey(const Key('sao_nguon')), findsNothing);
  });

  testWidgets('so sánh bí đỏ – khoai lang: mỗi bên một dấu * (mangan bí đỏ, magie khoai lang)', (t) async {
    await pump(t, CompareScreen(services: fakeServices(), a: '7', b: '16'));
    expect(find.byKey(const Key('sao_nguon')), findsNWidgets(2));
  });

  testWidgets('xếp hạng magie: khoai lang 25 có dấu *', (t) async {
    await pump(t, RankingScreen(services: fakeServices()));
    await t.tap(find.byKey(const Key('chon_chat')));
    await t.pumpAndSettle();
    await t.ensureVisible(find.byKey(const ValueKey('muc_chat_magie')));
    await t.pumpAndSettle();
    await t.tap(find.byKey(const ValueKey('muc_chat_magie')));
    await t.pumpAndSettle();
    expect(find.text('25 mg'), findsWidgets);
    expect(find.byKey(const Key('sao_nguon')), findsOneWidget);
  });

  testWidgets('Giới thiệu: mục Nguồn dữ liệu có dòng thay thế', (t) async {
    await pump(t, GioiThieuScreen(services: fakeServices()));
    expect(find.text('Nguồn dữ liệu'), findsOneWidget);
    expect(find.text(kNguonThayThe), findsOneWidget);
    expect(kNguonThayThe, '2 giá trị được thay bằng số liệu USDA do nghi lỗi trong nguồn gốc');
  });
}
