import 'package:flutter/material.dart';

import '../nutrition/nutrition_repo.dart';
import 'avatars.dart';
import 'theme.dart';

/// Phần trăm làm tròn số nguyên; không làm tròn lên 100% khi xác suất chưa bằng 1 (0,9999 -> "> 99%").
String phanTram(double p) {
  final v = (p * 100).round();
  if (v >= 100 && p < 1) return '> 99%';
  return '$v%';
}

/// Số thực -> chuỗi kiểu Việt, tối đa 1 chữ số thập phân, bỏ ",0": 36.0 -> "36", 37.5 -> "37,5".
String so1(double v) {
  final s = v.toStringAsFixed(1);
  return (s.endsWith('.0') ? s.substring(0, s.length - 2) : s).replaceAll('.', ',');
}

/// "HH:mm"
String gioPhut(DateTime t) => '${t.hour.toString().padLeft(2, '0')}:${t.minute.toString().padLeft(2, '0')}';

/// "yyyy-MM-dd" (ngày truy cập trong CSDL) -> "dd/MM/yyyy".
String ngayViet(String iso) {
  final p = iso.split('-');
  return p.length == 3 ? '${p[2]}/${p[1]}/${p[0]}' : iso;
}

/// Thẻ trắng bo góc.
class The extends StatelessWidget {
  const The({super.key, required this.child, this.padding = const EdgeInsets.all(20), this.color = Mau.trang});
  final Widget child;
  final EdgeInsets padding;
  final Color color;
  @override
  Widget build(BuildContext context) => Container(
    padding: padding,
    decoration: BoxDecoration(color: color, borderRadius: BorderRadius.circular(28)),
    child: child,
  );
}

/// Viên thuốc nhỏ (nhãn trạng thái).
class Pill extends StatelessWidget {
  const Pill(this.text, {super.key, this.bg = Mau.nhan, this.fg = Mau.chu, this.icon, this.fontSize = 14});
  final String text;
  final Color bg, fg;
  final IconData? icon;
  final double fontSize;
  @override
  Widget build(BuildContext context) => Container(
    padding: const EdgeInsets.symmetric(horizontal: 14, vertical: 6),
    decoration: BoxDecoration(color: bg, borderRadius: BorderRadius.circular(40)),
    child: Row(
      mainAxisSize: MainAxisSize.min,
      children: [
        if (icon != null) ...[Icon(icon, size: fontSize + 2, color: fg), const SizedBox(width: 6)],
        Text(
          text,
          style: TextStyle(color: fg, fontWeight: FontWeight.w700, fontSize: fontSize),
        ),
      ],
    ),
  );
}

/// Chip chọn một (nền đen khi chọn), như bộ lọc trong thiết kế.
class ChipChon extends StatelessWidget {
  const ChipChon(this.text, {super.key, required this.selected, required this.onTap});
  final String text;
  final bool selected;
  final VoidCallback onTap;
  @override
  Widget build(BuildContext context) => Material(
    color: selected ? Mau.chu : Mau.trang,
    shape: StadiumBorder(side: BorderSide(color: selected ? Mau.chu : Mau.vien)),
    child: InkWell(
      customBorder: const StadiumBorder(),
      onTap: onTap,
      child: Padding(
        padding: const EdgeInsets.symmetric(horizontal: 16, vertical: 10),
        child: Text(
          text,
          style: TextStyle(
            color: selected ? Mau.trang : Mau.chu,
            fontWeight: selected ? FontWeight.w700 : FontWeight.w400,
            fontSize: 15,
          ),
        ),
      ),
    ),
  );
}

/// Hình đại diện của một loại: vòng tròn màu theo nhóm + chữ cái đầu (dự án chưa có hình minh họa từng loại).
class LoaiAvatar extends StatelessWidget {
  const LoaiAvatar({super.key, required this.classId, required this.ten, this.nhom, this.size = 52});

  /// Dùng để tra ảnh trong assets/avatars/index.json (qua AvatarScope).
  final String? classId;
  final String ten;
  final String? nhom;
  final double size;
  @override
  Widget build(BuildContext context) {
    final (bg, fg) = switch (nhomNgan(nhom)) {
      'Trái cây' => (const Color(0xFFFFE9B0), const Color(0xFF8A5A00)),
      'Rau lá' => (const Color(0xFFDDF3C4), Mau.xanh),
      _ => (const Color(0xFFE3EDDD), Mau.xanh),
    };
    final chu = Text(
      ten.isEmpty ? '?' : ten.characters.first.toUpperCase(),
      style: TextStyle(fontSize: size * 0.42, fontWeight: FontWeight.w800, color: fg),
    );
    final path = classId == null ? null : AvatarScope.of(context).path(classId!);
    return Container(
      width: size,
      height: size,
      alignment: Alignment.center,
      decoration: BoxDecoration(color: bg, shape: BoxShape.circle),
      child: path == null
          ? chu
          : Padding(
              padding: EdgeInsets.all(size * 0.12),
              child: Image.asset(
                path,
                key: ValueKey('avatar_$classId'),
                fit: BoxFit.contain,
                semanticLabel: ten,
                errorBuilder: (_, _, _) => chu,
              ),
            ),
    );
  }
}

/// Thanh tỉ lệ ngang.
class Thanh extends StatelessWidget {
  const Thanh({super.key, required this.tiLe, required this.mau, this.nen = Mau.thanhNhat, this.cao = 14});
  final double tiLe;
  final Color mau, nen;
  final double cao;
  @override
  Widget build(BuildContext context) => ClipRRect(
    borderRadius: BorderRadius.circular(cao),
    child: LinearProgressIndicator(
      value: tiLe.isNaN ? 0 : tiLe.clamp(0, 1),
      minHeight: cao,
      color: mau,
      backgroundColor: nen,
    ),
  );
}

/// Hình tròn trang trí.
class Tron extends StatelessWidget {
  const Tron(this.size, this.color, {super.key});
  final double size;
  final Color color;
  @override
  Widget build(BuildContext context) => Container(
    width: size,
    height: size,
    decoration: BoxDecoration(color: color, shape: BoxShape.circle),
  );
}

/// Nút lớn bo tròn: đặc (filled) hoặc viền.
class NutLon extends StatelessWidget {
  const NutLon(
    this.text, {
    super.key,
    required this.onPressed,
    this.bg = Mau.xanh,
    this.fg = Mau.trang,
    this.vien,
    this.icon,
    this.coChu = 16,
  });
  final String text;
  final double coChu;
  final VoidCallback? onPressed;
  final Color bg, fg;
  final Color? vien;
  final IconData? icon;
  @override
  Widget build(BuildContext context) => SizedBox(
    height: 56,
    child: TextButton(
      onPressed: onPressed,
      style: TextButton.styleFrom(
        backgroundColor: vien == null ? bg : Colors.transparent,
        foregroundColor: fg,
        disabledBackgroundColor: Mau.vien,
        shape: StadiumBorder(side: vien == null ? BorderSide.none : BorderSide(color: vien!, width: 2)),
        textStyle: TextStyle(fontFamily: kFont, fontSize: coChu, fontWeight: FontWeight.w700),
        padding: const EdgeInsets.symmetric(horizontal: 14),
      ),
      child: Row(
        mainAxisSize: MainAxisSize.min,
        children: [
          if (icon != null) ...[Icon(icon, size: 20), const SizedBox(width: 8)],
          Flexible(child: Text(text, overflow: TextOverflow.ellipsis)),
        ],
      ),
    ),
  );
}

/// Đầu trang có nút quay lại (nền màu, bo góc dưới).
class DauTrang extends StatelessWidget {
  const DauTrang({super.key, required this.title, required this.bg, required this.fg, required this.child});
  final String title;
  final Color bg, fg;
  final Widget child;
  @override
  Widget build(BuildContext context) => Container(
    decoration: BoxDecoration(
      color: bg,
      borderRadius: const BorderRadius.vertical(bottom: Radius.circular(40)),
    ),
    clipBehavior: Clip.antiAlias,
    child: SafeArea(
      bottom: false,
      child: Padding(
        padding: const EdgeInsets.fromLTRB(8, 8, 20, 24),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Row(
              children: [
                IconButton(
                  tooltip: 'Quay lại',
                  icon: Icon(Icons.arrow_back_ios_new, color: fg),
                  onPressed: () => Navigator.of(context).maybePop(),
                ),
                Expanded(
                  child: Text(
                    title,
                    style: TextStyle(color: fg, fontSize: 20, fontWeight: FontWeight.w700),
                  ),
                ),
              ],
            ),
            Padding(padding: const EdgeInsets.only(left: 12), child: child),
          ],
        ),
      ),
    ),
  );
}
