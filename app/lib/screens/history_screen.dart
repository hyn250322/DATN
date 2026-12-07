import 'package:flutter/material.dart';

import '../classify/decision.dart';
import '../history/history_repo.dart';
import '../intake/intake_repo.dart';
import '../main.dart';
import '../nutrition/nutrition_repo.dart';
import '../ui/theme.dart';
import '../ui/widgets.dart';
import 'routes.dart';

/// Lịch sử nhận diện: thống kê hôm nay, nhóm theo ngày, mở lại kết quả, vuốt để xóa một mục, xóa tất cả.
class HistoryScreen extends StatefulWidget {
  const HistoryScreen({super.key, required this.services, this.now});
  final Services services;

  /// Cho test cố định "hôm nay".
  final DateTime Function()? now;
  @override
  State<HistoryScreen> createState() => _HistoryScreenState();
}

class _HistoryScreenState extends State<HistoryScreen> {
  List<HistoryEntry>? _items;
  Map<int, double> _gam = {};
  double _gamHomNay = 0;

  Services get s => widget.services;
  DateTime _now() => (widget.now ?? DateTime.now)();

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
    final items = await s.history.list();
    final gam = await s.intake.theoLichSu();
    final tong = await s.intake.tongNgay(ngayCua(_now()));
    if (mounted) {
      setState(() {
        _items = items;
        _gam = gam;
        _gamHomNay = tong;
      });
    }
  }

  /// Tên theo nhãn hiện tại (tên lớp có thể đã đổi sau khi lưu); không có thì dùng tên đã lưu.
  Decision _relabel(Decision d) => Decision(
    [for (final c in d.top3) Candidate(c.classId, s.config.labels[c.classId] ?? c.name, c.confidence)],
    d.msp,
    d.muc,
  );

  Future<bool> _confirm(String msg) async =>
      await showDialog<bool>(
        context: context,
        builder: (c) => AlertDialog(
          content: Text(msg),
          actions: [
            TextButton(onPressed: () => Navigator.pop(c, false), child: const Text('Hủy')),
            TextButton(onPressed: () => Navigator.pop(c, true), child: const Text('Xóa')),
          ],
        ),
      ) ??
      false;

  /// Từ chối, hoặc "có thể là" mà chưa chọn / chọn "Không phải loại nào".
  bool _chuaNhanRa(HistoryEntry e) =>
      e.decision.muc == Muc.tuChoi ||
      (e.decision.muc == Muc.coTheLa && (e.luaChon == null || e.luaChon == kKhongPhaiLoaiNao));

  Future<void> _open(HistoryEntry e) async {
    final bytes = await e.anhGoc.exists() ? await e.anhGoc.readAsBytes() : null;
    if (!mounted) return;
    await moKetQua(context, s, bytes, _relabel(e.decision), lichSuId: e.id, phienBanModel: e.phienBanModel);
    s.baoThayDoi();
  }

  String _nhom(DateTime t) {
    final hn = ngayCua(_now());
    final hq = ngayCua(_now().subtract(const Duration(days: 1)));
    final d = ngayCua(t);
    if (d == hn) return 'HÔM NAY';
    if (d == hq) return 'HÔM QUA';
    return ngayViet(d);
  }

  Widget _so(String so, String nhan) => Expanded(
    child: Column(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        Text(
          so,
          style: const TextStyle(color: Mau.nhan, fontSize: 26, fontWeight: FontWeight.w800),
        ),
        Text(nhan, style: const TextStyle(color: Color(0xFFDDE8D6), fontSize: 12)),
      ],
    ),
  );

  Widget _muc(HistoryEntry e) {
    final d = _relabel(e.decision);
    final g = _gam[e.id];
    // Mức "có thể là" mà người dùng đã chọn một loại: hiện loại đó (lựa chọn của người dùng, không phải kết luận của model).
    final chon = d.muc == Muc.coTheLa ? d.top3.where((c) => c.classId == e.luaChon).firstOrNull : null;
    final tieuDe = switch (d.muc) {
      Muc.nhan => hoaDau(d.top3.first.name),
      Muc.coTheLa when chon != null => '${hoaDau(chon.name)} (bạn chọn)',
      Muc.coTheLa when e.luaChon == kKhongPhaiLoaiNao => 'Không phải loại nào',
      Muc.coTheLa => 'Có thể là ${d.top3.first.name}?',
      Muc.tuChoi => 'Chưa nhận ra',
    };
    final phu = d.accepted || chon != null
        ? '${gioPhut(e.thoiGian)}${g == null ? '' : ' · đã thêm ${so1(g)} g'}'
        : '${gioPhut(e.thoiGian)} · gần nhất: ${d.top3.first.name} ${phanTram(d.top3.first.confidence)}';
    return Padding(
      padding: const EdgeInsets.only(bottom: 12),
      child: Dismissible(
        key: ValueKey('ls_${e.id}'),
        direction: DismissDirection.endToStart,
        confirmDismiss: (_) => _confirm('Xóa mục này?'),
        onDismissed: (_) async {
          await s.history.delete(e);
          s.baoThayDoi();
        },
        background: Container(
          alignment: Alignment.centerRight,
          padding: const EdgeInsets.only(right: 24),
          decoration: BoxDecoration(color: Mau.doTuoi, borderRadius: BorderRadius.circular(28)),
          child: const Icon(Icons.delete_outline, color: Mau.trang),
        ),
        child: Material(
          color: Mau.trang,
          borderRadius: BorderRadius.circular(28),
          child: InkWell(
            borderRadius: BorderRadius.circular(28),
            onTap: () => _open(e),
            child: Padding(
              padding: const EdgeInsets.all(14),
              child: Row(
                children: [
                  ClipRRect(
                    borderRadius: BorderRadius.circular(18),
                    child: SizedBox(
                      width: 64,
                      height: 64,
                      child: Image.file(
                        e.anhNho,
                        fit: BoxFit.cover,
                        // Chưa có / mất ảnh: mục đã nhận ra dùng ảnh đại diện của loại; mục bị từ chối không gán loại nào.
                        errorBuilder: (_, _, _) => d.accepted
                            ? ColoredBox(
                                color: const Color(0xFFD3DDCD),
                                child: Center(
                                  child: LoaiAvatar(classId: d.top3.first.classId, ten: d.top3.first.name, size: 52),
                                ),
                              )
                            : const ColoredBox(
                                color: Color(0xFFE8CFC4),
                                child: Center(child: Text('Ảnh', style: Chu.nho)),
                              ),
                      ),
                    ),
                  ),
                  const SizedBox(width: 14),
                  Expanded(
                    child: Column(
                      crossAxisAlignment: CrossAxisAlignment.start,
                      children: [
                        Text(tieuDe, style: Chu.ten),
                        Text(phu, style: Chu.phu),
                      ],
                    ),
                  ),
                  switch (d.muc) {
                    Muc.nhan => Pill(phanTram(d.msp)),
                    Muc.coTheLa => const Pill('Có thể là', bg: Mau.nhan, fg: Mau.chu),
                    Muc.tuChoi => const Pill('Từ chối', bg: Mau.hongNen, fg: Mau.nauDam),
                  },
                ],
              ),
            ),
          ),
        ),
      ),
    );
  }

  @override
  Widget build(BuildContext context) {
    final items = _items;
    final hn = ngayCua(_now());
    final homNay = items?.where((e) => ngayCua(e.thoiGian) == hn).toList() ?? [];
    final rows = <Widget>[];
    String? nhom;
    for (final e in items ?? const <HistoryEntry>[]) {
      final n = _nhom(e.thoiGian);
      if (n != nhom) {
        rows.add(
          Padding(
            padding: const EdgeInsets.fromLTRB(4, 12, 0, 10),
            child: Text(
              n,
              style: const TextStyle(fontWeight: FontWeight.w700, color: Mau.chuPhu, letterSpacing: 1),
            ),
          ),
        );
        nhom = n;
      }
      rows.add(_muc(e));
    }
    return ListView(
      padding: const EdgeInsets.fromLTRB(16, 0, 16, 120),
      children: [
        SafeArea(
          bottom: false,
          child: Padding(
            padding: const EdgeInsets.only(top: 24),
            child: Row(
              children: [
                const Expanded(child: Text('Lịch sử', style: Chu.tieuDe)),
                if (items != null && items.isNotEmpty)
                  OutlinedButton(
                    style: OutlinedButton.styleFrom(
                      foregroundColor: Mau.chu,
                      side: const BorderSide(color: Mau.vien),
                      padding: const EdgeInsets.symmetric(horizontal: 20, vertical: 14),
                    ),
                    onPressed: () async {
                      if (await _confirm('Xóa toàn bộ ${items.length} mục lịch sử?')) {
                        await s.history.clear();
                        s.baoThayDoi();
                      }
                    },
                    child: const Text('Xóa tất cả'),
                  ),
              ],
            ),
          ),
        ),
        const SizedBox(height: 16),
        Container(
          padding: const EdgeInsets.all(20),
          decoration: BoxDecoration(color: Mau.xanh, borderRadius: BorderRadius.circular(28)),
          child: Row(
            children: [
              _so('${homNay.length}', 'lần chụp hôm nay'),
              _so('${so1(_gamHomNay)} g', 'rau quả đã thêm'),
              _so('${homNay.where(_chuaNhanRa).length}', 'lần chưa nhận ra'),
            ],
          ),
        ),
        if (items == null)
          const Padding(
            padding: EdgeInsets.all(24),
            child: LinearProgressIndicator(color: Mau.xanh),
          ),
        if (items != null && items.isEmpty)
          const Padding(
            padding: EdgeInsets.symmetric(vertical: 32),
            child: Text('Chưa có lần nhận diện nào.', textAlign: TextAlign.center, style: Chu.phu),
          ),
        ...rows,
        const SizedBox(height: 8),
        const Text('Ảnh và lịch sử chỉ lưu trên máy này, không gửi đi đâu.', style: Chu.phu),
      ],
    );
  }
}
