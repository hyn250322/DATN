/// "Rau quả hôm nay": cộng dồn số gam người dùng tự nhập trong ngày (giờ máy). Chỉ là phép cộng, không phải lời khuyên.
abstract class IntakeStore {
  Future<int> insert(Map<String, Object?> row);

  /// Mọi dòng, cũ nhất trước.
  Future<List<Map<String, Object?>>> all();
}

class IntakeEntry {
  const IntakeEntry(this.id, this.ngay, this.thoiGian, this.classId, this.gam, this.lichSuId);
  final int id;

  /// yyyy-MM-dd theo giờ máy.
  final String ngay;
  final DateTime thoiGian;
  final String classId;
  final double gam;

  /// Mục lịch sử nhận diện đi kèm (null nếu thêm từ trang tra cứu).
  final int? lichSuId;
}

String ngayCua(DateTime t) => '${t.year}-${t.month.toString().padLeft(2, '0')}-${t.day.toString().padLeft(2, '0')}';

class IntakeRepo {
  IntakeRepo(this._store, {DateTime Function()? now}) : _now = now ?? DateTime.now;
  final IntakeStore _store;
  final DateTime Function() _now;

  Future<IntakeEntry> add({required String classId, required double gam, int? lichSuId}) async {
    if (gam <= 0 || gam.isNaN || gam.isInfinite) throw ArgumentError('số gam phải > 0');
    final t = _now();
    final row = <String, Object?>{
      'ngay': ngayCua(t),
      'thoi_gian': t.toIso8601String(),
      'class_id': classId,
      'gam': gam,
      'lich_su_id': lichSuId,
    };
    final id = await _store.insert(row);
    return _entry({...row, 'id': id});
  }

  IntakeEntry _entry(Map<String, Object?> r) => IntakeEntry(
    r['id'] as int,
    r['ngay'] as String,
    DateTime.parse(r['thoi_gian'] as String),
    r['class_id'] as String,
    (r['gam'] as num).toDouble(),
    r['lich_su_id'] as int?,
  );

  Future<List<IntakeEntry>> all() async => [for (final r in await _store.all()) _entry(r)];

  /// Tổng gam của ngày [ngay] (mặc định hôm nay), bỏ các class_id trong [boQua] (vd. khoai tây, khoai lang không tính
  /// vào mức 400 g rau và trái cây; vẫn được ghi lại).
  Future<double> tongNgay([String? ngay, Set<String> boQua = const {}]) async {
    final d = ngay ?? ngayCua(_now());
    return (await all()).where((e) => e.ngay == d && !boQua.contains(e.classId)).fold<double>(0, (s, e) => s + e.gam);
  }

  /// Tổng gam đã thêm theo từng mục lịch sử.
  Future<Map<int, double>> theoLichSu() async {
    final m = <int, double>{};
    for (final e in await all()) {
      if (e.lichSuId != null) m[e.lichSuId!] = (m[e.lichSuId!] ?? 0) + e.gam;
    }
    return m;
  }

  String homNay() => ngayCua(_now());
}
