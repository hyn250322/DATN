import 'package:flutter/foundation.dart';
import 'package:flutter/material.dart';

import '../main.dart';
import '../nutrition/nutrition_repo.dart';
import '../ui/theme.dart';
import '../ui/widgets.dart';
import 'gioi_thieu_screen.dart';
import 'routes.dart';

class HomeScreen extends StatefulWidget {
  const HomeScreen({
    super.key,
    required this.services,
    required this.onChup,
    required this.onThuVien,
    required this.onTim,
    required this.onXepHang,
    this.onThuThap,
  });
  final Services services;
  final VoidCallback onChup, onThuVien, onTim, onXepHang;

  /// Chỉ bản debug.
  final VoidCallback? onThuThap;
  @override
  State<HomeScreen> createState() => _HomeScreenState();
}

class _HomeScreenState extends State<HomeScreen> {
  double? _gam;
  Recommendation? _rec;
  String? _phien;

  Services get s => widget.services;

  @override
  void initState() {
    super.initState();
    s.thayDoi.addListener(_load);
    _load();
  }

  @override
  void dispose() {
    s.thayDoi.removeListener(_load);
    super.dispose();
  }

  Future<void> _load() async {
    final recs = await s.nutrition.recommendations();
    final g = await s.intake.tongNgay(null, recs.isEmpty ? const {} : recs.first.loaiTru.keys.toSet());
    final phien = kDebugMode ? await s.collect?.phienHienTai() : null;
    if (mounted) {
      setState(() {
        _gam = g;
        _rec = recs.isEmpty ? null : recs.first;
        _phien = phien;
      });
    }
  }

  Widget _hero() => Container(
    decoration: const BoxDecoration(
      color: Mau.xanh,
      borderRadius: BorderRadius.vertical(bottom: Radius.circular(40)),
    ),
    clipBehavior: Clip.antiAlias,
    child: Stack(
      children: [
        const Positioned(right: -95, top: -85, child: Tron(210, Mau.nhan)),
        const Positioned(right: 18, top: 28, child: Tron(60, Mau.ca)),
        const Positioned(right: 70, top: 104, child: Tron(34, Mau.vang)),
        SafeArea(
          bottom: false,
          child: Padding(
            padding: const EdgeInsets.fromLTRB(20, 16, 20, 24),
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                Row(
                  children: [
                    Pill(
                      'Không cần mạng · ${s.config.classOrder.length} loại',
                      bg: Mau.xanhVua,
                      fg: Mau.trang,
                      fontSize: 12,
                    ),
                    const Spacer(),
                    IconButton(
                      key: const Key('nut_gioi_thieu'),
                      tooltip: 'Giới thiệu',
                      icon: const Icon(Icons.info_outline, color: Mau.trang),
                      onPressed: () =>
                          Navigator.of(context)
                              .push(MaterialPageRoute<void>(builder: (_) => GioiThieuScreen(services: s))),
                    ),
                  ],
                ),
                const SizedBox(height: 16),
                const SizedBox(
                  width: 215,
                  child: Text(
                    'Chụp một tấm, biết ngay dinh dưỡng',
                    style: TextStyle(color: Mau.trang, fontSize: 28, fontWeight: FontWeight.w800, height: 1.15),
                  ),
                ),
                const SizedBox(height: 20),
                Row(
                  children: [
                    Expanded(
                      flex: 1,
                      child: NutLon(
                        'Chụp ảnh',
                        icon: Icons.photo_camera_outlined,
                        bg: Mau.nhan,
                        fg: Mau.chu,
                        onPressed: widget.onChup,
                      ),
                    ),
                    // Đang thu thập (chỉ bản debug): chỉ cho chụp bằng camera để thời gian lưu gần thời gian chụp.
                    if (!(kDebugMode && _phien != null)) ...[
                      const SizedBox(width: 12),
                      Expanded(
                        flex: 1,
                        child: NutLon(
                          'Thư viện',
                          icon: Icons.photo_outlined,
                          fg: Mau.trang,
                          vien: Mau.trang,
                          onPressed: widget.onThuVien,
                        ),
                      ),
                    ],
                  ],
                ),
                if (kDebugMode && _phien != null)
                  const Padding(
                    padding: EdgeInsets.only(top: 10),
                    child: Text(
                      'Đang thu thập: chỉ chụp bằng camera.',
                      key: Key('chi_camera'),
                      style: TextStyle(color: Mau.nhan, fontWeight: FontWeight.w600),
                    ),
                  ),
              ],
            ),
          ),
        ),
      ],
    ),
  );

  Widget _tracker() {
    final g = _gam ?? 0;
    final r = _rec;
    final tl = r == null ? 0.0 : r.tiLe(g);
    return The(
      child: Row(
        children: [
          SizedBox(
            width: 84,
            height: 84,
            child: Stack(
              alignment: Alignment.center,
              children: [
                SizedBox(
                  width: 84,
                  height: 84,
                  child: CircularProgressIndicator(
                    value: tl.clamp(0, 1),
                    strokeWidth: 9,
                    color: Mau.xanh,
                    backgroundColor: Mau.thanhNhat,
                    strokeCap: StrokeCap.round,
                  ),
                ),
                Text(r == null ? '–' : '${(tl * 100).round()}%', key: const Key('vong_phan_tram'), style: Chu.dam),
              ],
            ),
          ),
          const SizedBox(width: 16),
          Expanded(
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                const Text(
                  'Rau quả hôm nay',
                  style: TextStyle(fontSize: 13, fontWeight: FontWeight.w600, color: Mau.chuPhu),
                ),
                Text.rich(
                  key: const Key('tong_hom_nay'),
                  TextSpan(
                    children: [
                      TextSpan(
                        text: so1(g),
                        style: const TextStyle(fontSize: 28, fontWeight: FontWeight.w800),
                      ),
                      TextSpan(text: r == null ? ' g' : ' / ${so1(r.giaTri)} ${r.donVi}', style: Chu.phu),
                    ],
                  ),
                ),
                if (r != null)
                  Text(
                    'Bằng ${(tl * 100).round()}% mức tham chiếu ${r.toChuc} '
                    '(${r.moTa.toLowerCase()}, ${r.doiTuong}).',
                    style: Chu.nho,
                  ),
              ],
            ),
          ),
        ],
      ),
    );
  }

  Widget _o(String title, String sub, Color bg, Widget hinh, VoidCallback onTap) => Expanded(
    child: Material(
      color: bg,
      borderRadius: BorderRadius.circular(28),
      child: InkWell(
        borderRadius: BorderRadius.circular(28),
        onTap: onTap,
        child: SizedBox(
          height: 150,
          child: Stack(
            children: [
              Positioned(right: 14, top: 14, child: hinh),
              Positioned(
                left: 16,
                right: 12,
                bottom: 16,
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    Text(title, style: Chu.dam.copyWith(fontSize: 18)),
                    Text(sub, style: const TextStyle(fontSize: 12, color: Mau.chu)),
                  ],
                ),
              ),
            ],
          ),
        ),
      ),
    ),
  );

  @override
  Widget build(BuildContext context) => ListView(
    padding: const EdgeInsets.only(bottom: 120),
    children: [
      _hero(),
      Padding(
        padding: const EdgeInsets.fromLTRB(16, 16, 16, 0),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.stretch,
          children: [
            if (kDebugMode && widget.onThuThap != null) ...[
              OutlinedButton.icon(
                key: const Key('nut_thu_thap'),
                onPressed: () async {
                  widget.onThuThap!();
                },
                icon: const Icon(Icons.add_a_photo_outlined),
                label: Text(_phien == null ? 'Thu thập (debug)' : 'Thu thập (debug) · Đang thu thập: $_phien'),
              ),
              const SizedBox(height: 12),
            ],
            _tracker(),
            const SizedBox(height: 14),
            Row(
              children: [
                _o(
                  'So sánh',
                  'Đặt hai loại cạnh nhau',
                  Mau.vang,
                  const SizedBox(
                    width: 70,
                    height: 44,
                    child: Stack(
                      children: [
                        Positioned(left: 0, child: Tron(42, Color(0xFFB98A4E))),
                        Positioned(left: 26, child: Tron(42, Mau.doTuoi)),
                      ],
                    ),
                  ),
                  () => moSoSanh(context, s),
                ),
                const SizedBox(width: 14),
                _o(
                  'Xếp hạng',
                  'Loại nào nhiều vitamin C nhất?',
                  Mau.nhan,
                  Row(
                    crossAxisAlignment: CrossAxisAlignment.end,
                    children: [
                      for (final h in [26.0, 48.0, 36.0])
                        Container(
                          width: 16,
                          height: h,
                          margin: const EdgeInsets.only(left: 6),
                          decoration: BoxDecoration(color: Mau.xanh, borderRadius: BorderRadius.circular(6)),
                        ),
                    ],
                  ),
                  widget.onXepHang,
                ),
              ],
            ),
            const SizedBox(height: 18),
            const Text(
              'Tra cứu theo tên',
              style: TextStyle(fontSize: 13, fontWeight: FontWeight.w600, color: Mau.chuPhu),
            ),
            const SizedBox(height: 8),
            TextField(
              key: const Key('o_tim'),
              readOnly: true,
              onTap: widget.onTim,
              decoration: const InputDecoration(hintText: 'cà chua, bông cải, thơm…'),
            ),
            const SizedBox(height: 16),
            Text(
              'Chỉ mang tính tham khảo, không phải tư vấn y khoa. '
              'Model ${s.config.version}: ${s.config.trangThai}.',
              style: Chu.nho,
              textAlign: TextAlign.center,
            ),
          ],
        ),
      ),
    ],
  );
}
