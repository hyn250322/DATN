import 'package:flutter/material.dart';

import '../core/cai_dat.dart';
import '../core/model_config.dart';
import '../main.dart';
import '../ui/sao_nguon.dart';
import '../ui/loi_luu_y.dart';
import '../ui/theme.dart';
import '../ui/widgets.dart';

/// Nội dung "Lưu ý khi sử dụng" (chữ lấy từ ui/loi_luu_y.dart).
class NoiDungLuuY extends StatelessWidget {
  const NoiDungLuuY({super.key});
  @override
  Widget build(BuildContext context) => Column(
    crossAxisAlignment: CrossAxisAlignment.start,
    mainAxisSize: MainAxisSize.min,
    children: [
      const Text(kLuuYMoDau, style: TextStyle(fontSize: 15, height: 1.35)),
      const SizedBox(height: 10),
      for (final y in kLuuYCacY)
        Padding(
          padding: const EdgeInsets.only(bottom: 8),
          child: Row(
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              const Text('•  ', style: TextStyle(fontSize: 15, height: 1.35)),
              Expanded(child: Text(y, style: const TextStyle(fontSize: 15, height: 1.35))),
            ],
          ),
        ),
    ],
  );
}

/// Phiên bản ứng dụng; phải trùng versionName trong pubspec.yaml (test/gioi_thieu_test.dart kiểm).
const kPhienBanApp = '1.2.0';

/// Dòng phiên bản trên trang Giới thiệu: app + model (version, nguon_run trong model_config.json).
String phienBanText(ModelConfig c) =>
    'Ứng dụng $kPhienBanApp\nModel ${c.version}${c.nguonRun == null ? '' : ' (${c.nguonRun})'}: ${c.trangThai}';

/// Màn "Giới thiệu" (mở từ nút ⓘ ở trang chủ).
class GioiThieuScreen extends StatelessWidget {
  const GioiThieuScreen({super.key, required this.services});
  final Services services;
  @override
  Widget build(BuildContext context) => Scaffold(
    backgroundColor: Mau.trang,
    body: ListView(
      padding: EdgeInsets.zero,
      children: [
        DauTrang(
          title: 'Giới thiệu',
          bg: Mau.xanh,
          fg: Mau.trang,
          child: Padding(
            padding: const EdgeInsets.only(left: 12),
            child: Text(
              'Nhận diện ${services.config.classOrder.length} loại rau củ quả, chạy không cần mạng.',
              style: const TextStyle(color: Mau.trang, fontSize: 15),
            ),
          ),
        ),
        Padding(
          padding: const EdgeInsets.fromLTRB(48, 20, 48, 0),
          child: Image.asset(kLogo, key: const Key('logo_gioi_thieu'), semanticLabel: 'NutriLens'),
        ),
        const Padding(
          padding: EdgeInsets.fromLTRB(16, 18, 16, 0),
          child: The(
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                Text('Nguồn dữ liệu', key: Key('nguon_du_lieu_tieu_de'), style: Chu.dam),
                SizedBox(height: 10),
                Text(kNguonThayThe, key: Key('nguon_thay_the'), style: TextStyle(fontSize: 15, height: 1.35)),
                SizedBox(height: 6),
                Text('Các ô này có dấu *; chạm vào để xem nguồn.', style: TextStyle(fontSize: 13, color: Mau.chuPhu)),
              ],
            ),
          ),
        ),
        Padding(
          padding: const EdgeInsets.fromLTRB(16, 18, 16, 0),
          child: The(
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                const Text('Phiên bản', key: Key('phien_ban_tieu_de'), style: Chu.dam),
                const SizedBox(height: 10),
                Text(
                  phienBanText(services.config),
                  key: const Key('phien_ban'),
                  style: const TextStyle(fontSize: 15, height: 1.35),
                ),
              ],
            ),
          ),
        ),
        const Padding(
          padding: EdgeInsets.fromLTRB(16, 18, 16, 32),
          child: The(
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                Text(kLuuYTieuDe, key: Key('luu_y_tieu_de'), style: Chu.dam),
                SizedBox(height: 10),
                NoiDungLuuY(),
              ],
            ),
          ),
        ),
      ],
    ),
  );
}

/// Hiện hộp lưu ý một lần (lần mở app đầu tiên); bấm "Tôi đã hiểu" thì ghi vào bảng cai_dat.
Future<void> hienLuuYLanDau(BuildContext context, CaiDatRepo caiDat) async {
  if (await caiDat.daHieuLuuY() || !context.mounted) return;
  await showDialog<void>(
    context: context,
    barrierDismissible: false,
    builder: (ctx) => PopScope(
      canPop: false,
      child: AlertDialog(
        title: const Text(kLuuYTieuDe),
        content: const SingleChildScrollView(child: NoiDungLuuY()),
        actions: [
          FilledButton(
            key: const Key('nut_da_hieu'),
            onPressed: () async {
              await caiDat.ghiDaHieuLuuY();
              if (ctx.mounted) Navigator.of(ctx).pop();
            },
            child: const Text(kNutDaHieu),
          ),
        ],
      ),
    ),
  );
}
