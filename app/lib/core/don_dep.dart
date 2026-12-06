import 'dart:io';

// Dọn bản thừa trong cache của app. Chỉ đụng tệp do image_picker_android 0.8.13 tạo (đã đọc mã nguồn):
//   chụp camera:   <cache>/<uuid><số>.jpg           (ImagePickerDelegate.createTemporaryWritableFile)
//   chọn thư viện: <cache>/<uuid>/<tên tệp gốc>      (FileUtils.getPathFromUri)
// Lịch sử và bộ thu thập đã có bản sao riêng trong files/, nên các tệp này là bản thừa sau khi xử lý xong.

final RegExp _uuid = RegExp(r'^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}');
final RegExp _tepCamera = RegExp(
  r'^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}-?\d*\.(jpg|jpeg|png|heic|heif|webp)$',
  caseSensitive: false,
);
final RegExp _thuMucChon = RegExp(r'^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$');

String _ten(FileSystemEntity e) => e.uri.pathSegments.where((s) => s.isNotEmpty).last;

bool _trong(Directory cha, String path) {
  final c = cha.absolute.path.replaceAll('\\', '/');
  final p = File(path).absolute.path.replaceAll('\\', '/');
  return p.startsWith(c.endsWith('/') ? c : '$c/');
}

/// Xóa tệp ảnh vừa chọn/chụp nếu nó là tệp tạm của image_picker trong [cache]; xóa cả thư mục uuid chứa nó nếu rỗng.
/// Tệp ở nơi khác thì không đụng. Trả về true nếu đã xóa.
Future<bool> donTepTam(String path, Directory cache) async {
  if (!_trong(cache, path)) return false;
  final f = File(path);
  final cha = f.parent;
  String chuan(Directory d) => d.absolute.path.replaceAll('\\', '/').replaceAll(RegExp(r'/+$'), '');
  final oGoc = chuan(cha) == chuan(cache);
  final hopLe = oGoc
      ? _tepCamera.hasMatch(_ten(f))
      : _thuMucChon.hasMatch(_ten(cha)) && chuan(cha.parent) == chuan(cache);
  if (!hopLe) return false;
  try {
    if (await f.exists()) await f.delete();
    if (!oGoc && await cha.exists() && await cha.list().isEmpty) await cha.delete();
    return true;
  } on FileSystemException {
    return false;
  }
}

/// Dọn tệp tạm cũ hơn [tuoi] ở gốc [cache] (do các lần trước để lại). Trả về số mục đã xóa.
Future<int> donCacheCu(Directory cache, {Duration tuoi = const Duration(hours: 1), DateTime? now}) async {
  if (!await cache.exists()) return 0;
  final moc = (now ?? DateTime.now()).subtract(tuoi);
  var n = 0;
  await for (final e in cache.list()) {
    final ten = _ten(e);
    final la = e is File ? _tepCamera.hasMatch(ten) : (e is Directory && _thuMucChon.hasMatch(ten));
    if (!la || !_uuid.hasMatch(ten)) continue;
    try {
      if ((await e.stat()).modified.isAfter(moc)) continue;
      await e.delete(recursive: true);
      n++;
    } on FileSystemException {
      // bỏ qua
    }
  }
  return n;
}

/// Giữ zip thu thập mới nhất ([giu]) trong [dir], xóa các thu_thap_*.zip khác (mỗi lần xuất đã chứa toàn bộ ảnh).
Future<int> giuZipMoiNhat(Directory dir, File giu) async {
  var n = 0;
  await for (final e in dir.list()) {
    final ten = _ten(e);
    if (e is File && ten.startsWith('thu_thap_') && ten.endsWith('.zip') && ten != _ten(giu)) {
      try {
        await e.delete();
        n++;
      } on FileSystemException {
        // bỏ qua
      }
    }
  }
  return n;
}
