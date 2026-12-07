import 'dart:convert';
import 'dart:io';
import 'dart:typed_data';

import 'package:rau_cu_qua/classify/classifier.dart';
import 'package:rau_cu_qua/classify/decision.dart';
import 'package:rau_cu_qua/collect/collect_repo.dart';
import 'package:rau_cu_qua/core/cai_dat.dart';
import 'package:rau_cu_qua/core/model_config.dart';
import 'package:rau_cu_qua/history/history_repo.dart';
import 'package:rau_cu_qua/intake/intake_repo.dart';
import 'package:rau_cu_qua/main.dart';
import 'package:rau_cu_qua/nutrition/nutrition_repo.dart';
import 'package:rau_cu_qua/ui/avatars.dart';

/// Bảng của nutrition.sqlite thật, xuất ra test/fixtures/nutrition_db.json.
final Map<String, List<Map<String, Object?>>> kDb = () {
  final j = jsonDecode(File('test/fixtures/nutrition_db.json').readAsStringSync()) as Map<String, dynamic>;
  return {
    for (final e in j.entries)
      e.key: (e.value as List).cast<Map<String, dynamic>>().map((m) => Map<String, Object?>.of(m)).toList(),
  };
}();

/// Trả lời đúng các câu SQL mà NutritionRepo dùng, trên dữ liệu thật. SQL thật chạy trên điện thoại (tool/device_check.dart).
Future<List<Map<String, Object?>>> fakeQuery(String sql, List<Object?> args) async {
  if (sql.contains('FROM lop WHERE class_id = ?')) return kDb['lop']!.where((r) => r['class_id'] == args[0]).toList();
  if (sql.contains('FROM lop')) {
    return List.of(kDb['lop']!)
      ..sort((a, b) => int.parse(a['class_id'] as String).compareTo(int.parse(b['class_id'] as String)));
  }
  if (sql.contains('FROM chat_dinh_duong WHERE class_id = ?')) {
    return kDb['chat_dinh_duong']!.where((r) => r['class_id'] == args[0]).toList();
  }
  if (sql.contains('FROM chat_dinh_duong WHERE chat = ?')) {
    return kDb['chat_dinh_duong']!.where((r) => r['chat'] == args[0] && r['gia_tri_goc'] != null).toList();
  }
  if (sql.contains('FROM khuyen_nghi_tham_chieu')) return kDb['khuyen_nghi_tham_chieu']!;
  if (sql.contains('FROM khuyen_nghi_loai_tru')) return kDb['khuyen_nghi_loai_tru']!;
  if (sql.contains('FROM chat_thong_tin WHERE ma = ?')) {
    return kDb['chat_thong_tin']!.where((r) => r['ma'] == args[0]).toList();
  }
  if (sql.contains('FROM chat ORDER BY thu_tu')) {
    return List.of(kDb['chat']!)..sort((a, b) => (a['thu_tu'] as int).compareTo(b['thu_tu'] as int));
  }
  throw UnsupportedError(sql);
}

/// fakeQuery trên dữ liệu thật đã biến đổi, để giữ test cho các trường hợp CSDL thật không còn (từ 2026-12-08 đủ 30 lớp,
/// không ô nào "chờ PDF gốc"). boLop: lớp coi như chưa có số liệu; choPdf: lớp có ghi_chu chờ PDF và tên trên trang lạ.
QueryFn queryBienDoi({Set<String> boLop = const {}, Set<String> choPdf = const {}}) => (sql, args) async {
  final rows = await fakeQuery(sql, args);
  if (sql.contains('FROM lop')) {
    return [
      for (final r in rows)
        {
          ...r,
          if (boLop.contains(r['class_id'])) ...{'co_du_lieu': 0, 'ma_so_vdd': null, 'ten_tren_trang': null},
          if (choPdf.contains(r['class_id'])) 'ten_tren_trang': 'Bạn dán đoạn trò chuyện',
        },
    ];
  }
  if (sql.contains('FROM chat_dinh_duong')) {
    return [
      for (final r in rows)
        if (!boLop.contains(r['class_id'])) {...r, if (choPdf.contains(r['class_id'])) 'ghi_chu': kGhiChuChoPdf},
    ];
  }
  return rows;
};

ModelConfig loadCfg() => ModelConfig.parse(
  File('assets/model/model_config.json').readAsStringSync(),
  File('assets/model/labels.csv').readAsStringSync(),
);

class FakeClassifier implements Classifier {
  FakeClassifier([this.result]);
  Decision? result;
  @override
  Future<Float32List> logits(Float32List tensor) async => Float32List(0);
  @override
  Future<Decision> classifyBytes(Uint8List bytes) async => result ?? (throw UnimplementedError());
  @override
  Future<void> close() async {}
}

class MemoryHistoryTable implements HistoryTable {
  final rows = <Map<String, Object?>>[];
  var _next = 1;
  @override
  Future<int> insert(Map<String, Object?> row) async {
    final id = _next++;
    rows.add({...row, 'id': id});
    return id;
  }

  @override
  Future<List<Map<String, Object?>>> all() async => rows.reversed.toList();
  @override
  Future<void> update(int id, Map<String, Object?> values) async {
    final i = rows.indexWhere((r) => r['id'] == id);
    rows[i] = {...rows[i], ...values};
  }

  @override
  Future<void> delete(int id) async => rows.removeWhere((r) => r['id'] == id);
  @override
  Future<void> clear() async => rows.clear();
}

class MemoryIntakeStore implements IntakeStore {
  final rows = <Map<String, Object?>>[];
  @override
  Future<int> insert(Map<String, Object?> row) async {
    rows.add({...row, 'id': rows.length + 1});
    return rows.length;
  }

  @override
  Future<List<Map<String, Object?>>> all() async => List.of(rows);
}

class MemoryCollectStore implements CollectStore {
  final rows = <Map<String, Object?>>[];
  final settings = <String, String>{};
  @override
  Future<int> insert(Map<String, Object?> row) async {
    rows.add({...row, 'id': rows.length + 1});
    return rows.length;
  }

  @override
  Future<void> update(int id, Map<String, Object?> values) async {
    final i = rows.indexWhere((r) => r['id'] == id);
    rows[i] = {...rows[i], ...values};
  }

  @override
  Future<List<Map<String, Object?>>> all() async => List.of(rows);
  @override
  Future<String?> getSetting(String key) async => settings[key];
  @override
  Future<void> setSetting(String key, String? value) async =>
      value == null ? settings.remove(key) : settings[key] = value;
}

/// Lịch sử trong bộ nhớ, không đụng tệp (widget test). I/O tệp thật được test ở history_test.dart.
class FakeHistory extends HistoryRepo {
  FakeHistory(this.items) : super(MemoryHistoryTable(), Directory.systemTemp);
  final List<HistoryEntry> items;
  @override
  Future<List<HistoryEntry>> list() async => List.of(items);
  @override
  Future<void> delete(HistoryEntry e) async => items.removeWhere((x) => x.id == e.id);
  @override
  Future<void> clear() async => items.clear();

  /// Lựa chọn ở màn "Có thể là…" (id lịch sử -> class_id / kKhongPhaiLoaiNao).
  final luaChon = <int, String>{};
  @override
  Future<void> ghiLuaChon(int id, String v) async => luaChon[id] = v;
}

Services fakeServices({
  List<HistoryEntry>? history,
  MemoryIntakeStore? intake,
  DateTime Function()? now,
  MemoryCollectStore? collect,
  Decision? result,
  MemoryCaiDatStore? caiDat,
  QueryFn? query,
}) => Services(
  loadCfg(),
  FakeClassifier(result),
  NutritionRepo(query ?? fakeQuery),
  FakeHistory(history ?? []),
  IntakeRepo(intake ?? MemoryIntakeStore(), now: now),
  collect == null ? null : CollectRepo(collect, Directory.systemTemp),
  AvatarIndex.rong,
  // Mặc định: đã bấm "Tôi đã hiểu" (để hộp lưu ý lần đầu không che các test khác).
  CaiDatRepo(caiDat ?? (MemoryCaiDatStore()..data[kKhoaDaHieuLuuY] = kPhienBanLuuY)),
);
