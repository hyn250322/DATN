import 'dart:io';

import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:rau_cu_qua/classify/decision.dart';
import 'package:rau_cu_qua/history/history_repo.dart';
import 'package:rau_cu_qua/main.dart';
import 'package:rau_cu_qua/screens/history_screen.dart';
import 'package:rau_cu_qua/screens/routes.dart';
import 'package:rau_cu_qua/ui/theme.dart';

import 'fakes.dart';

/// Màn Kết quả theo chế độ 3 mức (moKetQua) và Lịch sử lưu mức + lựa chọn.
const nhan = Decision(
  [Candidate('8', 'bắp cải', 0.999), Candidate('1', 'cà chua', 1e-4), Candidate('2', 'cà rốt', 1e-5)],
  0.999,
  Muc.nhan,
);
const coThe = Decision(
  [Candidate('19', 'cam', 0.81), Candidate('25', 'ổi', 0.1), Candidate('20', 'xoài', 0.05)],
  0.81,
  Muc.coTheLa,
);
const tuChoi = Decision(
  [Candidate('19', 'cam', 0.41), Candidate('25', 'ổi', 0.23), Candidate('20', 'xoài', 0.12)],
  0.41,
  Muc.tuChoi,
);

Future<void> moTu(WidgetTester t, Services s, Decision d, {int? lichSuId}) async {
  await t.binding.setSurfaceSize(const Size(800, 3000));
  addTearDown(() => t.binding.setSurfaceSize(null));
  await t.pumpWidget(
    MaterialApp(
      theme: appTheme(),
      home: Builder(
        builder: (c) => Scaffold(
          body: TextButton(
            onPressed: () => moKetQua(c, s, null, d, lichSuId: lichSuId),
            child: const Text('mo'),
          ),
        ),
      ),
    ),
  );
  await t.tap(find.text('mo'));
  await t.pumpAndSettle();
}

void main() {
  testWidgets('nhận: mở thẳng thẻ dinh dưỡng top-1', (t) async {
    await moTu(t, fakeServices(), nhan);
    expect(find.text('Bắp cải'), findsWidgets);
    expect(find.byKey(const Key('tieu_de_co_the_la')), findsNothing);
    expect(find.byKey(const Key('giai_thich_tu_choi')), findsNothing);
  });

  testWidgets('có thể là: top-3 (tên, %), chạm một loại thì ghi lựa chọn và mở trang dinh dưỡng loại đó', (t) async {
    final s = fakeServices();
    await moTu(t, s, coThe, lichSuId: 7);
    expect(find.byKey(const Key('tieu_de_co_the_la')), findsOneWidget);
    for (final c in coThe.top3) {
      expect(find.byKey(ValueKey('chon_${c.classId}')), findsOneWidget);
    }
    expect(find.text('Cam'), findsOneWidget);
    expect(find.text('81%'), findsOneWidget);
    expect(find.text('Ổi'), findsOneWidget);
    expect(find.text('10%'), findsOneWidget);
    expect(find.byKey(const Key('khong_phai_loai_nao')), findsOneWidget);
    await t.tap(find.byKey(const ValueKey('chon_25')));
    await t.pumpAndSettle();
    expect((s.history as FakeHistory).luaChon, {7: '25'});
    expect(find.text('Bạn chọn · 10%'), findsOneWidget);
    expect(find.text('Ổi'), findsWidgets);
  });

  testWidgets('có thể là -> "Không phải loại nào": ghi lựa chọn, sang màn từ chối không lặp gợi ý', (t) async {
    final s = fakeServices();
    await moTu(t, s, coThe, lichSuId: 9);
    await t.tap(find.byKey(const Key('khong_phai_loai_nao')));
    await t.pumpAndSettle();
    expect((s.history as FakeHistory).luaChon, {9: kKhongPhaiLoaiNao});
    expect(find.byKey(const Key('giai_thich_tu_choi')), findsOneWidget);
    expect(find.byKey(const Key('goi_y_tu_choi')), findsNothing);
    expect(find.byKey(const Key('tieu_de_co_the_la')), findsNothing);
  });

  testWidgets('có thể là không có lịch sử (lichSuId null): chọn vẫn mở trang, không ghi gì', (t) async {
    final s = fakeServices();
    await moTu(t, s, coThe);
    await t.tap(find.byKey(const ValueKey('chon_19')));
    await t.pumpAndSettle();
    expect((s.history as FakeHistory).luaChon, isEmpty);
    expect(find.text('Bạn chọn · 81%'), findsOneWidget);
  });

  testWidgets('từ chối: màn từ chối có gợi ý gần nhất, không có màn "có thể là"', (t) async {
    await moTu(t, fakeServices(), tuChoi);
    expect(find.byKey(const Key('giai_thich_tu_choi')), findsOneWidget);
    expect(find.byKey(const Key('goi_y_tu_choi')), findsOneWidget);
    expect(find.byKey(const Key('tieu_de_co_the_la')), findsNothing);
  });

  testWidgets('lịch sử: nhãn theo mức và lựa chọn; đếm "chưa nhận ra"', (t) async {
    final now = DateTime(2026, 12, 8, 10);
    HistoryEntry e(int id, Decision d, {String? luaChon}) => HistoryEntry(
      id: id,
      thoiGian: now.subtract(Duration(minutes: id)),
      anhGoc: File('khong_co.jpg'),
      anhNho: File('khong_co.jpg'),
      decision: d,
      phienBanModel: '1.0.0',
      luaChon: luaChon,
    );
    final s = fakeServices(
      now: () => now,
      history: [
        e(1, nhan),
        e(2, coThe, luaChon: '25'),
        e(3, coThe, luaChon: kKhongPhaiLoaiNao),
        e(4, coThe),
        e(5, tuChoi),
      ],
    );
    await t.binding.setSurfaceSize(const Size(800, 3000));
    addTearDown(() => t.binding.setSurfaceSize(null));
    await t.pumpWidget(
      MaterialApp(
        theme: appTheme(),
        home: Scaffold(
          body: HistoryScreen(services: s, now: () => now),
        ),
      ),
    );
    await t.pumpAndSettle();
    expect(find.text('Bắp cải'), findsOneWidget);
    expect(find.text('Ổi (bạn chọn)'), findsOneWidget);
    expect(find.text('Không phải loại nào'), findsOneWidget);
    expect(find.text('Có thể là cam?'), findsOneWidget);
    expect(find.text('Chưa nhận ra'), findsOneWidget);
    expect(find.text('Có thể là'), findsNWidgets(3)); // pill
    expect(find.text('Từ chối'), findsOneWidget);
    expect(find.text('3'), findsOneWidget); // chưa nhận ra: 3, 4, 5
  });
}
