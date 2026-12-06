import 'dart:isolate';
import 'dart:typed_data';

import 'package:flutter_litert/flutter_litert.dart';

import '../core/model_config.dart';
import 'decision.dart';
import 'preprocess.dart';

/// Chạy model bằng LiteRT. Tiền xử lý và suy luận đều ở isolate riêng để không đứng giao diện.
class Classifier {
  Classifier._(this._cfg, this._interpreter, this._isolate, this._outLen);

  final ModelConfig _cfg;
  final Interpreter _interpreter;
  final IsolateInterpreter _isolate;
  final int _outLen;

  static Future<Classifier> load(ModelConfig cfg) async {
    final tep = cfg.tepMoHinh;
    if (tep == null) throw StateError('model_config.json chưa có tep_mo_hinh');
    final options = InterpreterOptions()..threads = 4;
    final it = await Interpreter.fromAsset('assets/model/$tep', options: options);
    final s = cfg.preprocess.imgSize;
    final want = cfg.preprocess.nchw ? [1, 3, s, s] : [1, s, s, 3];
    final input = it.getInputTensor(0);
    final output = it.getOutputTensor(0);
    final outWant = [1, cfg.classOrder.length];
    if (input.type != TensorType.float32 ||
        output.type != TensorType.float32 ||
        input.shape.join(',') != want.join(',') ||
        output.shape.join(',') != outWant.join(',')) {
      final msg = 'model không khớp config: vào ${input.type} ${input.shape}, ra ${output.type} ${output.shape}';
      it.close();
      throw StateError(msg);
    }
    return Classifier._(cfg, it, await IsolateInterpreter.create(address: it.address), outWant[1]);
  }

  Future<Float32List> logits(Float32List tensor) async {
    final out = Float32List(_outLen);
    await _isolate.run(tensor.buffer.asUint8List(tensor.offsetInBytes, tensor.lengthInBytes), out);
    return out;
  }

  Future<Decision> classifyBytes(Uint8List bytes) async {
    final spec = _cfg.preprocess;
    final tensor = await Isolate.run(() => preprocessBytes(bytes, spec));
    return decide(await logits(tensor), _cfg);
  }

  Future<void> close() async {
    await _isolate.close();
    _interpreter.close();
  }
}
