import 'dart:io';
import 'dart:math' as math;

import 'package:flutter_test/flutter_test.dart';
import 'package:rau_cu_qua/ui/widgets.dart';
import 'package:rau_cu_qua/classify/decision.dart';
import 'package:rau_cu_qua/core/model_config.dart';

void main() {
  final cfg = ModelConfig.parse(
    File('assets/model/model_config.json').readAsStringSync(),
    File('assets/model/labels.csv').readAsStringSync(),
  );
  List<double> logits(Map<int, double> m) => List.generate(30, (i) => m[i] ?? 0.0);

  test('softmaxT khớp công thức và có tổng 1', () {
    final p = softmaxT([1.0, 2.0, 3.0], 2.0);
    final e = [math.exp(.5), math.exp(1.0), math.exp(1.5)];
    final s = e[0] + e[1] + e[2];
    for (var i = 0; i < 3; i++) {
      expect(p[i], closeTo(e[i] / s, 1e-12));
    }
  });

  test('logit rất lớn không thành NaN', () {
    expect(softmaxT([1000.0, 999.0], 1.0).every((x) => x.isFinite), isTrue);
  });

  test('chỉ số đầu ra ánh xạ qua thu_tu_lop, top-3 giảm dần', () {
    final d = decide(logits({4: 30.0, 2: 10.0, 0: 9.0}), cfg);
    expect(d.top3.map((c) => c.classId), [cfg.classOrder[4], cfg.classOrder[2], cfg.classOrder[0]]);
    expect(d.top3.first.name, cfg.labels[cfg.classOrder[4]]);
    expect(d.accepted, isTrue);
  });

  test('MSP dưới ngưỡng thì từ chối, vẫn có top-3', () {
    final d = decide(logits({0: 1.0, 1: 1.0, 2: 1.0}), cfg);
    expect(d.accepted, isFalse);
    expect(d.top3.length, 3);
  });

  test('sát ngưỡng: trên được chấp nhận, dưới bị từ chối', () {
    // Lớp 0 có logit x, 29 lớp còn lại bằng 0 thì MSP = q khi x = T * ln(29q / (1 - q)).
    List<double> at(double q) => logits({0: cfg.temperature * math.log(q * 29 / (1 - q))});

    expect(decide(at(cfg.threshold), cfg).msp, closeTo(cfg.threshold, 1e-9));
    expect(decide(at(cfg.threshold + 1e-6), cfg).accepted, isTrue);
    expect(decide(at(cfg.threshold - 1e-6), cfg).accepted, isFalse);
  });

  test('sai số lớp thì báo lỗi', () {
    expect(() => decide([1.0, 2.0], cfg), throwsArgumentError);
  });

  test('phanTram: số nguyên, không làm tròn lên 100% khi chưa bằng 1', () {
    expect(phanTram(0.243), '24%');
    expect(phanTram(0.99990), '> 99%');
    expect(phanTram(1.0), '100%');
    expect(phanTram(0.0), '0%');
    expect(so1(37.5), '37,5');
    expect(so1(36.0), '36');
  });
}
