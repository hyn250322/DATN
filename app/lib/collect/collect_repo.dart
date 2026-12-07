import 'dart:convert';
import 'dart:io';
import 'dart:isolate';
import 'dart:typed_data';

import 'package:image/image.dart' as img;

import '../classify/decision.dart';
import '../core/don_dep.dart';
import '../nutrition/nutrition_repo.dart';
import 'exif_gps.dart';
import 'zip_store.dart';

// Chế độ thu thập ảnh tự chụp (CHỈ bản debug). Xuất zip đúng cấu trúc src/ingest_own.py:
//   trong_pham_vi/<class_id>/<phien_chup>/<dang_anh>/<image_id>.<đuôi>
//   ngoai_pham_vi/<phien_chup>/<mo_ta_oos>/<image_id>.<đuôi>
//   thu_thap_app.csv (utf-8-sig): image_id, class_id, mo_ta_oos, dang_anh, phien_chup, thoi_gian, du_doan_top3, xac_suat,
//   tu_choi, model_version
// Không ghi ghi_chu_anh.csv để không đè tệp cùng tên trong data/own/.
const String kOos = 'oos';

/// Giá trị dang_anh như DANG_ANH trong src/own_data.py.
const Map<String, String> kDangAnh = {
  'nguyen_qua': 'Nguyên quả',
  'mui': 'Múi',
  'cat_lat': 'Cắt lát',
  'nhieu_qua': 'Nhiều quả',
  'khac': 'Khác',
};

/// Loại bắt buộc dạng nguyen_qua hoặc mui (CAN_DANG_ANH trong src/ingest_own.py), theo class_id: 27 mít, 28 sầu riêng
/// (data_meta/classes.csv). Dùng class_id để đổi tên hiển thị không làm sai quy tắc.
const Set<String> kCanDangAnh = {'27', '28'};
const int kMucTieuMoiLoai = 10;
const int kMucTieuOos = 60;

/// Lý do loại ảnh hỏng khỏi bộ thu thập. Ảnh bị loại vẫn giữ trên máy (không xóa), không vào zip, có thể bỏ loại.
/// KHÔNG dùng để bỏ ảnh chỉ vì app đoán sai: ảnh đoán sai phải ghi nhãn đúng và giữ lại.
const Map<String, String> kLyDoLoai = {
  'mo': 'Mờ / rung',
  'chup_nham': 'Chụp nhầm',
  'trung': 'Trùng ảnh trước',
  'khac': 'Khác',
};
const List<String> kCotCsv = [
  'image_id',
  'class_id',
  'mo_ta_oos',
  'dang_anh',
  'phien_chup',
  'thoi_gian',
  'du_doan_top3',
  'xac_suat',
  'tu_choi',
  'model_version',
  'dinh_dang',
  'thoi_gian_chup',
];

/// Định dạng theo byte đầu tệp (không tin đuôi tên tệp): jpeg, png, heic, webp hoặc khac.
String dinhDang(Uint8List b) {
  bool at(int o, List<int> m) =>
      b.length >= o + m.length && [for (var i = 0; i < m.length; i++) b[o + i] == m[i]].every((x) => x);
  if (at(0, [0xFF, 0xD8, 0xFF])) return 'jpeg';
  if (at(0, [0x89, 0x50, 0x4E, 0x47])) return 'png';
  if (at(0, 'RIFF'.codeUnits) && at(8, 'WEBP'.codeUnits)) return 'webp';
  if (at(4, 'ftyp'.codeUnits) && b.length >= 12) {
    final brand = String.fromCharCodes(b.sublist(8, 12));
    if (const {'heic', 'heix', 'hevc', 'hevx', 'mif1', 'msf1', 'heis'}.contains(brand)) return 'heic';
  }
  return 'khac';
}

/// EXIF DateTimeOriginal của JPEG ("YYYY:MM:DD HH:MM:SS") -> "YYYY-MM-DDTHH:MM:SS" (giờ máy ảnh, không múi giờ).
/// Không phải JPEG hoặc không có thẻ: null.
String? thoiGianChup(Uint8List b) {
  if (dinhDang(b) != 'jpeg') return null;
  final v = img.decodeJpgExif(b)?.exifIfd['DateTimeOriginal']?.toString().replaceAll('\x00', '').trim();
  final m = RegExp(r'^(\d{4}):(\d{2}):(\d{2}) (\d{2}):(\d{2}):(\d{2})').firstMatch(v ?? '');
  return m == null ? null : '${m[1]}-${m[2]}-${m[3]}T${m[4]}:${m[5]}:${m[6]}';
}

String _two(int v) => v.toString().padLeft(2, '0');

/// "Chợ A" ngày 12/11/2026 -> "2026-11-12_cho-a" (ASCII, duy nhất theo ngày + tên).
String slugPhien(String ten, DateTime t) {
  final s = boDau(ten).replaceAll(RegExp(r'[^a-z0-9]+'), '-').replaceAll(RegExp(r'^-+|-+$'), '');
  return '${t.year}-${_two(t.month)}-${_two(t.day)}_${s.isEmpty ? 'phien' : s}';
}

/// Mô tả ngoài phạm vi dùng làm tên thư mục: bỏ ký tự cấm trên Windows/Android, gộp khoảng trắng.
String tenThuMuc(String s) =>
    s.replaceAll(RegExp(r'[\\/:*?"<>|\x00-\x1F]'), ' ').trim().replaceAll(RegExp(r'\s+'), ' ');

abstract class CollectStore {
  Future<int> insert(Map<String, Object?> row);
  Future<void> update(int id, Map<String, Object?> values);

  /// Cũ nhất trước.
  Future<List<Map<String, Object?>>> all();
  Future<String?> getSetting(String key);
  Future<void> setSetting(String key, String? value);
}

class CollectItem {
  const CollectItem({
    required this.id,
    required this.imageId,
    required this.tep,
    required this.phienChup,
    required this.thoiGian,
    required this.decision,
    required this.modelVersion,
    this.classId,
    this.moTaOos = '',
    this.dangAnh,
    this.dinhDang = '',
    this.thoiGianChup,
    this.loaiBo,
  });
  final int id;
  final String imageId;
  final File tep;
  final String phienChup;
  final DateTime thoiGian;
  final Decision decision;
  final String modelVersion;
  final String? classId;
  final String moTaOos;
  final String? dangAnh;

  /// jpeg / png / heic / webp / khac (theo byte đầu tệp).
  final String dinhDang;

  /// EXIF DateTimeOriginal nếu đọc được.
  final String? thoiGianChup;

  /// Lý do loại (khóa trong kLyDoLoai); null = ảnh dùng được.
  final String? loaiBo;
  bool get biLoai => loaiBo != null;

  bool get daGhiNhan => classId != null && dangAnh != null && (classId != kOos || moTaOos.trim().isNotEmpty);
}

/// Lỗi nhãn (null = hợp lệ). labels: class_id -> tên hiển thị.
String? kiemTraNhan(String? classId, String? dangAnh, String moTa, Map<String, String> labels) {
  if (classId == null) return 'Chọn nhãn đúng.';
  if (classId != kOos && !labels.containsKey(classId)) return 'Nhãn không có trong danh sách lớp.';
  if (dangAnh == null || !kDangAnh.containsKey(dangAnh)) return 'Chọn dạng ảnh.';
  if (classId == kOos && moTa.trim().isEmpty) return 'Ảnh ngoài phạm vi cần mô tả ngắn.';
  if (kCanDangAnh.contains(classId) && dangAnh != 'nguyen_qua' && dangAnh != 'mui') {
    return '${labels[classId]}: dạng ảnh phải là nguyên quả hoặc múi.';
  }
  return null;
}

class Stats {
  Stats(this.theoLoai, this.theoPhien, this.chuaGhiNhan, this.tong, [this.daLoai = 0]);

  /// class_id (hoặc 'oos') -> số ảnh đã ghi nhãn.
  final Map<String, int> theoLoai;
  final Map<String, int> theoPhien;
  final int chuaGhiNhan;

  /// Số ảnh dùng được (không tính ảnh bị loại).
  final int tong;
  final int daLoai;
}

class CollectRepo {
  CollectRepo(this._store, this._dir, {DateTime Function()? now}) : _now = now ?? DateTime.now;
  final CollectStore _store;

  /// Thư mục ảnh thu thập (trong bộ nhớ riêng của app).
  final Directory _dir;
  final DateTime Function() _now;

  Future<String?> phienHienTai() => _store.getSetting('phien_chup');
  Future<String> batDau(String ten) async {
    final s = slugPhien(ten, _now());
    await _store.setSetting('phien_chup', s);
    return s;
  }

  Future<void> dung() => _store.setSetting('phien_chup', null);

  /// Lưu ngay mọi ảnh nhận diện trong phiên (kể cả đoán sai); không có hàm xóa.
  Future<CollectItem> add({
    required Uint8List bytes,
    required String tenTep,
    required Decision decision,
    required String modelVersion,
  }) async {
    final phien = await phienHienTai();
    if (phien == null) throw StateError('chưa bắt đầu phiên chụp');
    final t = _now();
    final imageId =
        'APP-${t.year}${_two(t.month)}${_two(t.day)}-${_two(t.hour)}${_two(t.minute)}${_two(t.second)}-'
        '${(t.microsecondsSinceEpoch % 1000000).toString().padLeft(6, '0')}';
    final i = tenTep.lastIndexOf('.');
    final e = i < 0 ? '' : tenTep.substring(i + 1).toLowerCase();
    final ext = RegExp(r'^[a-z0-9]{1,5}$').hasMatch(e) ? e : 'jpg';
    await _dir.create(recursive: true);
    final f = File('${_dir.path}/$imageId.$ext');
    await f.writeAsBytes(bytes, flush: true);
    final row = <String, Object?>{
      'image_id': imageId,
      'tep': '$imageId.$ext',
      'ten_tep_goc': tenTep,
      'phien_chup': phien,
      'thoi_gian': t.toIso8601String(),
      'top3': jsonEncode([
        for (final c in decision.top3) {'class_id': c.classId, 'ten': c.name, 'p': c.confidence},
      ]),
      'msp': decision.msp,
      'chap_nhan': decision.accepted ? 1 : 0,
      'phien_ban_model': modelVersion,
      'dinh_dang': dinhDang(bytes),
      'thoi_gian_chup': thoiGianChup(bytes),
    };
    final id = await _store.insert(row);
    return _item({...row, 'id': id});
  }

  /// Đánh dấu loại ảnh hỏng (không xóa tệp, không xóa dòng).
  Future<void> loai(CollectItem it, String lyDo) {
    if (!kLyDoLoai.containsKey(lyDo)) throw ArgumentError('lý do loại không hợp lệ: $lyDo');
    return _store.update(it.id, {'loai_bo': lyDo});
  }

  Future<void> boLoai(CollectItem it) => _store.update(it.id, {'loai_bo': null});

  Future<void> ghiNhan(CollectItem it, {required String classId, required String dangAnh, String moTa = ''}) =>
      _store.update(it.id, {'class_id': classId, 'dang_anh': dangAnh, 'mo_ta_oos': classId == kOos ? moTa.trim() : ''});

  CollectItem _item(Map<String, Object?> r) => CollectItem(
    id: r['id'] as int,
    imageId: r['image_id'] as String,
    tep: File('${_dir.path}/${r['tep']}'),
    phienChup: r['phien_chup'] as String,
    thoiGian: DateTime.parse(r['thoi_gian'] as String),
    decision: Decision(
      [
        for (final c in (jsonDecode(r['top3'] as String) as List).cast<Map<String, dynamic>>())
          Candidate(c['class_id'] as String, c['ten'] as String, (c['p'] as num).toDouble()),
      ],
      (r['msp'] as num).toDouble(),
      r['chap_nhan'] == 1 ? Muc.nhan : Muc.tuChoi, // bộ thu thập chỉ lưu chap_nhan
    ),
    modelVersion: r['phien_ban_model'] as String,
    classId: r['class_id'] as String?,
    moTaOos: (r['mo_ta_oos'] as String?) ?? '',
    dangAnh: r['dang_anh'] as String?,
    dinhDang: (r['dinh_dang'] as String?) ?? '',
    thoiGianChup: r['thoi_gian_chup'] as String?,
    loaiBo: r['loai_bo'] as String?,
  );

  static CollectItem _boSung(CollectItem it, Uint8List bytes) => CollectItem(
    id: it.id,
    imageId: it.imageId,
    tep: it.tep,
    phienChup: it.phienChup,
    thoiGian: it.thoiGian,
    decision: it.decision,
    modelVersion: it.modelVersion,
    classId: it.classId,
    moTaOos: it.moTaOos,
    dangAnh: it.dangAnh,
    dinhDang: dinhDang(bytes),
    thoiGianChup: it.thoiGianChup ?? thoiGianChup(bytes),
    loaiBo: it.loaiBo,
  );

  Future<List<CollectItem>> all() async => [for (final r in await _store.all()) _item(r)];

  static Stats thongKe(List<CollectItem> items) {
    final loai = <String, int>{};
    final phien = <String, int>{};
    final dung = items.where((x) => !x.biLoai).toList();
    for (final it in dung) {
      phien[it.phienChup] = (phien[it.phienChup] ?? 0) + 1;
      if (it.daGhiNhan) loai[it.classId!] = (loai[it.classId!] ?? 0) + 1;
    }
    return Stats(loai, phien, dung.where((x) => !x.daGhiNhan).length, dung.length, items.length - dung.length);
  }

  /// Đường dẫn trong zip (tương đối từ data/own/).
  static String duongDan(CollectItem it) {
    final ten = it.tep.uri.pathSegments.last;
    return it.classId == kOos
        ? 'ngoai_pham_vi/${it.phienChup}/${tenThuMuc(it.moTaOos)}/$ten'
        : 'trong_pham_vi/${it.classId}/${it.phienChup}/${it.dangAnh}/$ten';
  }

  static String _csvField(String s) => RegExp(r'[",\r\n]').hasMatch(s) ? '"${s.replaceAll('"', '""')}"' : s;

  static String csv(List<CollectItem> items) {
    final b = StringBuffer('\uFEFF${kCotCsv.join(',')}\r\n');
    for (final it in items) {
      final row = [
        it.imageId,
        it.classId!,
        it.moTaOos,
        it.dangAnh!,
        it.phienChup,
        it.thoiGian.toIso8601String(),
        it.decision.top3.map((c) => '${c.classId}:${c.confidence.toStringAsFixed(6)}').join('|'),
        it.decision.msp.toStringAsFixed(6),
        it.decision.accepted ? '0' : '1',
        it.modelVersion,
        it.dinhDang,
        it.thoiGianChup ?? '',
      ];
      b.write('${row.map(_csvField).join(',')}\r\n');
    }
    return b.toString();
  }

  /// Xuất toàn bộ ảnh đã thu, trừ ảnh bị loại (mỗi lần xuất là tập đầy đủ, ghi đè bản trước khi giải nén vào data/own/;
  /// zip cũ trong outDir bị xóa, chỉ giữ bản mới). Còn ảnh chưa ghi nhãn thì từ chối. GPS trong EXIF của JPEG bị xóa; ảnh khác giữ nguyên byte.
  /// Trả về (tệp zip, số ảnh, số ảnh đã xóa GPS).
  Future<(File, int, int)> export(Directory outDir) async {
    // Ảnh lưu trước CSDL v4 chưa có định dạng / thời gian chụp: tính từ chính tệp ảnh khi xuất.
    final items = [
      for (final it in (await all()).where((x) => !x.biLoai))
        if (it.dinhDang.isNotEmpty || !await it.tep.exists()) it else _boSung(it, await it.tep.readAsBytes()),
    ];
    if (items.isEmpty) throw StateError('chưa có ảnh nào');
    final chua = items.where((x) => !x.daGhiNhan).length;
    if (chua > 0) throw StateError('còn $chua ảnh chưa ghi nhãn');
    await outDir.create(recursive: true);
    final t = _now();
    final out = File(
      '${outDir.path}/thu_thap_${t.year}${_two(t.month)}${_two(t.day)}_${_two(t.hour)}${_two(t.minute)}${_two(t.second)}.zip',
    );
    final plan = [for (final it in items) (it.tep.path, duongDan(it))];
    final csvText = csv(items);
    final gps = await Isolate.run(() {
      final w = ZipWriter(out, time: t);
      var n = 0;
      for (final (src, name) in plan) {
        final (data, hadGps) = stripGps(File(src).readAsBytesSync());
        if (hadGps) n++;
        w.add(ZipEntry(name, data));
      }
      w.add(ZipEntry('thu_thap_app.csv', Uint8List.fromList(utf8.encode(csvText))));
      w.close();
      return n;
    });
    await giuZipMoiNhat(outDir, out);
    return (out, items.length, gps);
  }
}
