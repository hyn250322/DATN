import 'package:flutter/material.dart';

import 'theme.dart';

/// Dòng ở trang Giới thiệu, mục "Nguồn dữ liệu" (nguyên văn người dùng 08/12/2026).
const String kNguonThayThe = '2 giá trị được thay bằng số liệu USDA do nghi lỗi trong nguồn gốc';

/// Dấu * nhỏ cạnh một ô dinh dưỡng có cột `nguon` khác NULL (số không lấy từ Viện Dinh dưỡng,
/// xem src/thay_the_dinh_duong.py). Chạm vào hiện nguồn và ghi chú. nguon == null -> không vẽ gì.
class SaoNguon extends StatelessWidget {
  const SaoNguon({super.key, required this.nguon, this.ghiChu, this.color});
  final String? nguon;
  final String? ghiChu;
  final Color? color;

  @override
  Widget build(BuildContext context) {
    if (nguon == null) return const SizedBox.shrink();
    return Semantics(
      button: true,
      label: 'Nguồn khác: $nguon',
      child: InkWell(
        key: const Key('sao_nguon'),
        customBorder: const CircleBorder(),
        onTap: () => hienNguonThayThe(context, nguon!, ghiChu),
        child: Padding(
          padding: const EdgeInsets.fromLTRB(2, 0, 4, 8),
          child: Text(
            '*',
            style: TextStyle(fontSize: 14, fontWeight: FontWeight.w800, color: color ?? Mau.ca),
          ),
        ),
      ),
    );
  }
}

Future<void> hienNguonThayThe(BuildContext context, String nguon, String? ghiChu) => showDialog<void>(
  context: context,
  builder: (ctx) => AlertDialog(
    title: const Text('Nguồn số liệu'),
    content: Column(
      mainAxisSize: MainAxisSize.min,
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        Text(
          nguon,
          key: const Key('sao_nguon_nguon'),
          style: const TextStyle(fontWeight: FontWeight.w700),
        ),
        if (ghiChu != null && ghiChu.isNotEmpty) ...[
          const SizedBox(height: 8),
          Text(ghiChu, key: const Key('sao_nguon_ghi_chu')),
        ],
      ],
    ),
    actions: [TextButton(onPressed: () => Navigator.of(ctx).pop(), child: const Text('Đóng'))],
  ),
);
