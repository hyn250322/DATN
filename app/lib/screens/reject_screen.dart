import 'package:flutter/material.dart';
import 'package:flutter/services.dart';

import '../classify/decision.dart';
import '../main.dart';
import '../nutrition/nutrition_repo.dart';
import '../ui/theme.dart';
import '../ui/widgets.dart';
import 'routes.dart';

/// Kết quả bị từ chối (MSP < t_thap): không đưa ra kết luận, chỉ cho xem các gợi ý gần nhất.
/// anGoiY: người dùng đã bấm "Không phải loại nào" ở màn "Có thể là…" -> không lặp lại danh sách gợi ý.
class RejectScreen extends StatelessWidget {
  const RejectScreen({
    super.key,
    required this.services,
    required this.anh,
    required this.decision,
    this.lichSuId,
    this.phienBanModel,
    this.extra,
    this.onChupLai,
    this.onTimTheoTen,
    this.anGoiY = false,
  });
  final Services services;
  final Uint8List? anh;
  final Decision decision;
  final int? lichSuId;
  final String? phienBanModel;
  final Widget? extra;
  final VoidCallback? onChupLai, onTimTheoTen;
  final bool anGoiY;

  @override
  Widget build(BuildContext context) {
    final n = services.config.classOrder.length;
    final maxP = decision.top3.first.confidence;
    return AnnotatedRegion<SystemUiOverlayStyle>(
      value: SystemUiOverlayStyle.dark,
      child: Scaffold(
        body: ListView(
          padding: EdgeInsets.zero,
          children: [
            Container(
              decoration: const BoxDecoration(
                color: Mau.hongNen,
                borderRadius: BorderRadius.vertical(bottom: Radius.circular(40)),
              ),
              clipBehavior: Clip.antiAlias,
              child: Stack(
                children: [
                  const Positioned(right: -50, top: -70, child: Tron(200, Mau.vang)),
                  const Positioned(left: -50, bottom: -60, child: Tron(150, Mau.hongDam)),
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
                                icon: const Icon(Icons.arrow_back_ios_new, color: Mau.nauDam),
                                onPressed: () => Navigator.of(context).maybePop(),
                              ),
                              const Text(
                                'Kết quả nhận diện',
                                style: TextStyle(color: Mau.nauDam, fontSize: 18, fontWeight: FontWeight.w700),
                              ),
                            ],
                          ),
                          const SizedBox(height: 12),
                          Row(
                            children: [
                              const SizedBox(width: 12),
                              Transform.rotate(
                                angle: -0.04,
                                child: Container(
                                  width: 120,
                                  height: 120,
                                  decoration: BoxDecoration(
                                    color: const Color(0xFFE8CFC4),
                                    borderRadius: BorderRadius.circular(30),
                                    border: Border.all(color: Mau.trang, width: 5),
                                  ),
                                  clipBehavior: Clip.antiAlias,
                                  child: anh != null ? Image.memory(anh!, fit: BoxFit.cover) : null,
                                ),
                              ),
                              const SizedBox(width: 18),
                              const Expanded(
                                child: Column(
                                  crossAxisAlignment: CrossAxisAlignment.start,
                                  children: [
                                    Text(
                                      'Mình chưa chắc đây là gì',
                                      style: TextStyle(
                                        color: Mau.nauDam,
                                        fontSize: 25,
                                        fontWeight: FontWeight.w800,
                                        height: 1.1,
                                      ),
                                    ),
                                    SizedBox(height: 8),
                                    Pill('Độ tin cậy thấp', bg: Mau.nauDam, fg: Mau.trang),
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
                  Text(
                    'Ảnh có thể không thuộc $n loại được hỗ trợ, hoặc chưa đủ rõ. Ứng dụng không đưa ra kết quả khi '
                    'không chắc, để bạn không nhận thông tin sai.',
                    key: const Key('giai_thich_tu_choi'),
                    style: const TextStyle(fontSize: 16, color: Mau.chuPhu),
                  ),
                  if (!anGoiY) ...[
                    const SizedBox(height: 16),
                    The(
                      child: Column(
                        crossAxisAlignment: CrossAxisAlignment.start,
                        children: [
                          const Text('Gợi ý gần nhất (độ tin cậy thấp)', key: Key('goi_y_tu_choi'), style: Chu.dam),
                          for (final c in decision.top3)
                            InkWell(
                              onTap: () => moChiTiet(
                                context,
                                services,
                                c.classId,
                                anh: anh,
                                nhanTinCay: 'Gợi ý · ${phanTram(c.confidence)}',
                                lichSuId: lichSuId,
                                phienBanModel: phienBanModel,
                              ),
                              child: Padding(
                                padding: const EdgeInsets.only(top: 14),
                                child: Column(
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
                                    const SizedBox(height: 8),
                                    Thanh(
                                      tiLe: maxP <= 0 ? 0 : c.confidence,
                                      mau: Mau.doTuoi,
                                      nen: const Color(0xFFF3E4DF),
                                      cao: 12,
                                    ),
                                  ],
                                ),
                              ),
                            ),
                        ],
                      ),
                    ),
                  ],
                  const SizedBox(height: 16),
                  const The(
                    color: Mau.nhan,
                    child: Column(
                      crossAxisAlignment: CrossAxisAlignment.start,
                      children: [
                        Text('Mẹo chụp lại', style: Chu.dam),
                        SizedBox(height: 8),
                        Text('•  Đưa một loại vào giữa khung hình', style: TextStyle(fontSize: 15)),
                        Text('•  Chụp nơi đủ sáng, không ngược sáng', style: TextStyle(fontSize: 15)),
                        Text('•  Đừng để tay hoặc túi che quả', style: TextStyle(fontSize: 15)),
                      ],
                    ),
                  ),
                  if (extra != null) ...[const SizedBox(height: 16), The(child: extra!)],
                  const SizedBox(height: 24),
                  Row(
                    children: [
                      if (onChupLai != null) ...[
                        Expanded(child: NutLon('Chụp lại', onPressed: onChupLai)),
                        const SizedBox(width: 12),
                      ],
                      Expanded(
                        child: NutLon(
                          'Tìm theo tên',
                          fg: Mau.xanh,
                          vien: Mau.xanh,
                          onPressed: onTimTheoTen ?? () => Navigator.of(context).maybePop(),
                        ),
                      ),
                    ],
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
}
