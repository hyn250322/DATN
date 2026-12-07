import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:rau_cu_qua/intake/intake_repo.dart';
import 'package:rau_cu_qua/main.dart';
import 'package:rau_cu_qua/nutrition/nutrition_repo.dart';
import 'package:rau_cu_qua/screens/chat_screen.dart';
import 'package:rau_cu_qua/screens/compare_screen.dart';
import 'package:rau_cu_qua/screens/detail_screen.dart';
import 'package:rau_cu_qua/screens/ranking_screen.dart';
import 'package:rau_cu_qua/ui/loi_luu_y.dart';
import 'package:rau_cu_qua/ui/theme.dart';

import 'fakes.dart';

Future<void> pump(WidgetTester t, Widget w) async {
  await t.binding.setSurfaceSize(const Size(800, 3000));
  addTearDown(() => t.binding.setSurfaceSize(null));
  await t.pumpWidget(MaterialApp(theme: appTheme(), home: w));
  await t.pumpAndSettle();
}

/// Dữ liệu thật + một dòng chat_thong_tin CHỈ DÙNG CHO TEST (nội dung thật chờ người dùng duyệt, chưa vào CSDL).
Services coThongTin() => Services(
  loadCfg(),
  FakeClassifier(null),
  NutritionRepo((sql, args) async {
    if (sql.contains('FROM chat_thong_tin')) {
      return [
        {
          'vai_tro': 'VAI TRÒ THỬ',
          'bieu_hien_thieu': 'BIỂU HIỆN THỬ',
          'nguon_url': 'https://example.invalid/a | https://example.invalid/b',
          'ngay_truy_cap': '2026-12-06',
        },
      ];
    }
    return fakeQuery(sql, args);
  }),
  FakeHistory([]),
  IntakeRepo(MemoryIntakeStore()),
);

void main() {
  testWidgets('chưa có nội dung đã duyệt: chỉ có 5 loại giàu nhất (dữ liệu xếp hạng), không có vai trò/biểu hiện', (
    t,
  ) async {
    await pump(t, ChatScreen(services: fakeServices(), ma: 'vit_c'));
    expect(find.text('Vitamin C'), findsOneWidget);
    expect(find.text('trong 30 loại của ứng dụng, mỗi 100 g ăn được'), findsOneWidget);
    expect(find.byKey(const Key('vai_tro')), findsNothing);
    expect(find.byKey(const Key('luu_y_thieu')), findsNothing);
    final ids = (await NutritionRepo(fakeQuery).ranking('vit_c')).take(5).map((r) => r.classId).toList();
    expect(ids, ['12', '9', '25', '29', '24']);
    for (final id in ids) {
      expect(find.byKey(ValueKey('top_$id')), findsOneWidget);
    }
    expect(find.text('250 mg'), findsOneWidget);
    expect(find.text(kLuuYSoLieu), findsOneWidget);

    await t.tap(find.byKey(const Key('xem_tat_ca')));
    await t.pumpAndSettle();
    expect(find.byType(RankingScreen), findsOneWidget);
    expect((t.widget(find.byKey(const Key('hang_1'))) as Text).data, 'Ớt');
  });

  testWidgets('có nội dung: vai trò, biểu hiện thiếu + lời lưu ý, dòng nguồn', (t) async {
    await pump(t, ChatScreen(services: coThongTin(), ma: 'kali'));
    expect((t.widget(find.byKey(const Key('vai_tro'))) as Text).data, 'VAI TRÒ THỬ');
    expect((t.widget(find.byKey(const Key('bieu_hien_thieu'))) as Text).data, 'BIỂU HIỆN THỬ');
    expect((t.widget(find.byKey(const Key('luu_y_thieu'))) as Text).data, kLuuYBieuHienThieu);
    expect(
      (t.widget(find.byKey(const Key('nguon_thong_tin'))) as Text).data,
      'Nguồn vai trò và biểu hiện thiếu: https://example.invalid/a ; https://example.invalid/b. Truy cập 06/12/2026.',
    );
  });

  testWidgets('Xem tất cả chọn sẵn đúng chất ở màn Xếp hạng', (t) async {
    await pump(t, ChatScreen(services: fakeServices(), ma: 'kali'));
    await t.tap(find.byKey(const Key('xem_tat_ca')));
    await t.pumpAndSettle();
    expect((t.widget(find.byKey(const Key('hang_1'))) as Text).data, 'Sầu riêng');
  });

  testWidgets('mở từ thẻ dinh dưỡng, So sánh và Xếp hạng', (t) async {
    await pump(t, DetailScreen(services: fakeServices(), classId: '1'));
    await t.tap(find.byKey(const ValueKey('chat_kali')));
    await t.pumpAndSettle();
    expect(find.byType(ChatScreen), findsOneWidget);
    expect(find.text('Kali'), findsWidgets);

    await t.pumpWidget(const SizedBox());
    await pump(t, CompareScreen(services: fakeServices(), a: '29', b: '30'));
    await t.tap(find.byKey(const ValueKey('ss_chat_sat')));
    await t.pumpAndSettle();
    expect(find.byType(ChatScreen), findsOneWidget);

    await t.pumpWidget(const SizedBox());
    await pump(t, Scaffold(body: RankingScreen(services: fakeServices())));
    await t.tap(find.byKey(const Key('mo_chat')));
    await t.pumpAndSettle();
    expect(find.byType(ChatScreen), findsOneWidget);
    expect(find.text('Vitamin C'), findsWidgets);
  });
}
