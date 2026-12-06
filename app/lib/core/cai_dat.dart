/// Cài đặt nhỏ của app (bảng cai_dat trong app.sqlite), dùng ở cả bản release.
abstract class CaiDatStore {
  Future<String?> get(String key);
  Future<void> set(String key, String? value);
}

class MemoryCaiDatStore implements CaiDatStore {
  final Map<String, String> data = {};
  @override
  Future<String?> get(String key) async => data[key];
  @override
  Future<void> set(String key, String? value) async => value == null ? data.remove(key) : data[key] = value;
}

/// Khóa ghi nhận người dùng đã bấm "Tôi đã hiểu" ở hộp lưu ý lần đầu. Đổi nội dung lưu ý thì tăng [kPhienBanLuuY]
/// để hộp hiện lại.
const String kKhoaDaHieuLuuY = 'da_hieu_luu_y';
const String kPhienBanLuuY = '1';

class CaiDatRepo {
  CaiDatRepo(this._store);
  final CaiDatStore _store;

  Future<bool> daHieuLuuY() async => await _store.get(kKhoaDaHieuLuuY) == kPhienBanLuuY;
  Future<void> ghiDaHieuLuuY() => _store.set(kKhoaDaHieuLuuY, kPhienBanLuuY);
}
