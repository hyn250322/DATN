import 'dart:convert';
import 'dart:io';
import 'dart:typed_data';

import 'package:flutter_test/flutter_test.dart';
import 'package:rau_cu_qua/classify/preprocess.dart';
import 'package:rau_cu_qua/core/model_config.dart';

/// So tensor Dart với tensor chuẩn Python (src/make_app_golden.py sinh, cùng biến đổi lúc huấn luyện).
void main() {
  final manifest = File('test/golden/manifest.json');
  final spec = ModelConfig.parse(
    File('assets/model/model_config.json').readAsStringSync(),
    File('assets/model/labels.csv').readAsStringSync(),
  ).preprocess;

  test('có dữ liệu chuẩn', () {
    expect(manifest.existsSync(), isTrue, reason: 'chạy: python ../src/make_app_golden.py');
  });
  if (!manifest.existsSync()) return;

  for (final m in (jsonDecode(manifest.readAsStringSync()) as List).cast<Map<String, dynamic>>()) {
    test('tensor ${m['ten']}', () {
      final got = preprocessBytes(File('test/golden/${m['tep']}').readAsBytesSync(), spec);
      final raw = File('test/golden/${m['ten']}.f32').readAsBytesSync();
      final want = Float32List.sublistView(Uint8List.fromList(raw));
      expect(got.length, want.length);
      var maxDiff = 0.0, sum = 0.0;
      for (var i = 0; i < got.length; i++) {
        final d = (got[i] - want[i]).abs();
        sum += d;
        if (d > maxDiff) maxDiff = d;
      }
      // ignore: avoid_print
      print(
        '${m['ten']}: lệch tb ${(sum / got.length).toStringAsExponential(3)}, lớn nhất ${maxDiff.toStringAsExponential(3)}',
      );
      if (m['lossless'] == true) {
        expect(maxDiff, 0.0, reason: 'ảnh không nén: tensor phải trùng tuyệt đối');
      } else {
        // JPEG: bộ giải mã khác libjpeg nên có lệch; test chỉ chặn sai lớn (xoay nhầm, đảo kênh),
        // đo thật ở src/check_app_preprocess.py.
        expect(sum / got.length, lessThan(0.05));
      }
    });
  }

  test('pythonRound làm tròn nửa về số chẵn', () {
    expect([pythonRound(0.5), pythonRound(1.5), pythonRound(2.5), pythonRound(2.4), pythonRound(2.6)], [0, 2, 2, 2, 3]);
  });

  test('resizedSize như torchvision', () {
    expect(resizedSize(640, 480, 256), (341, 256));
    expect(resizedSize(300, 1000, 256), (256, 853));
    expect(resizedSize(256, 256, 256), (256, 256));
  });

  test('ảnh hỏng báo ImageDecodeError', () {
    expect(() => preprocessBytes(Uint8List.fromList([1, 2, 3, 4]), spec), throwsA(isA<ImageDecodeError>()));
  });
}
