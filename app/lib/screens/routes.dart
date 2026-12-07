import 'dart:typed_data';

import 'package:flutter/material.dart';

import '../classify/decision.dart';
import '../main.dart';
import '../ui/widgets.dart';
import 'chat_screen.dart';
import 'co_the_la_screen.dart';
import 'compare_screen.dart';
import 'detail_screen.dart';
import 'ranking_screen.dart';
import 'reject_screen.dart';

/// Mở thẻ một loại (từ nhận diện, tra cứu, xếp hạng, gợi ý).
Future<void> moChiTiet(
  BuildContext context,
  Services s,
  String classId, {
  Uint8List? anh,
  String? nhanTinCay,
  List<Candidate> goiYKhac = const [],
  int? lichSuId,
  String? phienBanModel,
  Widget? extra,
}) => Navigator.of(context).push(
  MaterialPageRoute<void>(
    builder: (_) => DetailScreen(
      services: s,
      classId: classId,
      anh: anh,
      nhanTinCay: nhanTinCay,
      goiYKhac: goiYKhac,
      lichSuId: lichSuId,
      phienBanModel: phienBanModel,
      extra: extra,
    ),
  ),
);

/// Mở kết quả nhận diện theo chế độ 3 mức: nhận -> thẻ loại top-1; có thể là -> màn chọn trong top-3;
/// từ chối -> màn "chưa chắc".
Future<void> moKetQua(
  BuildContext context,
  Services s,
  Uint8List? anh,
  Decision d, {
  int? lichSuId,
  String? phienBanModel,
  Widget? extra,
  VoidCallback? onChupLai,
  VoidCallback? onTimTheoTen,
}) {
  if (d.accepted) {
    return moChiTiet(
      context,
      s,
      d.top3.first.classId,
      anh: anh,
      nhanTinCay: 'Tin cậy ${phanTram(d.top3.first.confidence)}',
      goiYKhac: d.top3.skip(1).toList(),
      lichSuId: lichSuId,
      phienBanModel: phienBanModel,
      extra: extra,
    );
  }
  if (d.muc == Muc.coTheLa) {
    return Navigator.of(context).push(
      MaterialPageRoute<void>(
        builder: (_) => CoTheLaScreen(
          services: s,
          anh: anh,
          decision: d,
          lichSuId: lichSuId,
          phienBanModel: phienBanModel,
          extra: extra,
          onChupLai: onChupLai,
          onTimTheoTen: onTimTheoTen,
        ),
      ),
    );
  }
  return Navigator.of(context).push(
    MaterialPageRoute<void>(
      builder: (_) => RejectScreen(
        services: s,
        anh: anh,
        decision: d,
        lichSuId: lichSuId,
        phienBanModel: phienBanModel,
        extra: extra,
        onChupLai: onChupLai,
        onTimTheoTen: onTimTheoTen,
      ),
    ),
  );
}

/// Trang chi tiết một chất dinh dưỡng (mở từ thẻ dinh dưỡng, Xếp hạng, So sánh).
Future<void> moChat(BuildContext context, Services s, String ma) => Navigator.of(context).push(
  MaterialPageRoute<void>(
    builder: (_) => ChatScreen(services: s, ma: ma),
  ),
);

/// Màn Xếp hạng đặt sẵn một chất ("Xem tất cả" ở trang chi tiết chất).
Future<void> moXepHang(BuildContext context, Services s, String ma) => Navigator.of(context).push(
  MaterialPageRoute<void>(
    builder: (_) => Scaffold(
      appBar: AppBar(title: const Text('Xếp hạng')),
      body: RankingScreen(services: s, chatBanDau: ma),
    ),
  ),
);

Future<void> moSoSanh(BuildContext context, Services s, {String? a, String? b}) => Navigator.of(context).push(
  MaterialPageRoute<void>(
    builder: (_) => CompareScreen(services: s, a: a, b: b),
  ),
);
