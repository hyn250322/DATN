// Ghi tensor Dart của danh sách ảnh để src/check_app_preprocess.py so với Python.
// Dùng: dart run tool/dump_tensors.dart <list.txt> <out.bin>
import 'dart:io';
import 'dart:typed_data';

import 'package:rau_cu_qua/classify/preprocess.dart';
import 'package:rau_cu_qua/core/model_config.dart';

void main(List<String> a) {
  final spec = ModelConfig.parse(
    File('assets/model/model_config.json').readAsStringSync(),
    File('assets/model/labels.csv').readAsStringSync(),
  ).preprocess;
  final paths = File(a[0]).readAsLinesSync().where((l) => l.isNotEmpty).toList();
  final out = File(a[1]).openSync(mode: FileMode.write);
  final sw = Stopwatch()..start();
  for (var i = 0; i < paths.length; i++) {
    final t = preprocessBytes(File(paths[i]).readAsBytesSync(), spec);
    out.writeFromSync(Uint8List.sublistView(t));
    if ((i + 1) % 50 == 0 || i + 1 == paths.length) {
      stdout.writeln('${i + 1}/${paths.length} ảnh (${sw.elapsed.inSeconds}s)');
    }
  }
  out.closeSync();
}
