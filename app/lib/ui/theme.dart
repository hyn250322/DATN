import 'package:flutter/material.dart';

/// Bảng màu theo thiết kế bản 2.
abstract final class Mau {
  static const xanh = Color(0xFF0F5132); // chủ đạo
  static const nhan = Color(0xFFC6F15C); // nhấn
  static const vang = Color(0xFFFFC83D);
  static const nen = Color(0xFFF2F7EE);
  static const xanhVua = Color(0xFF1E6B47); // hình trang trí trên nền xanh
  static const chu = Color(0xFF13241B); // chữ đậm
  static const chuPhu = Color(0xFF55655B);
  static const vien = Color(0xFFCFDCCB);
  static const trang = Colors.white;
  static const thanhNhat = Color(0xFFE3EDDD); // nền thanh tiến độ
  static const hongNen = Color(0xFFFDDCC8); // đầu trang "chưa chắc"
  static const hongDam = Color(0xFFF9B79C);
  static const doTuoi = Color(0xFFC0391B);
  static const nauDam = Color(0xFF5C1A0B);
  static const cam = Color(0xFFF08A4B); // cột loại thứ hai khi so sánh
  static const ca = Color(0xFFE5533D); // hình quả trang trí
}

const String kFont = 'BeVietnamPro';

ThemeData appTheme() {
  final base = ThemeData(
    useMaterial3: true,
    fontFamily: kFont,
    colorScheme: ColorScheme.fromSeed(seedColor: Mau.xanh, primary: Mau.xanh, surface: Mau.nen),
    scaffoldBackgroundColor: Mau.nen,
  );
  return base.copyWith(
    textTheme: base.textTheme.apply(bodyColor: Mau.chu, displayColor: Mau.chu, fontFamily: kFont),
    inputDecorationTheme: InputDecorationTheme(
      filled: true,
      fillColor: Mau.trang,
      contentPadding: const EdgeInsets.symmetric(horizontal: 20, vertical: 14),
      border: OutlineInputBorder(
        borderRadius: BorderRadius.circular(40),
        borderSide: const BorderSide(color: Mau.vien),
      ),
      enabledBorder: OutlineInputBorder(
        borderRadius: BorderRadius.circular(40),
        borderSide: const BorderSide(color: Mau.vien),
      ),
    ),
  );
}

/// Kiểu chữ dùng nhiều lần.
abstract final class Chu {
  static const tieuDe = TextStyle(fontSize: 34, fontWeight: FontWeight.w800, color: Mau.chu, height: 1.1);
  static const ten = TextStyle(fontSize: 20, fontWeight: FontWeight.w700, color: Mau.chu);
  static const phu = TextStyle(fontSize: 14, color: Mau.chuPhu);
  static const nho = TextStyle(fontSize: 12, color: Mau.chuPhu);
  static const dam = TextStyle(fontSize: 16, fontWeight: FontWeight.w700, color: Mau.chu);
}
