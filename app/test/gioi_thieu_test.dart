import 'dart:io';

import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:rau_cu_qua/screens/gioi_thieu_screen.dart';

import 'fakes.dart';

void main() {
  test('kPhienBanApp trùng versionName trong pubspec.yaml', () {
    final m = RegExp(r'^version:\s*([0-9.]+)\+', multiLine: true).firstMatch(File('pubspec.yaml').readAsStringSync());
    expect(m?.group(1), kPhienBanApp);
  });

  testWidgets('trang Giới thiệu ghi phiên bản app và model', (t) async {
    final s = fakeServices();
    await t.pumpWidget(MaterialApp(home: GioiThieuScreen(services: s)));
    await t.pumpAndSettle();
    final w = t.widget<Text>(find.byKey(const Key('phien_ban')));
    expect(w.data, contains('Ứng dụng $kPhienBanApp'));
    expect(w.data, contains('Model ${s.config.version} (v2-aug-manh-bo-sung)'));
  });
}
