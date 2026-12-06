import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:rau_cu_qua/core/cai_dat.dart';
import 'package:rau_cu_qua/screens/compare_screen.dart';
import 'package:rau_cu_qua/screens/detail_screen.dart';
import 'package:rau_cu_qua/screens/ranking_screen.dart';
import 'package:rau_cu_qua/screens/shell.dart';
import 'package:rau_cu_qua/ui/loi_luu_y.dart';
import 'package:rau_cu_qua/ui/theme.dart';

import 'fakes.dart';

Future<void> pump(WidgetTester t, Widget w) async {
  await t.binding.setSurfaceSize(const Size(800, 3000));
  addTearDown(() => t.binding.setSurfaceSize(null));
  await t.pumpWidget(MaterialApp(theme: appTheme(), home: w));
  await t.pumpAndSettle();
}

void main() {
  testWidgets('lần mở đầu: hộp "Lưu ý khi sử dụng", bấm "Tôi đã hiểu" thì lưu, lần sau không hiện', (t) async {
    final store = MemoryCaiDatStore();
    await pump(t, AppShell(services: fakeServices(caiDat: store)));
    expect(find.byType(AlertDialog), findsOneWidget);
    expect(find.text(kLuuYTieuDe), findsOneWidget);
    for (final y in kLuuYCacY) {
      expect(find.text(y), findsOneWidget);
    }
    await t.tapAt(const Offset(5, 5)); // chạm ngoài hộp: không đóng
    await t.pumpAndSettle();
    expect(find.byType(AlertDialog), findsOneWidget);
    await t.tap(find.byKey(const Key('nut_da_hieu')));
    await t.pumpAndSettle();
    expect(find.byType(AlertDialog), findsNothing);
    expect(store.data[kKhoaDaHieuLuuY], kPhienBanLuuY);

    await t.pumpWidget(const SizedBox());
    await pump(t, AppShell(services: fakeServices(caiDat: store)));
    expect(find.byType(AlertDialog), findsNothing);
  });

  testWidgets('nút ⓘ ở trang chủ mở màn Giới thiệu có đủ lưu ý', (t) async {
    await pump(t, AppShell(services: fakeServices()));
    await t.tap(find.byKey(const Key('nut_gioi_thieu')));
    await t.pumpAndSettle();
    expect(find.text('Giới thiệu'), findsOneWidget);
    expect(find.byKey(const Key('luu_y_tieu_de')), findsOneWidget);
    expect(find.text(kLuuYMoDau), findsOneWidget);
    expect(find.text(kLuuYCacY.last), findsOneWidget);
  });

  testWidgets('chân thẻ dinh dưỡng, So sánh, Xếp hạng có lời lưu ý số liệu', (t) async {
    for (final w in [
      DetailScreen(services: fakeServices(), classId: '1'),
      CompareScreen(services: fakeServices(), a: '29', b: '30'),
      Scaffold(body: RankingScreen(services: fakeServices())),
    ]) {
      await pump(t, w);
      expect((t.widget(find.byKey(const Key('luu_y_so_lieu'))) as Text).data, kLuuYSoLieu);
      await t.pumpWidget(const SizedBox());
    }
  });
}
