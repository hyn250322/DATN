import 'dart:convert';

/// Hợp đồng model (model_config.json + labels.csv), kiểm tra như src/model_contract.py.
/// Sai thì ném lỗi; không có giá trị mặc định nào cho thông số của model.
class ModelConfigError implements Exception {
  ModelConfigError(this.errors);
  final List<String> errors;
  @override
  String toString() => 'Hợp đồng model sai: ${errors.join('; ')}';
}

class PreprocessSpec {
  const PreprocessSpec({
    required this.imgSize,
    required this.resizeShort,
    required this.mean,
    required this.std,
    required this.nchw,
    required this.exifRotate,
  });
  final int imgSize;
  final int resizeShort;
  final List<double> mean;
  final List<double> std;
  final bool nchw;
  final bool exifRotate;
}

class ModelConfig {
  ModelConfig._({
    required this.version,
    required this.trangThai,
    required this.nguonRun,
    required this.tepMoHinh,
    required this.preprocess,
    required this.temperature,
    required this.threshold,
    required this.tCao,
    required this.tThap,
    required this.classOrder,
    required this.labels,
  });

  final String version;
  final String trangThai;

  /// Tên run huấn luyện của model (nguon_run), vd. v2-aug-manh-bo-sung; null nếu config không ghi.
  final String? nguonRun;

  /// Tên tệp model trong assets/model; null khi chưa xuất model.
  final String? tepMoHinh;
  final PreprocessSpec preprocess;
  final double temperature;

  /// Ngưỡng 2 mức can_bang: chỉ để tham khảo, app không dùng để quyết định.
  final double threshold;

  /// Chế độ 3 mức (che_do_3_muc, chép từ data_meta/thresholds.json): dùng để quyết định.
  final double tCao;
  final double tThap;

  /// Chỉ số đầu ra i -> class_id.
  final List<String> classOrder;

  /// class_id -> tên hiển thị.
  final Map<String, String> labels;

  static Map<String, String> parseLabels(String csv) {
    final lines = const LineSplitter().convert(csv.replaceFirst('﻿', '')).where((l) => l.trim().isNotEmpty).toList();
    if (lines.isEmpty || lines.first != 'class_id,ten_viet') {
      throw ModelConfigError(['labels.csv: cần cột class_id,ten_viet']);
    }
    final out = <String, String>{};
    for (final l in lines.skip(1)) {
      final p = l.split(',');
      if (p.length != 2 || p[0].isEmpty || p[1].isEmpty || out.containsKey(p[0])) {
        throw ModelConfigError(['labels.csv: dòng sai "$l"']);
      }
      out[p[0]] = p[1];
    }
    return out;
  }

  factory ModelConfig.parse(String configJson, String labelsCsv) {
    final Object? root = jsonDecode(configJson);
    if (root is! Map<String, Object?>) {
      throw ModelConfigError(['model_config.json không phải object']);
    }
    final err = <String>[];

    T? need<T>(String k) {
      final v = root[k];
      if (v is T) return v;
      err.add('$k: thiếu hoặc sai kiểu');
      return null;
    }

    final version = need<String>('version');
    final trangThai = need<String>('trang_thai');
    final img = need<int>('img_size');
    final short = need<int>('resize_canh_ngan');
    final t = need<double>('nhiet_do_T');
    final exif = need<bool>('xoay_theo_exif');
    final order = need<List<dynamic>>('thu_tu_lop');
    final soLop = need<int>('so_lop');
    final nguong = need<Map<String, dynamic>>('nguong_lam_viec_tam');
    final baMuc = need<Map<String, dynamic>>('che_do_3_muc');
    final mean = need<List<dynamic>>('mean');
    final std = need<List<dynamic>>('std');

    void exact(String k, String want) {
      if (root[k] != want) err.add('$k: "${root[k]}", app chỉ hỗ trợ "$want"');
    }

    exact('crop', 'center');
    exact('noi_suy', 'bicubic');
    exact('thu_tu_kenh', 'RGB');
    exact('dau_ra', 'logits');
    exact('diem_tu_choi', 'msp');
    final layout = root['layout_dau_vao'];
    if (layout != 'NCHW' && layout != 'NHWC') err.add('layout_dau_vao: cần NCHW hoặc NHWC');
    final scale = root['thang_dau_vao'];
    if (scale is! List || scale.length != 2 || scale[0] != 0.0 || scale[1] != 1.0) {
      err.add('thang_dau_vao: cần [0.0, 1.0]');
    }
    if (img != null && short != null && (img <= 0 || short < img)) {
      err.add('cần 0 < img_size <= resize_canh_ngan');
    }
    if (t != null && t <= 0) err.add('nhiet_do_T phải > 0');
    for (final (name, v) in [('mean', mean), ('std', std)]) {
      if (v != null && (v.length != 3 || !v.every((x) => x is double && x > 0 && x < 1))) {
        err.add('$name: cần 3 số thực trong (0, 1)');
      }
    }
    final thr = nguong?['gia_tri'];
    if (thr is! double || thr <= 0 || thr >= 1) {
      err.add('nguong_lam_viec_tam.gia_tri: cần số thực trong (0, 1)');
    }
    final tCao = baMuc?['t_cao'], tThap = baMuc?['t_thap'];
    if (tCao is! double || tThap is! double || !(0 < tThap && tThap <= tCao && tCao < 1)) {
      err.add('che_do_3_muc: cần 0 < t_thap <= t_cao < 1');
    }

    final labels = parseLabels(labelsCsv);
    final ids = order == null || !order.every((x) => x is String) ? null : order.cast<String>();
    if (ids == null) {
      err.add('thu_tu_lop: class_id phải là chuỗi');
    } else {
      if (ids.length != soLop || ids.toSet().length != ids.length) {
        err.add('thu_tu_lop: không khớp so_lop');
      }
      if (ids.toSet().difference(labels.keys.toSet()).isNotEmpty || labels.length != ids.length) {
        err.add('thu_tu_lop khác labels.csv');
      }
    }
    final nguonRun = root['nguon_run'];
    if (nguonRun != null && nguonRun is! String) err.add('nguon_run: cần chuỗi');
    final tep = root['tep_mo_hinh'];
    if (tep != null && (tep is! String || tep.isEmpty || tep.contains('/') || tep.contains('\\'))) {
      err.add('tep_mo_hinh: cần tên tệp');
    }
    if (err.isNotEmpty) throw ModelConfigError(err);

    return ModelConfig._(
      version: version!,
      trangThai: trangThai!,
      nguonRun: nguonRun as String?,
      tepMoHinh: tep as String?,
      preprocess: PreprocessSpec(
        imgSize: img!,
        resizeShort: short!,
        mean: mean!.cast<double>(),
        std: std!.cast<double>(),
        nchw: layout == 'NCHW',
        exifRotate: exif!,
      ),
      temperature: t!,
      threshold: thr as double,
      tCao: tCao as double,
      tThap: tThap as double,
      classOrder: ids!,
      labels: labels,
    );
  }
}
