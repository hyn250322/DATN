import 'package:flutter/material.dart';

import '../main.dart';
import '../nutrition/nutrition_repo.dart';
import '../ui/sao_nguon.dart';
import '../ui/loi_luu_y.dart';
import '../ui/theme.dart';
import '../ui/widgets.dart';
import 'routes.dart';

/// Trang chi tiết một chất dinh dưỡng: vai trò, biểu hiện khi thiếu (nếu nội dung đã được duyệt và có trong CSDL),
/// 5 loại giàu chất này nhất trong các loại của ứng dụng (dùng lại xếp hạng).
class ChatScreen extends StatefulWidget {
  const ChatScreen({super.key, required this.services, required this.ma});
  final Services services;
  final String ma;
  @override
  State<ChatScreen> createState() => _ChatScreenState();
}

class _ChatScreenState extends State<ChatScreen> {
  ChatInfo? _chat;
  ChatThongTin? _tt;
  List<RankItem>? _top;

  Services get s => widget.services;

  @override
  void initState() {
    super.initState();
    _load();
  }

  Future<void> _load() async {
    final c = await s.nutrition.chat(widget.ma);
    final tt = await s.nutrition.thongTinChat(widget.ma);
    final top = await s.nutrition.ranking(widget.ma);
    if (mounted) {
      setState(() {
        _chat = c;
        _tt = tt;
        _top = top.take(5).toList();
      });
    }
  }

  Widget _muc(String tieuDe, String noiDung, {Key? key}) => Column(
    crossAxisAlignment: CrossAxisAlignment.start,
    children: [
      Text(tieuDe, style: Chu.dam),
      const SizedBox(height: 6),
      Text(noiDung, key: key, style: const TextStyle(fontSize: 15, height: 1.4)),
    ],
  );

  @override
  Widget build(BuildContext context) {
    final c = _chat, top = _top, tt = _tt;
    final soLoai = s.config.classOrder.length;
    return Scaffold(
      body: ListView(
        padding: EdgeInsets.zero,
        children: [
          DauTrang(
            title: c?.ten ?? '',
            bg: Mau.xanh,
            fg: Mau.trang,
            child: Padding(
              padding: const EdgeInsets.only(left: 12),
              child: Text(
                c == null
                    ? ''
                    : '${tenNhomChat(c.nhom)} · đơn vị ${c.donVi} / 100 g ăn được'
                          '${c.ghiChu == null || c.ghiChu!.isEmpty ? '' : ' · ${c.ghiChu}'}',
                style: const TextStyle(color: Mau.trang, fontSize: 15),
              ),
            ),
          ),
          if (top == null)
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
                  if (tt != null) ...[
                    The(child: _muc('Vai trò', tt.vaiTro, key: const Key('vai_tro'))),
                    const SizedBox(height: 14),
                    if (tt.hienThieu && tt.lienKetThieu != null) ...[
                      The(
                        child: Column(
                          crossAxisAlignment: CrossAxisAlignment.start,
                          children: [
                            const Text('Biểu hiện khi thiếu', style: Chu.dam),
                            const SizedBox(height: 6),
                            InkWell(
                              key: const Key('lien_ket_thieu'),
                              onTap: () => moChat(context, s, tt.lienKetThieu!),
                              child: Text(
                                tt.bieuHienThieu,
                                style: const TextStyle(
                                  fontSize: 16,
                                  color: Mau.xanh,
                                  decoration: TextDecoration.underline,
                                ),
                              ),
                            ),
                          ],
                        ),
                      ),
                      const SizedBox(height: 14),
                    ] else if (tt.hienThieu) ...[
                      The(
                        child: Column(
                          crossAxisAlignment: CrossAxisAlignment.start,
                          children: [
                            _muc('Biểu hiện khi thiếu', tt.bieuHienThieu, key: const Key('bieu_hien_thieu')),
                            const SizedBox(height: 10),
                            const Text(kLuuYBieuHienThieu, key: Key('luu_y_thieu'), style: Chu.nho),
                          ],
                        ),
                      ),
                      const SizedBox(height: 14),
                    ],
                  ],
                  The(
                    child: Column(
                      crossAxisAlignment: CrossAxisAlignment.start,
                      children: [
                        const Text('Giàu chất này nhất', style: Chu.dam),
                        Text('trong $soLoai loại của ứng dụng, mỗi 100 g ăn được', style: Chu.nho),
                        const SizedBox(height: 8),
                        if (top.isEmpty) const Text('Chưa có loại nào có số liệu cho chất này.'),
                        for (var i = 0; i < top.length; i++)
                          InkWell(
                            key: ValueKey('top_${top[i].classId}'),
                            onTap: () => moChiTiet(context, s, top[i].classId),
                            child: Padding(
                              padding: const EdgeInsets.symmetric(vertical: 6),
                              child: Row(
                                children: [
                                  SizedBox(width: 24, child: Text('${i + 1}', style: Chu.dam)),
                                  LoaiAvatar(classId: top[i].classId, ten: top[i].tenViet, size: 36),
                                  const SizedBox(width: 10),
                                  Expanded(child: Text(hoaDau(top[i].tenViet), style: const TextStyle(fontSize: 16))),
                                  Text(
                                    '${top[i].giaTriGoc} ${top[i].donVi}',
                                    style: const TextStyle(fontSize: 16, fontWeight: FontWeight.w700),
                                  ),
                                  SaoNguon(nguon: top[i].nguon, ghiChu: top[i].ghiChuNguon),
                                ],
                              ),
                            ),
                          ),
                        const SizedBox(height: 8),
                        Align(
                          alignment: Alignment.centerRight,
                          child: TextButton(
                            key: const Key('xem_tat_ca'),
                            onPressed: () => moXepHang(context, s, widget.ma),
                            child: const Text('Xem tất cả'),
                          ),
                        ),
                        const Text(kLuuYSoLieu, style: Chu.nho),
                      ],
                    ),
                  ),
                  if (tt != null) ...[
                    const SizedBox(height: 14),
                    Text(
                      'Nguồn vai trò và biểu hiện thiếu: ${tt.nguonUrl.join(' ; ')}. Truy cập ${ngayViet(tt.ngayTruyCap)}.',
                      key: const Key('nguon_thong_tin'),
                      style: Chu.nho,
                    ),
                  ],
                ],
              ),
            ),
        ],
      ),
    );
  }
}
