import 'package:flutter/material.dart';

import '../main.dart';
import '../nutrition/nutrition_repo.dart';
import '../ui/sao_nguon.dart';
import '../ui/loi_luu_y.dart';
import '../ui/theme.dart';
import '../ui/widgets.dart';
import 'routes.dart';

/// Xếp hạng theo một chất (mỗi 100 g ăn được). Chỉ gồm loại có số liệu cho chất đó.
class RankingScreen extends StatefulWidget {
  const RankingScreen({super.key, required this.services, this.chatBanDau});
  final Services services;

  /// Chất chọn sẵn khi mở (null: vitamin C nếu có, không thì chất đầu bảng).
  final String? chatBanDau;
  @override
  State<RankingScreen> createState() => _RankingScreenState();
}

class _RankingScreenState extends State<RankingScreen> {
  /// Mặc định vitamin C nếu CSDL có; không thì chất đầu tiên trong bảng `chat`.
  String? _chat;
  List<ChatInfo> _dm = const [];
  List<RankItem>? _items;

  @override
  void initState() {
    super.initState();
    _load();
  }

  Future<void> _load() async {
    if (_chat == null) {
      final dm = await widget.services.nutrition.danhMucChat();
      if (!mounted || dm.isEmpty) return;
      setState(() {
        _dm = dm;
        final muon = widget.chatBanDau ?? 'vit_c';
        _chat = dm.any((c) => c.ma == muon) ? muon : dm.first.ma;
      });
    }
    final chat = _chat!;
    final items = await widget.services.nutrition.ranking(chat);
    if (mounted && chat == _chat) setState(() => _items = items);
  }

  void _chon(String chat) {
    setState(() {
      _chat = chat;
      _items = null;
    });
    _load();
  }

  ChatInfo get _dangChon => _dm.firstWhere((c) => c.ma == _chat, orElse: () => _dm.first);

  /// Danh sách chất (cuộn, chia nhóm theo bảng `chat`) mở từ dưới lên; trả về mã chất hoặc null nếu đóng.
  Future<void> _moDanhSach() async {
    final ma = await showModalBottomSheet<String>(
      context: context,
      showDragHandle: true,
      isScrollControlled: true,
      backgroundColor: Mau.nen,
      constraints: BoxConstraints(maxHeight: MediaQuery.sizeOf(context).height * 0.75),
      builder: (c) {
        final dong = <Widget>[];
        String? nhomTruoc;
        for (final x in _dm) {
          if (x.nhom != nhomTruoc) {
            dong.add(
              Padding(
                padding: const EdgeInsets.fromLTRB(20, 14, 20, 4),
                child: Text(tenNhomChat(x.nhom).toUpperCase(), style: Chu.nho.copyWith(fontWeight: FontWeight.w700)),
              ),
            );
            nhomTruoc = x.nhom;
          }
          final chon = x.ma == _chat;
          dong.add(
            ListTile(
              key: ValueKey('muc_chat_${x.ma}'),
              title: Text(
                x.ten,
                style: TextStyle(fontSize: 17, fontWeight: chon ? FontWeight.w800 : FontWeight.w500, color: Mau.chu),
              ),
              subtitle: x.ghiChu == null || x.ghiChu!.isEmpty ? null : Text(x.ghiChu!),
              trailing: chon ? const Icon(Icons.check_circle, color: Mau.xanh) : Text(x.donVi, style: Chu.phu),
              onTap: () => Navigator.pop(c, x.ma),
            ),
          );
        }
        // Không dùng ListView lười: 21 chất, dựng hết để cuộn mượt và test tìm được mọi dòng.
        return SingleChildScrollView(
          padding: const EdgeInsets.only(bottom: 24),
          child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: dong),
        );
      },
    );
    if (ma != null && ma != _chat) _chon(ma);
  }

  /// Ô chọn chất (chạm để mở danh sách) + nút tròn "ⓘ" mở trang về chất đang chọn.
  Widget _oChon() {
    final c = _dangChon;
    return Row(
      children: [
        Expanded(
          child: Material(
            color: Mau.trang,
            borderRadius: BorderRadius.circular(24),
            child: InkWell(
              key: const Key('chon_chat'),
              borderRadius: BorderRadius.circular(24),
              onTap: _moDanhSach,
              child: Padding(
                padding: const EdgeInsets.fromLTRB(20, 12, 12, 12),
                child: Row(
                  children: [
                    Expanded(
                      child: Column(
                        crossAxisAlignment: CrossAxisAlignment.start,
                        children: [
                          Text('${tenNhomChat(c.nhom)} · ${c.donVi} / 100 g', style: Chu.phu),
                          const SizedBox(height: 2),
                          Text(
                            c.ten,
                            key: const Key('chat_dang_chon'),
                            maxLines: 1,
                            overflow: TextOverflow.ellipsis,
                            style: const TextStyle(fontSize: 22, fontWeight: FontWeight.w800, color: Mau.chu),
                          ),
                        ],
                      ),
                    ),
                    const Icon(Icons.keyboard_arrow_down_rounded, size: 32, color: Mau.xanh),
                  ],
                ),
              ),
            ),
          ),
        ),
        const SizedBox(width: 10),
        Tooltip(
          message: 'Về ${c.ten.toLowerCase()}',
          child: Material(
            color: Mau.nhan,
            shape: const CircleBorder(),
            child: InkWell(
              key: const Key('mo_chat'),
              customBorder: const CircleBorder(),
              onTap: () => moChat(context, widget.services, c.ma),
              child: const SizedBox(
                width: 64,
                height: 64,
                child: Icon(Icons.info_outline_rounded, size: 34, color: Mau.xanh),
              ),
            ),
          ),
        ),
      ],
    );
  }

  @override
  Widget build(BuildContext context) {
    final items = _items;
    final top = items == null || items.isEmpty ? null : items.first;
    return ListView(
      padding: const EdgeInsets.fromLTRB(16, 0, 16, 120),
      children: [
        SafeArea(
          bottom: false,
          child: Padding(
            padding: const EdgeInsets.only(top: 24),
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                const Text('Xếp hạng', style: Chu.tieuDe),
                const SizedBox(height: 4),
                const Text(
                  'Loại nào nhiều nhất trong 100 g ăn được?',
                  style: TextStyle(fontSize: 16, color: Mau.chuPhu),
                ),
                const SizedBox(height: 14),
                if (_chat != null) _oChon(),
              ],
            ),
          ),
        ),
        const SizedBox(height: 18),
        if (items == null) const LinearProgressIndicator(color: Mau.xanh),
        if (items != null && items.isEmpty) const Text('Chưa có loại nào có số liệu cho chất này.'),
        if (top != null)
          Material(
            color: Mau.xanh,
            borderRadius: BorderRadius.circular(32),
            clipBehavior: Clip.antiAlias,
            child: InkWell(
              onTap: () => moChiTiet(context, widget.services, top.classId),
              child: Stack(
                children: [
                  const Positioned(right: -40, top: -30, bottom: -30, child: Tron(200, Mau.xanhVua)),
                  Padding(
                    padding: const EdgeInsets.all(20),
                    child: Row(
                      children: [
                        Container(
                          width: 48,
                          height: 48,
                          alignment: Alignment.center,
                          decoration: const BoxDecoration(color: Mau.nhan, shape: BoxShape.circle),
                          child: const Text('1', style: TextStyle(fontSize: 22, fontWeight: FontWeight.w800)),
                        ),
                        const SizedBox(width: 12),
                        LoaiAvatar(classId: top.classId, ten: top.tenViet, size: 44),
                        const SizedBox(width: 12),
                        Expanded(
                          child: Column(
                            crossAxisAlignment: CrossAxisAlignment.start,
                            children: [
                              // Một dòng, tự thu nhỏ nếu tên dài (thẻ có thêm số thứ tự và ảnh đại diện).
                              FittedBox(
                                fit: BoxFit.scaleDown,
                                alignment: Alignment.centerLeft,
                                child: Text(
                                  hoaDau(top.tenViet),
                                  key: const Key('hang_1'),
                                  maxLines: 1,
                                  style: const TextStyle(color: Mau.trang, fontSize: 21, fontWeight: FontWeight.w800),
                                ),
                              ),
                              if (top.tenGoiKhac.isNotEmpty)
                                Text(
                                  'Còn gọi là ${top.tenGoiKhac.first}',
                                  style: const TextStyle(color: Color(0xFFDDE8D6), fontSize: 13),
                                ),
                            ],
                          ),
                        ),
                        const SizedBox(width: 10),
                        Column(
                          crossAxisAlignment: CrossAxisAlignment.end,
                          children: [
                            Row(
                              mainAxisSize: MainAxisSize.min,
                              children: [
                                Text(
                                  top.giaTriGoc,
                                  style: const TextStyle(color: Mau.nhan, fontSize: 32, fontWeight: FontWeight.w800),
                                ),
                                SaoNguon(nguon: top.nguon, ghiChu: top.ghiChuNguon, color: Mau.nhan),
                              ],
                            ),
                            Text(top.donVi, style: const TextStyle(color: Color(0xFFDDE8D6))),
                          ],
                        ),
                      ],
                    ),
                  ),
                ],
              ),
            ),
          ),
        if (items != null && items.length > 1) ...[
          const SizedBox(height: 16),
          The(
            padding: const EdgeInsets.fromLTRB(20, 8, 20, 20),
            child: Column(
              children: [
                for (var i = 1; i < items.length; i++)
                  InkWell(
                    onTap: () => moChiTiet(context, widget.services, items[i].classId),
                    child: Padding(
                      padding: const EdgeInsets.only(top: 14),
                      child: Row(
                        children: [
                          SizedBox(
                            width: 40,
                            child: Text(
                              '${i + 1}',
                              style: const TextStyle(fontSize: 22, fontWeight: FontWeight.w800, color: Mau.chuPhu),
                            ),
                          ),
                          LoaiAvatar(classId: items[i].classId, ten: items[i].tenViet, size: 40),
                          const SizedBox(width: 12),
                          Expanded(
                            child: Column(
                              children: [
                                Row(
                                  children: [
                                    Expanded(
                                      child: Text(hoaDau(items[i].tenViet), style: Chu.ten.copyWith(fontSize: 18)),
                                    ),
                                    Text(
                                      '${items[i].giaTriGoc} ${items[i].donVi}',
                                      style: const TextStyle(fontSize: 17, fontWeight: FontWeight.w700),
                                    ),
                                    SaoNguon(nguon: items[i].nguon, ghiChu: items[i].ghiChuNguon),
                                  ],
                                ),
                                const SizedBox(height: 6),
                                Thanh(
                                  tiLe: top!.giaTri <= 0 ? 0 : items[i].giaTri / top.giaTri,
                                  mau: Mau.vang,
                                  cao: 12,
                                ),
                              ],
                            ),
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
        const Text(
          'Xếp trong các loại đã có số liệu từ Viện Dinh dưỡng. Loại chưa có số liệu không được xếp hạng.',
          style: Chu.phu,
        ),
        const SizedBox(height: 6),
        const Text(kLuuYSoLieu, key: Key('luu_y_so_lieu'), style: Chu.nho),
      ],
    );
  }
}
