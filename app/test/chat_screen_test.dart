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

/// Dữ liệu thật + một dòng chat_thong_tin CHỈ DÙNG CHO TEST (kiểm cách hiển thị nguồn với URL giả).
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
  testWidgets('chưa có nội dung (bảng chat_thong_tin trống): chỉ có 5 loại giàu nhất, không có vai trò/biểu hiện', (
    t,
  ) async {
    final rong = fakeServices(
      query: (sql, args) async => sql.contains('FROM chat_thong_tin') ? <Map<String, Object?>>[] : fakeQuery(sql, args),
    );
    await pump(t, ChatScreen(services: rong, ma: 'vit_c'));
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

  group('nội dung thật (nutrient_info.csv, người dùng duyệt 2026-12-08)', () {
    Map<String, Object?> tt(String ma) => kDb['chat_thong_tin']!.firstWhere((r) => r['ma'] == ma);

    test('đủ 21 chất; chất bột đường, chất xơ ẩn biểu hiện thiếu; không câu "Nguồn không nêu"', () {
      expect(kDb['chat_thong_tin']!.length, 21);
      expect(kDb['chat_thong_tin']!.where((r) => r['hien_thieu'] == 0).map((r) => r['ma']).toSet(), {
        'chat_bot_duong',
        'chat_xo',
      });
      expect(kDb['chat_thong_tin']!.any((r) => (r['bieu_hien_thieu'] as String).contains('Nguồn không nêu')), isFalse);
    });

    testWidgets('kali: vai trò + biểu hiện thiếu thật + lời lưu ý', (t) async {
      await pump(t, ChatScreen(services: fakeServices(), ma: 'kali'));
      expect((t.widget(find.byKey(const Key('vai_tro'))) as Text).data, tt('kali')['vai_tro']);
      expect((t.widget(find.byKey(const Key('bieu_hien_thieu'))) as Text).data, tt('kali')['bieu_hien_thieu']);
      expect(find.byKey(const Key('luu_y_thieu')), findsOneWidget);
    });

    testWidgets('chất xơ: có vai trò, KHÔNG có mục Biểu hiện khi thiếu', (t) async {
      await pump(t, ChatScreen(services: fakeServices(), ma: 'chat_xo'));
      expect(find.byKey(const Key('vai_tro')), findsOneWidget);
      expect(find.text('Biểu hiện khi thiếu'), findsNothing);
      expect(find.byKey(const Key('luu_y_thieu')), findsNothing);
    });

    testWidgets('beta-caroten: "Xem mục Vitamin A" mở trang Vitamin A', (t) async {
      await pump(t, ChatScreen(services: fakeServices(), ma: 'beta_caroten'));
      expect(find.text('Xem mục Vitamin A'), findsOneWidget);
      expect(find.byKey(const Key('bieu_hien_thieu')), findsNothing);
      await t.tap(find.byKey(const Key('lien_ket_thieu')));
      await t.pumpAndSettle();
      expect((t.widget(find.byKey(const Key('bieu_hien_thieu'))) as Text).data, tt('vit_a_rae')['bieu_hien_thieu']);
    });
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
