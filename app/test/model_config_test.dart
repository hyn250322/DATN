import 'dart:convert';
import 'dart:io';

import 'package:flutter_test/flutter_test.dart';
import 'package:rau_cu_qua/core/model_config.dart';

void main() {
  final raw = File('assets/model/model_config.json').readAsStringSync();
  final labels = File('assets/model/labels.csv').readAsStringSync();

  String mutated(void Function(Map<String, dynamic>) f) {
    final m = jsonDecode(raw) as Map<String, dynamic>;
    f(m);
    return jsonEncode(m);
  }

  test('config thật đọc được, đúng thông số', () {
    final c = ModelConfig.parse(raw, labels);
    final m = jsonDecode(raw) as Map<String, dynamic>;
    expect(c.temperature, m['nhiet_do_T']);
    expect(c.threshold, m['nguong_lam_viec_tam']['gia_tri']);
    expect(c.tCao, m['che_do_3_muc']['t_cao']);
    expect(c.tThap, m['che_do_3_muc']['t_thap']);
    expect(c.version, '3.0.0');
    expect(c.nguonRun, 'v3-aug-manh-bo-sung');
    expect(c.tepMoHinh, 'v3-aug-manh-bo-sung_fp32.tflite');
    expect(c.classOrder, m['thu_tu_lop']);
    expect(c.labels.length, 30);
    expect(c.labels['1'], 'cà chua');
    expect(c.preprocess.imgSize, m['img_size']);
    expect(c.preprocess.nchw, m['layout_dau_vao'] == 'NCHW');
  });

  final bad = <String, void Function(Map<String, dynamic>)>{
    'thiếu T': (m) => m.remove('nhiet_do_T'),
    'T âm': (m) => m['nhiet_do_T'] = -1.0,
    'thiếu ngưỡng': (m) => m['nguong_lam_viec_tam'] = <String, dynamic>{},
    'ngưỡng ngoài (0,1)': (m) => m['nguong_lam_viec_tam']['gia_tri'] = 1.5,
    'nội suy khác': (m) => m['noi_suy'] = 'bilinear',
    'đầu ra đã softmax': (m) => m['dau_ra'] = 'softmax',
    'layout lạ': (m) => m['layout_dau_vao'] = 'CHW',
    'mean thiếu': (m) => m['mean'] = [0.5],
    'class_id trùng': (m) => m['thu_tu_lop'][1] = '1',
    'class_id lạ': (m) => m['thu_tu_lop'][0] = '99',
    'so_lop sai': (m) => m['so_lop'] = 29,
    'tệp có đường dẫn': (m) => m['tep_mo_hinh'] = '../x.tflite',
    'thiếu che_do_3_muc': (m) => m.remove('che_do_3_muc'),
    't_thap > t_cao': (m) => m['che_do_3_muc']['t_thap'] = 0.999,
    't_cao = 1': (m) => m['che_do_3_muc']['t_cao'] = 1.0,
    't_thap thiếu': (m) => (m['che_do_3_muc'] as Map).remove('t_thap'),
  };
  bad.forEach((name, f) {
    test('từ chối: $name', () {
      expect(() => ModelConfig.parse(mutated(f), labels), throwsA(isA<ModelConfigError>()));
    });
  });

  test('labels.csv sai cột hoặc trùng id bị từ chối', () {
    expect(() => ModelConfig.parseLabels('id,ten\n1,a\n'), throwsA(isA<ModelConfigError>()));
    expect(() => ModelConfig.parseLabels('class_id,ten_viet\n1,a\n1,b\n'), throwsA(isA<ModelConfigError>()));
  });
}
