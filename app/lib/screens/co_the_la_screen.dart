import 'package:flutter/material.dart';
import 'package:flutter/services.dart';

import '../classify/decision.dart';
import '../history/history_repo.dart';
import '../main.dart';
import '../nutrition/nutrition_repo.dart';
import '../ui/theme.dart';
import '../ui/widgets.dart';
import 'reject_screen.dart';
import 'routes.dart';

/// Mức "có thể là" (t_thap <= MSP < t_cao): không kết luận, cho người dùng chọn một trong top-3 rồi mở trang dinh dưỡng,
/// hoặc bấm "Không phải loại nào" (chuyển sang màn từ chối). Lựa chọn được ghi vào lịch sử (cột lua_chon).
class CoTheLaScreen extends StatelessWidget {
  const CoTheLaScreen({
    super.key,
    required this.services,
    required this.anh,
    required this.decision,
    this.lichSuId,
    this.phienBanModel,
    this.extra,
    this.onChupLai,
    this.onTimTheoTen,
  });
  final Services services;
  final Uint8List? anh;
  final Decision decision;
  final int? lichSuId;
  final String? phienBanModel;
  final Widget? extra;
  final VoidCallback? onChupLai, onTimTheoTen;

  Future<void> _ghi(BuildContext context, String luaChon) async {
    final id = lichSuId;
    if (id == null) return;
    try {
      await services.history.ghiLuaChon(id, luaChon);
      services.baoThayDoi();
    } on Exception catch (e) {
      if (context.mounted) {
        ScaffoldMessenger.maybeOf(context)?.showSnackBar(SnackBar(content: Text('Không lưu được lựa chọn: $e')));
      }
    }
  }

  Future<void> _chon(BuildContext context, Candidate c) async {
    await _ghi(context, c.classId);
    if (!context.mounted) return;
    await moChiTiet(
      context,
      services,
      c.classId,
      anh: anh,
      nhanTinCay: 'Bạn chọn · ${phanTram(c.confidence)}',
      lichSuId: lichSuId,
      phienBanModel: phienBanModel,
    );
  }

  Future<void> _khongPhai(BuildContext context) async {
    await _ghi(context, kKhongPhaiLoaiNao);
    if (!context.mounted) return;
    await Navigator.of(context).pushReplacement(
      MaterialPageRoute<void>(
        builder: (_) => RejectScreen(
          services: services,
          anh: anh,
          decision: decision,
          lichSuId: lichSuId,
          phienBanModel: phienBanModel,
          extra: extra,
          onChupLai: onChupLai,
          onTimTheoTen: onTimTheoTen,
          anGoiY: true,
        ),
      ),
    );
  }

  @override
  Widget build(BuildContext context) => AnnotatedRegion<SystemUiOverlayStyle>(
    value: SystemUiOverlayStyle.dark,
    child: Scaffold(
      body: ListView(
        padding: EdgeInsets.zero,
        children: [
          Container(
            decoration: const BoxDecoration(
              color: Mau.nhan,
              borderRadius: BorderRadius.vertical(bottom: Radius.circular(40)),
            ),
            clipBehavior: Clip.antiAlias,
            child: Stack(
              children: [
                const Positioned(right: -50, top: -70, child: Tron(200, Mau.vang)),
                SafeArea(
                  bottom: false,
                  child: Padding(
                    padding: const EdgeInsets.fromLTRB(8, 4, 20, 28),
                    child: Column(
                      crossAxisAlignment: CrossAxisAlignment.start,
                      children: [
                        Row(
                          children: [
                            IconButton(
                              tooltip: 'Quay lại',
                              icon: const Icon(Icons.arrow_back_ios_new, color: Mau.chu),
                              onPressed: () => Navigator.of(context).maybePop(),
                            ),
                            const Text(
                              'Kết quả nhận diện',
                              style: TextStyle(color: Mau.chu, fontSize: 18, fontWeight: FontWeight.w700),
                            ),
                          ],
                        ),
                        const SizedBox(height: 12),
                        Row(
                          children: [
                            const SizedBox(width: 12),
                            Container(
                              width: 120,
                              height: 120,
                              decoration: BoxDecoration(
                                color: const Color(0xFFD3DDCD),
                                borderRadius: BorderRadius.circular(30),
                                border: Border.all(color: Mau.trang, width: 5),
                              ),
                              clipBehavior: Clip.antiAlias,
                              child: anh != null ? Image.memory(anh!, fit: BoxFit.cover) : null,
                            ),
                            const SizedBox(width: 18),
                            const Expanded(
                              child: Column(
                                crossAxisAlignment: CrossAxisAlignment.start,
                                children: [
                                  Text(
                                    'Có thể là…',
                                    key: Key('tieu_de_co_the_la'),
                                    style: TextStyle(
                                      color: Mau.chu,
                                      fontSize: 25,
                                      fontWeight: FontWeight.w800,
                                      height: 1.1,
                                    ),
                                  ),
                                  SizedBox(height: 8),
                                  Pill('Chưa chắc chắn', bg: Mau.chu, fg: Mau.trang),
                                ],
                              ),
                            ),
                          ],
                        ),
                      ],
                    ),
                  ),
                ),
              ],
            ),
          ),
          Padding(
            padding: const EdgeInsets.fromLTRB(16, 18, 16, 32),
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.stretch,
              children: [
                const Text(
                  'Ứng dụng chưa đủ chắc để kết luận. Nếu một trong các loại dưới đây đúng, chạm vào để xem thông tin '
                  'dinh dưỡng.',
                  key: Key('giai_thich_co_the_la'),
                  style: TextStyle(fontSize: 16, color: Mau.chuPhu),
                ),
                const SizedBox(height: 16),
                The(
                  child: Column(
                    crossAxisAlignment: CrossAxisAlignment.start,
                    children: [
                      for (final c in decision.top3)
                        InkWell(
                          key: ValueKey('chon_${c.classId}'),
                          borderRadius: BorderRadius.circular(16),
                          onTap: () => _chon(context, c),
                          child: Padding(
                            padding: const EdgeInsets.symmetric(vertical: 8),
                            child: Row(
                              children: [
                                LoaiAvatar(classId: c.classId, ten: c.name, size: 48),
                                const SizedBox(width: 12),
                                Expanded(
                                  child: Column(
                                    crossAxisAlignment: CrossAxisAlignment.start,
                                    children: [
                                      Row(
                                        children: [
                                          Expanded(
                                            child: Text(
                                              hoaDau(c.name),
                                              style: const TextStyle(fontSize: 18, fontWeight: FontWeight.w700),
                                            ),
                                          ),
                                          Text(phanTram(c.confidence), style: Chu.phu.copyWith(fontSize: 16)),
                                        ],
                                      ),
                                      const SizedBox(height: 6),
                                      Thanh(tiLe: c.confidence, mau: Mau.xanh, nen: const Color(0xFFE6EDE1), cao: 10),
                                    ],
                                  ),
                                ),
                                const Icon(Icons.chevron_right, color: Mau.chuPhu),
                              ],
                            ),
                          ),
                        ),
                    ],
                  ),
                ),
                if (extra != null) ...[const SizedBox(height: 16), The(child: extra!)],
                const SizedBox(height: 24),
                NutLon(
                  'Không phải loại nào',
                  key: const Key('khong_phai_loai_nao'),
                  fg: Mau.xanh,
                  vien: Mau.xanh,
                  onPressed: () => _khongPhai(context),
                ),
                const SizedBox(height: 16),
                Text(
                  phienBanModel != null
                      ? 'Kết quả đã lưu, từ model $phienBanModel.'
                      : 'Model ${services.config.version}: ${services.config.trangThai}.',
                  style: Chu.nho,
                  textAlign: TextAlign.center,
                ),
              ],
            ),
          ),
        ],
      ),
    ),
  );
}
