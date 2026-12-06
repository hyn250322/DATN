import 'dart:typed_data';

import 'zip_store.dart' show crc32;

/// Xóa sạch thư mục GPS trong EXIF của JPEG (đoạn APP1) và PNG (chunk eXIf), sửa trực tiếp trên byte (không mã hóa lại
/// ảnh, giữ Orientation). Mọi giá trị GPS bị ghi 0 và số mục của GPS IFD thành 0; PNG được tính lại CRC của chunk.
/// Trả về (bản sao đã xóa, có GPS hay không). Định dạng khác (vd. HEIC) / không có EXIF / không có GPS: bản sao nguyên
/// vẹn, false. HEIC do src/ingest_own.py xử lý khi nhập.
(Uint8List, bool) stripGps(Uint8List src) {
  final b = Uint8List.fromList(src);
  if (_isPng(b)) return (b, _stripPng(b));
  if (b.length < 4 || b[0] != 0xFF || b[1] != 0xD8) return (b, false);
  var p = 2;
  var found = false;
  while (p + 4 <= b.length && b[p] == 0xFF) {
    final marker = b[p + 1];
    if (marker == 0xDA || marker == 0xD9) break; // bắt đầu dữ liệu ảnh / hết ảnh
    final len = (b[p + 2] << 8) | b[p + 3];
    final seg = p + 4;
    if (marker == 0xE1 &&
        len >= 8 &&
        seg + 6 <= b.length &&
        String.fromCharCodes(b.sublist(seg, seg + 4)) == 'Exif' &&
        b[seg + 4] == 0 &&
        b[seg + 5] == 0) {
      found = _stripTiff(b, seg + 6, p + 2 + len) || found;
    }
    p += 2 + len;
  }
  return (b, found);
}

const _pngSig = [0x89, 0x50, 0x4E, 0x47, 0x0D, 0x0A, 0x1A, 0x0A];

bool _isPng(Uint8List b) => b.length >= 8 && [for (var i = 0; i < 8; i++) b[i] == _pngSig[i]].every((x) => x);

/// PNG: chunk = độ dài (4, big endian) + loại (4) + dữ liệu + CRC (4, trên loại + dữ liệu). eXIf chứa TIFF như JPEG.
bool _stripPng(Uint8List b) {
  var p = 8, found = false;
  while (p + 12 <= b.length) {
    final len = (b[p] << 24) | (b[p + 1] << 16) | (b[p + 2] << 8) | b[p + 3];
    final type = String.fromCharCodes(b.sublist(p + 4, p + 8));
    final data = p + 8, end = data + len;
    if (end + 4 > b.length) break;
    if (type == 'eXIf' && _stripTiff(b, data, end)) {
      found = true;
      final c = crc32(b.sublist(p + 4, end));
      b.setRange(end, end + 4, [(c >> 24) & 0xFF, (c >> 16) & 0xFF, (c >> 8) & 0xFF, c & 0xFF]);
    }
    if (type == 'IEND') break;
    p = end + 4;
  }
  return found;
}

const _typeSize = {1: 1, 2: 1, 3: 2, 4: 4, 5: 8, 6: 1, 7: 1, 8: 2, 9: 4, 10: 8, 11: 4, 12: 8};

bool _stripTiff(Uint8List b, int tiff, int end) {
  if (tiff + 8 > end) return false;
  final le = b[tiff] == 0x49 && b[tiff + 1] == 0x49; // "II" little endian, "MM" big endian
  if (!le && !(b[tiff] == 0x4D && b[tiff + 1] == 0x4D)) return false;
  int u16(int o) => le ? b[o] | (b[o + 1] << 8) : (b[o] << 8) | b[o + 1];
  int u32(int o) => le
      ? b[o] | (b[o + 1] << 8) | (b[o + 2] << 16) | (b[o + 3] << 24)
      : (b[o] << 24) | (b[o + 1] << 16) | (b[o + 2] << 8) | b[o + 3];
  bool inRange(int o, int n) => o >= tiff && o + n <= end;

  final ifd0 = tiff + u32(tiff + 4);
  if (!inRange(ifd0, 2)) return false;
  final n0 = u16(ifd0);
  int? gps;
  for (var i = 0; i < n0; i++) {
    final e = ifd0 + 2 + 12 * i;
    if (!inRange(e, 12)) return false;
    if (u16(e) == 0x8825) gps = tiff + u32(e + 8);
  }
  if (gps == null || !inRange(gps, 2)) return false;
  final n = u16(gps);
  for (var i = 0; i < n; i++) {
    final e = gps + 2 + 12 * i;
    if (!inRange(e, 12)) break;
    final size = (_typeSize[u16(e + 2)] ?? 1) * u32(e + 4);
    if (size > 4) {
      final off = tiff + u32(e + 8);
      if (inRange(off, size)) b.fillRange(off, off + size, 0);
    }
    b.fillRange(e, e + 12, 0);
  }
  b[gps] = 0;
  b[gps + 1] = 0; // số mục = 0
  return true;
}
