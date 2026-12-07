import 'dart:io';

import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:image/image.dart' as img;
import 'package:rau_cu_qua/classify/decision.dart';
import 'package:rau_cu_qua/history/history_repo.dart';
import 'package:rau_cu_qua/screens/compare_screen.dart';
import 'package:rau_cu_qua/screens/history_screen.dart';
import 'package:rau_cu_qua/screens/search_screen.dart';
import 'package:rau_cu_qua/ui/avatars.dart';
import 'package:rau_cu_qua/ui/theme.dart';
import 'package:rau_cu_qua/ui/widgets.dart';

import 'fakes.dart';

final AvatarIndex idx = AvatarIndex.parse(File('assets/avatars/index.json').readAsStringSync());

String? assetName(WidgetTester t, String classId) {
  final f = find.byKey(ValueKey('avatar_$classId'));
  if (f.evaluate().isEmpty) return null;
  return ((t.widget<Image>(f.first)).image as AssetImage).assetName;
}

Future<void> pump(WidgetTester t, Widget w, {AvatarIndex? index}) async {
  await t.binding.setSurfaceSize(const Size(800, 3000));
  addTearDown(() => t.binding.setSurfaceSize(null));
  await t.pumpWidget(
    MaterialApp(
      theme: appTheme(),
      home: Scaffold(
        body: index == null ? w : AvatarScope(index: index, child: w),
      ),
    ),
  );
  await t.pumpAndSettle();
}

void main() {
  test('index.json: đủ đúng 30 class_id của model, mỗi tệp có bản 1x, 2.0x, 3.0x (PNG, kích thước 1:2:3)', () {
    final cfg = loadCfg();
    expect(idx.classIds.toSet(), cfg.classOrder.toSet());
    for (final id in cfg.classOrder) {
      final p = idx.path(id)!;
      final name = p.split('/').last;
      final sizes = [
        for (final d in ['', '2.0x/', '3.0x/']) img.decodePng(File('assets/avatars/$d$name').readAsBytesSync())!.width,
      ];
      expect(sizes, [sizes[0], sizes[0] * 2, sizes[0] * 3], reason: name);
    }
  });

  test('parse: bỏ mục sai, báo lỗi khi class_id lặp', () {
    final a = AvatarIndex.parse(
      '[{"class_id": 1, "file": "a.png"}, {"class_id": 2}, {"class_id": 3, "file": "x/b.png"}]',
    );
    expect(a.path('1'), 'assets/avatars/a.png');
    expect(a.path('2'), isNull);
    expect(a.path('3'), isNull);
    expect(
      () => AvatarIndex.parse('[{"class_id": 1, "file": "a.png"}, {"class_id": 1, "file": "b.png"}]'),
      throwsFormatException,
    );
  });

  testWidgets('LoaiAvatar: ảnh theo class_id từ index.json; không có chỉ mục thì hiện chữ cái đầu', (t) async {
    await pump(
      t,
      const LoaiAvatar(classId: '9', ten: 'súp lơ xanh'),
      index: idx,
    );
    expect(assetName(t, '9'), idx.path('9'));
    await pump(t, const LoaiAvatar(classId: '9', ten: 'súp lơ xanh'));
    expect(assetName(t, '9'), isNull);
    expect(find.text('S'), findsOneWidget);
  });

  testWidgets('tra cứu dùng ảnh đại diện cho từng loại', (t) async {
    await pump(t, SearchScreen(services: fakeServices()), index: idx);
    for (final id in ['1', '2', '3']) {
      expect(assetName(t, id), idx.path(id), reason: 'class $id');
    }
  });

  testWidgets('lịch sử mất ảnh: mục nhận ra dùng ảnh đại diện, mục từ chối thì không', (t) async {
    HistoryEntry e(int id, Decision d) => HistoryEntry(
      id: id,
      thoiGian: DateTime(2026, 12, 5, 9),
      anhGoc: File('khong_co.jpg'),
      anhNho: File('khong_co.jpg'),
      decision: d,
      phienBanModel: 'v',
    );
    final s = fakeServices(
      now: () => DateTime(2026, 12, 5, 10),
      history: [
        e(
          2,
          const Decision(
            [Candidate('19', 'cam', 0.41), Candidate('25', 'ổi', 0.2), Candidate('20', 'xoài', 0.1)],
            0.41,
            Muc.tuChoi,
          ),
        ),
        e(
          1,
          const Decision(
            [
              Candidate('8', 'bắp cải', 0.999),
              Candidate('22', 'thanh long', 1e-4),
              Candidate('10', 'súp lơ trắng', 1e-5),
            ],
            0.999,
            Muc.nhan,
          ),
        ),
      ],
    );
    await pump(
      t,
      HistoryScreen(services: s, now: () => DateTime(2026, 12, 5, 10)),
      index: idx,
    );
    // Image.file báo lỗi (tệp không có) qua I/O thật: chờ tới khi ảnh thay thế hiện (tối đa ~10 s khi máy tải nặng).
    for (var i = 0; i < 100 && assetName(t, '8') == null; i++) {
      await t.runAsync(() => Future<void>.delayed(const Duration(milliseconds: 100)));
      await t.pump();
    }
    expect(assetName(t, '8'), idx.path('8'));
    expect(assetName(t, '19'), isNull);
  });

  testWidgets('màn mở bằng Navigator.push (So sánh) vẫn thấy ảnh đại diện khi scope đặt ở MaterialApp.builder', (
    t,
  ) async {
    final s = fakeServices();
    await t.binding.setSurfaceSize(const Size(800, 3000));
    addTearDown(() => t.binding.setSurfaceSize(null));
    await t.pumpWidget(
      MaterialApp(
        theme: appTheme(),
        builder: boAvatar(idx),
        home: Builder(
          builder: (c) => TextButton(
            onPressed: () => Navigator.of(c).push(
              MaterialPageRoute<void>(
                builder: (_) => CompareScreen(services: s, a: '29', b: '30'),
              ),
            ),
            child: const Text('mở'),
          ),
        ),
      ),
    );
    await t.tap(find.text('mở'));
    await t.pumpAndSettle();
    expect(assetName(t, '29'), idx.path('29'));
    expect(assetName(t, '30'), idx.path('30'));
  });
}
