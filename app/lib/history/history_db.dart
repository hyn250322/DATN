import 'dart:io';

import 'package:path/path.dart' as p;
import 'package:path_provider/path_provider.dart';
import 'package:sqflite/sqflite.dart';

import '../collect/collect_repo.dart';
import '../core/cai_dat.dart';
import '../intake/intake_repo.dart';
import 'history_repo.dart';

/// CSDL ghi được của app (khác nutrition.sqlite chỉ đọc). Tăng kAppDbVersion khi thêm bảng.
const int kAppDbVersion = 6;

Future<void> _createV1(Database db) => db.execute('''
CREATE TABLE lich_su (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  thoi_gian TEXT NOT NULL,
  anh_goc TEXT NOT NULL,
  anh_nho TEXT NOT NULL,
  top3 TEXT NOT NULL,
  msp REAL NOT NULL,
  chap_nhan INTEGER NOT NULL,
  phien_ban_model TEXT NOT NULL
)''');

/// v2: chế độ thu thập (chỉ dùng trong bản debug; bảng vẫn tạo ở mọi bản để CSDL cùng phiên bản).
Future<void> _createV2(Database db) async {
  await db.execute('''
CREATE TABLE thu_thap (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  image_id TEXT NOT NULL UNIQUE,
  tep TEXT NOT NULL,
  ten_tep_goc TEXT,
  phien_chup TEXT NOT NULL,
  thoi_gian TEXT NOT NULL,
  top3 TEXT NOT NULL,
  msp REAL NOT NULL,
  chap_nhan INTEGER NOT NULL,
  phien_ban_model TEXT NOT NULL,
  class_id TEXT,
  mo_ta_oos TEXT,
  dang_anh TEXT
)''');
  await db.execute('CREATE TABLE cai_dat (khoa TEXT PRIMARY KEY, gia_tri TEXT)');
}

/// v3: "Rau quả hôm nay" (số gam người dùng nhập, cộng theo ngày).
Future<void> _createV3(Database db) => db.execute('''
CREATE TABLE an_uong (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  ngay TEXT NOT NULL,
  thoi_gian TEXT NOT NULL,
  class_id TEXT NOT NULL,
  gam REAL NOT NULL,
  lich_su_id INTEGER
)''');

/// v4: định dạng tệp và thời gian chụp (EXIF) của ảnh thu thập.
Future<void> _createV4(Database db) async {
  await db.execute('ALTER TABLE thu_thap ADD COLUMN dinh_dang TEXT');
  await db.execute('ALTER TABLE thu_thap ADD COLUMN thoi_gian_chup TEXT');
}

/// v5: đánh dấu loại ảnh hỏng khỏi bộ thu thập (không xóa).
Future<void> _createV5(Database db) => db.execute('ALTER TABLE thu_thap ADD COLUMN loai_bo TEXT');

/// v6 (1.0.0): chế độ 3 mức. muc = nhan | coTheLa | tuChoi (dòng cũ: NULL, suy từ chap_nhan);
/// lua_chon = class_id người dùng chọn ở màn "Có thể là…", hoặc kKhongPhaiLoaiNao; NULL = chưa chọn.
Future<void> _createV6(Database db) async {
  await db.execute('ALTER TABLE lich_su ADD COLUMN muc TEXT');
  await db.execute('ALTER TABLE lich_su ADD COLUMN lua_chon TEXT');
}

Future<Database> openAppDb(String path) => openDatabase(
  path,
  version: kAppDbVersion,
  onCreate: (db, version) async {
    await _createV1(db);
    await _createV2(db);
    await _createV3(db);
    await _createV4(db);
    await _createV5(db);
    await _createV6(db);
  },
  onUpgrade: (db, oldVersion, newVersion) async {
    if (oldVersion < 2) await _createV2(db);
    if (oldVersion < 3) await _createV3(db);
    if (oldVersion < 4) await _createV4(db);
    if (oldVersion < 5) await _createV5(db);
    if (oldVersion < 6) await _createV6(db);
  },
);

class SqfliteHistoryTable implements HistoryTable {
  SqfliteHistoryTable(this._db);
  final Database _db;

  @override
  Future<int> insert(Map<String, Object?> row) => _db.insert('lich_su', row);

  @override
  Future<List<Map<String, Object?>>> all() => _db.query('lich_su', orderBy: 'id DESC');

  @override
  Future<void> update(int id, Map<String, Object?> values) =>
      _db.update('lich_su', values, where: 'id = ?', whereArgs: [id]);

  @override
  Future<void> delete(int id) => _db.delete('lich_su', where: 'id = ?', whereArgs: [id]);

  @override
  Future<void> clear() => _db.delete('lich_su');
}

class SqfliteCollectStore implements CollectStore {
  SqfliteCollectStore(this._db);
  final Database _db;

  @override
  Future<int> insert(Map<String, Object?> row) => _db.insert('thu_thap', row);

  @override
  Future<void> update(int id, Map<String, Object?> values) =>
      _db.update('thu_thap', values, where: 'id = ?', whereArgs: [id]);

  @override
  Future<List<Map<String, Object?>>> all() => _db.query('thu_thap', orderBy: 'id');

  @override
  Future<String?> getSetting(String key) async {
    final r = await _db.query('cai_dat', where: 'khoa = ?', whereArgs: [key]);
    return r.isEmpty ? null : r.first['gia_tri'] as String?;
  }

  @override
  Future<void> setSetting(String key, String? value) => value == null
      ? _db.delete('cai_dat', where: 'khoa = ?', whereArgs: [key])
      : _db.insert('cai_dat', {'khoa': key, 'gia_tri': value}, conflictAlgorithm: ConflictAlgorithm.replace);
}

class SqfliteIntakeStore implements IntakeStore {
  SqfliteIntakeStore(this._db);
  final Database _db;

  @override
  Future<int> insert(Map<String, Object?> row) => _db.insert('an_uong', row);

  @override
  Future<List<Map<String, Object?>>> all() => _db.query('an_uong', orderBy: 'id');
}

class SqfliteCaiDatStore implements CaiDatStore {
  SqfliteCaiDatStore(this._db);
  final Database _db;

  @override
  Future<String?> get(String key) async {
    final r = await _db.query('cai_dat', where: 'khoa = ?', whereArgs: [key]);
    return r.isEmpty ? null : r.first['gia_tri'] as String?;
  }

  @override
  Future<void> set(String key, String? value) => value == null
      ? _db.delete('cai_dat', where: 'khoa = ?', whereArgs: [key])
      : _db.insert('cai_dat', {'khoa': key, 'gia_tri': value}, conflictAlgorithm: ConflictAlgorithm.replace);
}

/// Bảng cai_dat của `<support>/app.sqlite` (có từ CSDL v2, ở mọi bản build).
Future<CaiDatRepo> openCaiDatRepo({String? baseDir}) async {
  final base = baseDir ?? (await getApplicationSupportDirectory()).path;
  return CaiDatRepo(SqfliteCaiDatStore(await openAppDb(p.join(base, 'app.sqlite'))));
}

Future<IntakeRepo> openIntakeRepo({String? baseDir}) async {
  final base = baseDir ?? (await getApplicationSupportDirectory()).path;
  return IntakeRepo(SqfliteIntakeStore(await openAppDb(p.join(base, 'app.sqlite'))));
}

/// CSDL ở `<support>/app.sqlite`, ảnh thu thập ở `<support>/thu_thap/`. Chỉ gọi trong bản debug.
Future<CollectRepo> openCollectRepo({String? baseDir}) async {
  final base = baseDir ?? (await getApplicationSupportDirectory()).path;
  final db = await openAppDb(p.join(base, 'app.sqlite'));
  return CollectRepo(SqfliteCollectStore(db), Directory(p.join(base, 'thu_thap')));
}

/// CSDL ở `<support>/app.sqlite`, ảnh ở `<support>/lich_su/`.
Future<HistoryRepo> openHistoryRepo({String? baseDir}) async {
  final base = baseDir ?? (await getApplicationSupportDirectory()).path;
  final db = await openAppDb(p.join(base, 'app.sqlite'));
  return HistoryRepo(SqfliteHistoryTable(db), Directory(p.join(base, 'lich_su')));
}
