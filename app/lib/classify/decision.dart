import 'dart:math' as math;

import '../core/model_config.dart';

class Candidate {
  const Candidate(this.classId, this.name, this.confidence);
  final String classId;
  final String name;
  final double confidence;
}

/// Chế độ 3 mức (docs/freeze.md mục 3): msp >= t_cao -> nhận; t_thap <= msp < t_cao -> "có thể là" (top-3);
/// msp < t_thap -> từ chối. Tên enum được lưu nguyên văn vào lịch sử (cột muc).
enum Muc { nhan, coTheLa, tuChoi }

Muc mucTheoNguong(double msp, double tCao, double tThap) =>
    msp >= tCao ? Muc.nhan : (msp >= tThap ? Muc.coTheLa : Muc.tuChoi);

/// Đọc tên mức đã lưu; null (dòng lịch sử cũ trước 1.0.0) -> suy từ chap_nhan.
Muc mucTuChuoi(String? s, {required bool chapNhan}) =>
    Muc.values.where((m) => m.name == s).firstOrNull ?? (chapNhan ? Muc.nhan : Muc.tuChoi);

class Decision {
  const Decision(this.top3, this.msp, this.muc);
  final List<Candidate> top3;
  final double msp;
  final Muc muc;

  /// Chỉ mức "nhận" mới đưa ra kết luận top-1.
  bool get accepted => muc == Muc.nhan;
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
  return Decision(top, p[idx.first], mucTheoNguong(p[idx.first], cfg.tCao, cfg.tThap));
}
