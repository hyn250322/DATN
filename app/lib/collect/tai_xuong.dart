import 'dart:io';

import 'package:flutter/services.dart';

/// Chép tệp vào Download/DATN của điện thoại qua MediaStore (MainActivity.kt). Trả đường dẫn hiển thị, vd.
/// "Download/DATN/thu_thap_20261205_101500.zip". Lỗi (Android < 10, hết chỗ...) ném PlatformException.
typedef LuuRaNgoai = Future<String> Function(File f);

const MethodChannel _kenh = MethodChannel('com.datn.rau_cu_qua/tai_xuong');

Future<String> luuVaoDownload(File f, {String thuMuc = 'DATN'}) async {
  final r = await _kenh.invokeMethod<String>('luuVaoDownload', {
    'path': f.path,
    'ten': f.uri.pathSegments.last,
    'thuMuc': thuMuc,
  });
  return r ?? (throw PlatformException(code: 'RONG', message: 'không có kết quả'));
}
