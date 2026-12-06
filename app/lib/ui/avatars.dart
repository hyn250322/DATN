import 'dart:convert';

import 'package:flutter/widgets.dart';

/// Ảnh đại diện từng loại: `assets/avatars/index.json` ánh xạ class_id -> tên tệp PNG (bản 1x; bản 2.0x/, 3.0x/ cùng tên,
/// Flutter tự chọn theo mật độ màn hình). Không viết cứng tên tệp: thay ảnh = thay tệp, đổi tên = sửa index.json.
class AvatarIndex {
  const AvatarIndex(this._paths);
  final Map<String, String> _paths;

  static const String thuMuc = 'assets/avatars';
  static const AvatarIndex rong = AvatarIndex({});

  /// Đường dẫn asset của class_id; null nếu chưa có ảnh (giao diện quay về chữ cái đầu).
  String? path(String classId) => _paths[classId];
  int get length => _paths.length;
  Iterable<String> get classIds => _paths.keys;

  /// Bỏ mục sai (thiếu class_id/file, tên tệp có thư mục); trùng class_id thì báo lỗi.
  factory AvatarIndex.parse(String json) {
    final root = jsonDecode(json);
    if (root is! List) throw const FormatException('index.json: cần một danh sách');
    final out = <String, String>{};
    for (final e in root) {
      if (e is! Map) continue;
      final id = e['class_id'], file = e['file'];
      if (id == null || file is! String || file.isEmpty || file.contains('/') || file.contains('\\')) continue;
      final key = '$id';
      if (out.containsKey(key)) throw FormatException('index.json: class_id $key lặp');
      out[key] = '$thuMuc/$file';
    }
    return AvatarIndex(out);
  }

  /// Đọc từ assets; lỗi thì trả chỉ mục rỗng (app vẫn chạy, hiện chữ cái đầu).
  static Future<AvatarIndex> load(AssetBundle bundle) async {
    try {
      return AvatarIndex.parse(await bundle.loadString('$thuMuc/index.json'));
    } on Object catch (e) {
      debugPrint('Không đọc được $thuMuc/index.json: $e');
      return rong;
    }
  }
}

/// Dùng cho MaterialApp.builder: bọc cả Navigator, nên màn mở bằng Navigator.push cũng thấy chỉ mục.
TransitionBuilder boAvatar(AvatarIndex index) =>
    (context, child) => AvatarScope(index: index, child: child ?? const SizedBox.shrink());

/// Đưa chỉ mục ảnh đại diện xuống cây widget.
class AvatarScope extends InheritedWidget {
  const AvatarScope({super.key, required this.index, required super.child});
  final AvatarIndex index;

  static AvatarIndex of(BuildContext context) =>
      context.dependOnInheritedWidgetOfExactType<AvatarScope>()?.index ?? AvatarIndex.rong;

  @override
  bool updateShouldNotify(AvatarScope oldWidget) => !identical(index, oldWidget.index);
}
