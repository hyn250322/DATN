import 'dart:convert';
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

  test('MSP thấp thì từ chối, vẫn có top-3', () {
    final d = decide(logits({0: 1.0, 1: 1.0, 2: 1.0}), cfg);
    expect(d.muc, Muc.tuChoi);
    expect(d.accepted, isFalse);
    expect(d.top3.length, 3);
  });

  group('chế độ 3 mức', () {
    // Lớp 0 có logit x, 29 lớp còn lại bằng 0 thì MSP = q khi x = T * ln(29q / (1 - q)).
    List<double> at(double q) => logits({0: cfg.temperature * math.log(q * 29 / (1 - q))});

    test('ngưỡng lấy từ config (chép từ thresholds.json), không viết cứng', () {
      final m = jsonDecode(File('assets/model/model_config.json').readAsStringSync()) as Map<String, dynamic>;
      expect(cfg.tCao, m['che_do_3_muc']['t_cao']);
      expect(cfg.tThap, m['che_do_3_muc']['t_thap']);
      expect(cfg.temperature, m['nhiet_do_T']);
      expect(cfg.tThap < cfg.tCao, isTrue);
    });

    test('mucTheoNguong: bằng ngưỡng thì lên mức trên (>=)', () {
      const c = 0.99, t = 0.7;
      expect(mucTheoNguong(1.0, c, t), Muc.nhan);
      expect(mucTheoNguong(c, c, t), Muc.nhan);
      expect(mucTheoNguong(0.9899999, c, t), Muc.coTheLa);
      expect(mucTheoNguong(t, c, t), Muc.coTheLa);
      expect(mucTheoNguong(0.6999999, c, t), Muc.tuChoi);
      expect(mucTheoNguong(0.0, c, t), Muc.tuChoi);
    });

    test('sát t_cao và t_thap qua decide (softmax / T thật)', () {
      expect(decide(at(cfg.tCao), cfg).msp, closeTo(cfg.tCao, 1e-9));
      expect(decide(at(cfg.tCao + 1e-6), cfg).muc, Muc.nhan);
      expect(decide(at(cfg.tCao - 1e-6), cfg).muc, Muc.coTheLa);
      expect(decide(at(cfg.tThap + 1e-6), cfg).muc, Muc.coTheLa);
      expect(decide(at(cfg.tThap - 1e-6), cfg).muc, Muc.tuChoi);
      expect(decide(at(cfg.tCao + 1e-6), cfg).accepted, isTrue);
      expect(decide(at(cfg.tCao - 1e-6), cfg).accepted, isFalse, reason: '"có thể là" không phải kết luận');
    });

    test('ngưỡng 2 mức can_bang không còn quyết định', () {
      final q = (cfg.threshold + cfg.tCao) / 2; // trên can_bang nhưng dưới t_cao
      expect(cfg.threshold < q && q < cfg.tCao, isTrue);
      expect(decide(at(q), cfg).muc, Muc.coTheLa);
    });

    test('mucTuChuoi: tên đã lưu; dòng lịch sử cũ (NULL) suy từ chap_nhan; tên lạ cũng suy', () {
      expect(mucTuChuoi('coTheLa', chapNhan: false), Muc.coTheLa);
      expect(mucTuChuoi('nhan', chapNhan: false), Muc.nhan);
      expect(mucTuChuoi(null, chapNhan: true), Muc.nhan);
      expect(mucTuChuoi(null, chapNhan: false), Muc.tuChoi);
      expect(mucTuChuoi('xyz', chapNhan: false), Muc.tuChoi);
    });

    test('233 ảnh dev_ext: mức, top-3, MSP của Dart khớp Python (logits từ cache, src/xuat_fixture_ba_muc.py)', () {
      final f = jsonDecode(File('test/fixtures/ba_muc_dev_ext.json').readAsStringSync()) as Map<String, dynamic>;
      expect((f['T'], f['t_cao'], f['t_thap']), (cfg.temperature, cfg.tCao, cfg.tThap));
      final anh = (f['anh'] as List).cast<Map<String, dynamic>>();
      expect(anh.length, 233);
      final dem = <Muc, int>{};
      for (final a in anh) {
        final d = decide((a['logits'] as List).cast<num>().map((x) => x.toDouble()).toList(), cfg);
        expect(d.muc.name, a['muc'], reason: a['id'] as String);
        expect(d.top3.map((c) => c.classId).toList(), a['top3'], reason: a['id'] as String);
        expect(d.msp, closeTo(a['msp'] as double, 1e-12), reason: a['id'] as String);
        dem[d.muc] = (dem[d.muc] ?? 0) + 1;
      }
      expect(dem, {Muc.nhan: 76, Muc.coTheLa: 86, Muc.tuChoi: 71}); // v2 (src/xuat_fixture_ba_muc.py)
    });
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
