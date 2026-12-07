import 'package:flutter/material.dart';
import 'package:flutter/services.dart';

import '../main.dart';
import '../nutrition/nutrition_repo.dart';
import '../ui/sao_nguon.dart';
import '../ui/loi_luu_y.dart';
import '../ui/theme.dart';
import '../ui/widgets.dart';
import 'routes.dart';

/// Danh sách chất (đã theo thứ tự bảng `chat`), tên lấy từ CSDL, chữ đầu viết thường: "Vitamin C" -> "vitamin C".
String _ds(NutritionCard c, List<String> chat) => chat
    .map((m) {
      final t = c.row(m).ten;
      return t[0].toLowerCase() + t.substring(1);
    })
    .join(', ');

/// Câu tóm tắt chỉ từ số liệu: loại nào cao hơn ở chất nào (chênh từ 10%), chất nào gần bằng (chênh dưới 10%).
String tomTat(NutritionCard a, NutritionCard b) {
  if (!a.coDuLieu || !b.coDuLieu) return 'Một trong hai loại chưa có số liệu dinh dưỡng nên chưa so sánh được.';
  final ss = soSanh(a, b);
  final p = <String>[];
  if (ss.aCaoHon.isNotEmpty) p.add('${hoaDau(a.tenViet)} cao hơn ở ${_ds(a, ss.aCaoHon)}');
  if (ss.bCaoHon.isNotEmpty) p.add('${hoaDau(b.tenViet)} cao hơn ở ${_ds(a, ss.bCaoHon)}');
  if (ss.gan.isNotEmpty) p.add('gần bằng (chênh dưới ${(kNguongGanBang * 100).round()}%): ${_ds(a, ss.gan)}');
  return p.isEmpty ? 'Không có chất nào cả hai loại cùng có số liệu.' : '${p.join('; ')}.';
}

class CompareScreen extends StatefulWidget {
  const CompareScreen({super.key, required this.services, this.a, this.b});
  final Services services;
  final String? a, b;
  @override
  State<CompareScreen> createState() => _CompareScreenState();
}

class _CompareScreenState extends State<CompareScreen> {
  late String? _a = widget.a;
  late String? _b = widget.b;
  NutritionCard? _ca, _cb;
  List<SearchHit> _all = [];

  Services get s => widget.services;

  @override
  void initState() {
    super.initState();
    _init();
  }

  Future<void> _init() async {
    final all = await s.nutrition.searchByName('');
    // Mặc định: loại đầu tiên khác nhau có số liệu.
    final coSo = all.where((h) => h.coDuLieu).map((h) => h.classId).toList();
    _a ??= coSo.isNotEmpty ? coSo.first : all.first.classId;
    _b ??= coSo.firstWhere((x) => x != _a, orElse: () => all.firstWhere((h) => h.classId != _a).classId);
    if (!mounted) return;
    setState(() => _all = all);
    await _load();
  }

  Future<void> _load() async {
    final ca = await s.nutrition.card(_a!);
    final cb = await s.nutrition.card(_b!);
    if (mounted) {
      setState(() {
        _ca = ca;
        _cb = cb;
      });
    }
  }

  Future<void> _doi(bool trai) async {
    final id = await showModalBottomSheet<String>(
      context: context,
      showDragHandle: true,
      backgroundColor: Mau.nen,
      builder: (c) => ListView(
        children: [
          for (final h in _all)
            ListTile(
              leading: LoaiAvatar(classId: h.classId, ten: h.tenViet, nhom: h.nhom, size: 40),
              title: Text(hoaDau(h.tenViet)),
              subtitle: h.coDuLieu ? null : const Text('Chưa có dữ liệu'),
              onTap: () => Navigator.pop(c, h.classId),
            ),
        ],
      ),
    );
    if (id == null) return;
    setState(() => trai ? _a = id : _b = id);
    await _load();
  }

  Widget _chon(NutritionCard? c, bool trai) => Expanded(
    child: Material(
      color: Mau.trang,
      borderRadius: BorderRadius.circular(28),
      child: InkWell(
        key: Key(trai ? 'chon_a' : 'chon_b'),
        borderRadius: BorderRadius.circular(28),
        onTap: () => _doi(trai),
        child: Padding(
          padding: const EdgeInsets.symmetric(vertical: 20, horizontal: 8),
          child: Column(
            children: [
              LoaiAvatar(classId: trai ? _a : _b, ten: c?.tenViet ?? '', nhom: c?.nhom, size: 64),
              const SizedBox(height: 10),
              Text(
                c == null ? '…' : hoaDau(c.tenViet),
                textAlign: TextAlign.center,
                style: const TextStyle(fontSize: 22, fontWeight: FontWeight.w800),
              ),
              const Text('Chạm để đổi', style: Chu.phu),
            ],
          ),
        ),
      ),
    ),
  );

  Widget _dong(String chat, NutritionCard a, NutritionCard b) {
    final ra = a.row(chat), rb = b.row(chat);
    final x = ra.giaTri, y = rb.giaTri;
    final m = [x ?? 0, y ?? 0].reduce((p, q) => p > q ? p : q);
    final dv = ra.donVi ?? rb.donVi ?? '';
    return Padding(
      padding: const EdgeInsets.only(bottom: 12),
      child: Column(
        children: [
          Row(
            children: [
              Text(ra.giaTriGoc ?? '–', style: const TextStyle(fontSize: 17, fontWeight: FontWeight.w800)),
              SaoNguon(nguon: ra.nguon, ghiChu: ra.ghiChuNguon),
              Expanded(
                child: InkWell(
                  key: ValueKey('ss_chat_$chat'),
                  onTap: () => moChat(context, widget.services, chat),
                  child: Text(
                    '${ra.ten} ($dv)',
                    textAlign: TextAlign.center,
                    style: const TextStyle(color: Mau.chuPhu, decoration: TextDecoration.underline),
                  ),
                ),
              ),
              Text(rb.giaTriGoc ?? '–', style: const TextStyle(fontSize: 17, fontWeight: FontWeight.w800)),
              SaoNguon(nguon: rb.nguon, ghiChu: rb.ghiChuNguon),
            ],
          ),
          const SizedBox(height: 4),
          Row(
            children: [
              Expanded(
                child: Transform.flip(
                  flipX: true,
                  child: Thanh(tiLe: x == null || m == 0 ? 0 : x / m, mau: Mau.xanh, cao: 10),
                ),
              ),
              const SizedBox(width: 8),
              Expanded(
                child: Thanh(
                  tiLe: y == null || m == 0 ? 0 : y / m,
                  mau: Mau.cam,
                  nen: const Color(0xFFFBE6DA),
                  cao: 10,
                ),
              ),
            ],
          ),
        ],
      ),
    );
  }

  String _nguon(NutritionCard a, NutritionCard b) {
    String mot(NutritionCard c) {
      if (!c.coDuLieu || c.nguon.isEmpty) return '${hoaDau(c.tenViet)}: chưa có dữ liệu';
      final ten = c.choDoiChieu || c.tenTrenTrang == null ? hoaDau(c.tenViet) : '"${c.tenTrenTrang}"';
      return '$ten mã ${c.nguon.first.maSo}';
    }

    return 'Nguồn: Viện Dinh dưỡng, ${mot(a)} và ${mot(b)}. Dấu "–" là chưa có số liệu.'
        '${a.choDoiChieu || b.choDoiChieu ? ' Có số liệu chờ đối chiếu nguồn.' : ''}';
  }

  @override
  Widget build(BuildContext context) {
    final a = _ca, b = _cb;
    return AnnotatedRegion<SystemUiOverlayStyle>(
      value: SystemUiOverlayStyle.dark,
      child: Scaffold(
        body: ListView(
          padding: EdgeInsets.zero,
          children: [
            DauTrang(
              title: 'So sánh hai loại',
              bg: Mau.vang,
              fg: Mau.chu,
              child: Row(children: [_chon(a, true), const SizedBox(width: 14), _chon(b, false)]),
            ),
            if (a == null || b == null)
              const Padding(
                padding: EdgeInsets.all(24),
                child: LinearProgressIndicator(color: Mau.xanh),
              )
            else
              Padding(
                padding: const EdgeInsets.fromLTRB(16, 18, 16, 32),
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.stretch,
                  children: [
                    Row(
                      children: [
                        const Tron(14, Mau.xanh),
                        const SizedBox(width: 6),
                        Text(hoaDau(a.tenViet), style: Chu.dam),
                        const Expanded(
                          child: Text('trong 100 g ăn được', textAlign: TextAlign.center, style: Chu.phu),
                        ),
                        Text(hoaDau(b.tenViet), style: Chu.dam),
                        const SizedBox(width: 6),
                        const Tron(14, Mau.cam),
                      ],
                    ),
                    const SizedBox(height: 12),
                    The(child: Column(children: [for (final r in a.rows) _dong(r.chat, a, b)])),
                    const SizedBox(height: 16),
                    The(
                      color: Mau.nhan,
                      child: Text.rich(
                        key: const Key('tom_tat_so_sanh'),
                        TextSpan(
                          children: [
                            const TextSpan(
                              text: 'Điểm khác chính: ',
                              style: TextStyle(fontWeight: FontWeight.w800),
                            ),
                            TextSpan(text: tomTat(a, b)),
                          ],
                        ),
                        style: const TextStyle(fontSize: 16),
                      ),
                    ),
                    const SizedBox(height: 16),
                    Text(_nguon(a, b), style: Chu.nho),
                    const SizedBox(height: 6),
                    const Text(kLuuYSoLieu, key: Key('luu_y_so_lieu'), style: Chu.nho),
                  ],
                ),
              ),
          ],
        ),
      ),
    );
  }
}
