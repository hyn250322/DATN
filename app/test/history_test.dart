import 'dart:typed_data';
import 'dart:io';

import 'package:flutter_test/flutter_test.dart';
import 'package:image/image.dart' as img;
import 'package:rau_cu_qua/classify/decision.dart';
import 'package:rau_cu_qua/history/history_repo.dart';

/// Bảng trong bộ nhớ, cùng hợp đồng với SqfliteHistoryTable (SQL thật kiểm trên điện thoại: tool/device_check.dart).
class MemoryTable implements HistoryTable {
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

final png = img.encodePng(img.Image(width: 800, height: 400));
const dec = Decision(
  [Candidate('8', 'bắp cải', 0.9999), Candidate('22', 'thanh long', 1e-5), Candidate('10', 'súp lơ trắng', 1e-6)],
  0.9999,
  Muc.nhan,
);
const rej = Decision(
  [Candidate('2', 'cà rốt', 0.243), Candidate('18', 'chuối', 0.125), Candidate('20', 'xoài', 0.121)],
  0.243,
  Muc.tuChoi,
);
const coThe = Decision(
  [Candidate('19', 'cam', 0.81), Candidate('25', 'ổi', 0.1), Candidate('20', 'xoài', 0.05)],
  0.81,
  Muc.coTheLa,
);

void main() {
  late Directory tmp;
  setUp(() => tmp = Directory.systemTemp.createTempSync('lich_su_'));
  tearDown(() {
    try {
      tmp.deleteSync(recursive: true);
    } on FileSystemException {
      // Windows: tệp ảnh còn bị Image.file giữ
    }
  });

  test('ảnh thu nhỏ: cạnh dài 256, giữ tỉ lệ; ảnh hỏng -> null', () {
    final t = img.decodeJpg(makeThumbnail(png)!)!;
    expect([t.width, t.height], [256, 128]);
    expect(makeThumbnail(Uint8List.fromList([1, 2, 3])), isNull);
  });

  test('lưu, đọc lại đủ trường; mới nhất trước; giữ nguyên byte ảnh gốc và đuôi tệp', () async {
    var t = DateTime(2026, 11, 11, 16, 5);
    final r = HistoryRepo(MemoryTable(), Directory('${tmp.path}/ls'), now: () => t = t.add(const Duration(minutes: 1)));
    await r.add(bytes: png, tenTep: 'IMG_1.PNG', decision: dec, phienBanModel: '0.1.0-tam');
    await r.add(bytes: png, tenTep: 'khong_duoi', decision: rej, phienBanModel: '0.1.0-tam');
    final l = await r.list();
    expect(l.length, 2);
    expect(l.first.decision.accepted, isFalse);
    expect(l.last.anhGoc.path, endsWith('.png'));
    expect(l.first.anhGoc.path, endsWith('.jpg'));
    expect(l.last.anhGoc.readAsBytesSync(), png);
    expect(l.last.anhNho.existsSync(), isTrue);
    expect(l.last.decision.top3.map((c) => c.classId), ['8', '22', '10']);
    expect(l.last.decision.top3.first.confidence, 0.9999);
    expect(l.last.decision.msp, 0.9999);
    expect(l.last.phienBanModel, '0.1.0-tam');
    expect(ngayGio(l.last.thoiGian), '11/11/2026 16:06');
  });

  test('3 mức: lưu mức; "có thể là" ghi lựa chọn (class_id / không phải loại nào), chọn lại thì ghi đè', () async {
    final tb = MemoryTable();
    final r = HistoryRepo(tb, Directory('${tmp.path}/ls'));
    final a = await r.add(bytes: png, tenTep: 'a.jpg', decision: dec, phienBanModel: '1.0.0');
    final b = await r.add(bytes: png, tenTep: 'b.jpg', decision: coThe, phienBanModel: '1.0.0');
    final c = await r.add(bytes: png, tenTep: 'c.jpg', decision: rej, phienBanModel: '1.0.0');
    expect(tb.rows.map((x) => (x['muc'], x['chap_nhan'], x['lua_chon'])).toList(), [
      ('nhan', 1, null),
      ('coTheLa', 0, null),
      ('tuChoi', 0, null),
    ]);
    await r.ghiLuaChon(b.id, '25');
    var l = await r.list();
    expect(l.map((e) => (e.id, e.decision.muc, e.luaChon)).toList(), [
      (c.id, Muc.tuChoi, null),
      (b.id, Muc.coTheLa, '25'),
      (a.id, Muc.nhan, null),
    ]);
    await r.ghiLuaChon(b.id, kKhongPhaiLoaiNao);
    l = await r.list();
    expect(l[1].luaChon, kKhongPhaiLoaiNao);
    expect(l[1].decision.accepted, isFalse);
  });

  test('dòng lịch sử cũ (trước 1.0.0, không có cột muc): suy mức từ chap_nhan', () async {
    final tb = MemoryTable();
    final r = HistoryRepo(tb, Directory('${tmp.path}/ls'));
    await r.add(bytes: png, tenTep: 'a.jpg', decision: dec, phienBanModel: '0.1.0-tam');
    await r.add(bytes: png, tenTep: 'b.jpg', decision: rej, phienBanModel: '0.1.0-tam');
    for (final row in tb.rows) {
      row.remove('muc');
    }
    expect((await r.list()).map((e) => e.decision.muc).toList(), [Muc.tuChoi, Muc.nhan]);
  });

  test('xóa một mục xóa cả tệp ảnh; xóa hết xóa thư mục', () async {
    final r = HistoryRepo(MemoryTable(), Directory('${tmp.path}/ls'));
    final a = await r.add(bytes: png, tenTep: 'a.jpg', decision: dec, phienBanModel: 'v');
    await r.add(bytes: png, tenTep: 'b.jpg', decision: rej, phienBanModel: 'v');
    await r.delete(a);
    expect(a.anhGoc.existsSync() || a.anhNho.existsSync(), isFalse);
    expect((await r.list()).length, 1);
    await r.clear();
    expect(await r.list(), isEmpty);
    expect(Directory('${tmp.path}/ls').existsSync(), isFalse); // không có Image.file giữ tệp
  });
}
