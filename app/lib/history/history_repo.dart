import 'dart:convert';
import 'dart:io';
import 'dart:isolate';
import 'dart:typed_data';

import 'package:image/image.dart' as img;

import '../classify/decision.dart';

/// Một bảng lưu dòng lịch sử. Bản thật dùng sqflite (history_db.dart); test dùng bảng trong bộ nhớ.
abstract class HistoryTable {
  Future<int> insert(Map<String, Object?> row);

  /// Mới nhất trước.
  Future<List<Map<String, Object?>>> all();
  Future<void> update(int id, Map<String, Object?> values);
  Future<void> delete(int id);
  Future<void> clear();
}

class HistoryEntry {
  const HistoryEntry({
    required this.id,
    required this.thoiGian,
    required this.anhGoc,
    required this.anhNho,
    required this.decision,
    required this.phienBanModel,
    this.luaChon,
  });
  final int id;
  final DateTime thoiGian;

  /// Đường dẫn đầy đủ tới ảnh gốc (giữ nguyên byte người dùng chọn) và ảnh thu nhỏ (JPEG).
  final File anhGoc;
  final File anhNho;
  final Decision decision;
  final String phienBanModel;

  /// Lựa chọn ở màn "Có thể là…": class_id, hoặc kKhongPhaiLoaiNao; null = chưa chọn / không ở mức đó.
  final String? luaChon;
}

/// Giá trị cột lua_chon khi người dùng bấm "Không phải loại nào".
const String kKhongPhaiLoaiNao = 'khong_phai';

/// Cạnh dài nhất của ảnh thu nhỏ (px).
const int kCanhAnhNho = 256;

/// Ảnh thu nhỏ JPEG, đã xoay theo EXIF. Trả null nếu không giải mã được.
Uint8List? makeThumbnail(Uint8List bytes) {
  final src = img.decodeImage(bytes);
  if (src == null) return null;
  final o = img.bakeOrientation(src);
  final r = o.width >= o.height
      ? img.copyResize(
          o,
          width: o.width > kCanhAnhNho ? kCanhAnhNho : o.width,
          interpolation: img.Interpolation.average,
        )
      : img.copyResize(
          o,
          height: o.height > kCanhAnhNho ? kCanhAnhNho : o.height,
          interpolation: img.Interpolation.average,
        );
  return img.encodeJpg(r, quality: 85);
}

/// "dd/MM/yyyy HH:mm" theo giờ máy.
String ngayGio(DateTime t) {
  String two(int v) => v.toString().padLeft(2, '0');
  return '${two(t.day)}/${two(t.month)}/${t.year} ${two(t.hour)}:${two(t.minute)}';
}

String _ext(String fileName) {
  final i = fileName.lastIndexOf('.');
  final e = i < 0 ? '' : fileName.substring(i + 1).toLowerCase();
  return RegExp(r'^[a-z0-9]{1,5}$').hasMatch(e) ? e : 'jpg';
}

class HistoryRepo {
  HistoryRepo(this._table, this._dir, {DateTime Function()? now}) : _now = now ?? DateTime.now;
  final HistoryTable _table;

  /// Thư mục chứa ảnh của lịch sử (trong bộ nhớ riêng của app).
  final Directory _dir;
  final DateTime Function() _now;

  /// Lưu một lần nhận diện: ảnh gốc (nguyên byte) + ảnh thu nhỏ + top-3, MSP, quyết định, phiên bản model.
  Future<HistoryEntry> add({
    required Uint8List bytes,
    required String tenTep,
    required Decision decision,
    required String phienBanModel,
  }) async {
    final t = _now();
    await _dir.create(recursive: true);
    final stem = '${t.microsecondsSinceEpoch}';
    final goc = File('${_dir.path}/${stem}_goc.${_ext(tenTep)}');
    final nho = File('${_dir.path}/${stem}_nho.jpg');
    await goc.writeAsBytes(bytes, flush: true);
    final thumb = await Isolate.run(() => makeThumbnail(bytes));
    if (thumb != null) await nho.writeAsBytes(thumb, flush: true);
    final row = <String, Object?>{
      'thoi_gian': t.toIso8601String(),
      'anh_goc': goc.uri.pathSegments.last,
      'anh_nho': nho.uri.pathSegments.last,
      'top3': jsonEncode([
        for (final c in decision.top3) {'class_id': c.classId, 'ten': c.name, 'p': c.confidence},
      ]),
      'msp': decision.msp,
      'chap_nhan': decision.accepted ? 1 : 0,
      'muc': decision.muc.name,
      'phien_ban_model': phienBanModel,
    };
    final id = await _table.insert(row);
    return _entry({...row, 'id': id});
  }

  HistoryEntry _entry(Map<String, Object?> r) => HistoryEntry(
    id: r['id'] as int,
    thoiGian: DateTime.parse(r['thoi_gian'] as String),
    anhGoc: File('${_dir.path}/${r['anh_goc']}'),
    anhNho: File('${_dir.path}/${r['anh_nho']}'),
    decision: Decision(
      [
        for (final c in (jsonDecode(r['top3'] as String) as List).cast<Map<String, dynamic>>())
          Candidate(c['class_id'] as String, c['ten'] as String, (c['p'] as num).toDouble()),
      ],
      (r['msp'] as num).toDouble(),
      mucTuChuoi(r['muc'] as String?, chapNhan: r['chap_nhan'] == 1),
    ),
    phienBanModel: r['phien_ban_model'] as String,
    luaChon: r['lua_chon'] as String?,
  );

  /// Ghi lựa chọn ở màn "Có thể là…" (class_id hoặc kKhongPhaiLoaiNao). Chọn lại thì ghi đè.
  Future<void> ghiLuaChon(int id, String luaChon) => _table.update(id, {'lua_chon': luaChon});

  Future<List<HistoryEntry>> list() async => [for (final r in await _table.all()) _entry(r)];

  /// Xóa dòng trước, rồi xóa tệp; tệp không xóa được (vd. đang mở) thì bỏ qua, không làm hỏng việc xóa.
  Future<void> delete(HistoryEntry e) async {
    await _table.delete(e.id);
    for (final f in [e.anhGoc, e.anhNho]) {
      await _tryDelete(f);
    }
  }

  Future<void> clear() async {
    await _table.clear();
    if (!await _dir.exists()) return;
    await for (final f in _dir.list()) {
      await _tryDelete(f);
    }
    await _tryDelete(_dir);
  }

  static Future<void> _tryDelete(FileSystemEntity f) async {
    try {
      if (await f.exists()) await f.delete();
    } on FileSystemException {
      // bỏ qua
    }
  }
}
