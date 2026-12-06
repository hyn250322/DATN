import 'dart:math' as math;

import '../core/model_config.dart';

class Candidate {
  const Candidate(this.classId, this.name, this.confidence);
  final String classId;
  final String name;
  final double confidence;
}

class Decision {
  const Decision(this.top3, this.msp, this.accepted);
  final List<Candidate> top3;
  final double msp;

  /// false: hiện "không chắc chắn", vẫn cho xem top-3.
  final bool accepted;
}

/// softmax(logits / T). Trừ giá trị lớn nhất trước khi lấy mũ để không tràn số.
List<double> softmaxT(List<double> logits, double t) {
  final maxV = logits.reduce(math.max);
  final e = [for (final v in logits) math.exp((v - maxV) / t)];
  final sum = e.reduce((a, b) => a + b);
  return [for (final v in e) v / sum];
}

Decision decide(List<double> logits, ModelConfig cfg) {
  if (logits.length != cfg.classOrder.length) {
    throw ArgumentError('model trả ${logits.length} lớp, config có ${cfg.classOrder.length}');
  }
  final p = softmaxT(logits, cfg.temperature);
  final idx = List.generate(p.length, (i) => i)..sort((a, b) => p[b].compareTo(p[a]));
  final top = [for (final i in idx.take(3)) Candidate(cfg.classOrder[i], cfg.labels[cfg.classOrder[i]]!, p[i])];
  return Decision(top, p[idx.first], p[idx.first] >= cfg.threshold);
}
