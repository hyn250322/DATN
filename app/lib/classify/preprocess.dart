import 'dart:math' as math;
import 'dart:typed_data';

import 'package:image/image.dart' as img;

import '../core/model_config.dart';

/// Tiền xử lý khớp lúc huấn luyện: Resize cạnh ngắn (Pillow BICUBIC) -> center crop -> /255 -> mean/std.
/// Không dùng copyResize của gói image vì hàm đó không khử răng cưa khi thu nhỏ, khác Pillow.
/// Tệp này không import Flutter để tool/dump_tensors.dart chạy được bằng `dart run`.

class ImageDecodeError implements Exception {
  @override
  String toString() => 'Không đọc được ảnh';
}

const int _precisionBits = 32 - 8 - 2; // PRECISION_BITS trong Resample.c của Pillow

double _bicubic(double x) {
  const a = -0.5;
  if (x < 0) x = -x;
  if (x < 1) return ((a + 2) * x - (a + 3)) * x * x + 1;
  if (x < 2) return (((x - 5) * x + 8) * x - 4) * a;
  return 0;
}

class _Coeffs {
  _Coeffs(this.ksize, this.start, this.count, this.k);
  final int ksize;
  final Int32List start;
  final Int32List count;
  final Int32List k;
}

_Coeffs _coeffs(int inSize, int outSize) {
  final scale = inSize / outSize;
  final filterScale = math.max(scale, 1.0);
  final support = 2.0 * filterScale;
  final ksize = support.ceil() * 2 + 1;
  final start = Int32List(outSize);
  final count = Int32List(outSize);
  final k = Int32List(outSize * ksize);
  final w = Float64List(ksize);
  final one = (1 << _precisionBits).toDouble();
  final ss = 1.0 / filterScale;
  for (var xx = 0; xx < outSize; xx++) {
    final center = (xx + 0.5) * scale;
    var xmin = (center - support + 0.5).toInt();
    if (xmin < 0) xmin = 0;
    var xmax = (center + support + 0.5).toInt();
    if (xmax > inSize) xmax = inSize;
    final n = xmax - xmin;
    var ww = 0.0;
    for (var x = 0; x < n; x++) {
      w[x] = _bicubic((x + xmin - center + 0.5) * ss);
      ww += w[x];
    }
    for (var x = 0; x < n; x++) {
      final v = (ww != 0 ? w[x] / ww : w[x]) * one;
      k[xx * ksize + x] = (v < 0 ? -0.5 + v : 0.5 + v).toInt();
    }
    start[xx] = xmin;
    count[xx] = n;
  }
  return _Coeffs(ksize, start, count, k);
}

int _clip8(int v) {
  final x = v >> _precisionBits;
  return x < 0 ? 0 : (x > 255 ? 255 : x);
}

/// Resize RGB 8 bit (3 byte/điểm ảnh) theo đúng hai lượt ngang rồi dọc của Pillow.
Uint8List resizeBicubicRgb(Uint8List src, int w, int h, int outW, int outH) {
  if (src.length != w * h * 3) throw ArgumentError('kích thước đệm ảnh sai');
  if (w == outW && h == outH) return src;
  final half = 1 << (_precisionBits - 1);

  final cy = _coeffs(h, outH);
  final firstRow = cy.start[0];
  final lastRow = cy.start[outH - 1] + cy.count[outH - 1];
  final rows = lastRow - firstRow;

  // Lượt ngang, chỉ các dòng mà lượt dọc cần
  Uint8List tmp;
  if (w == outW) {
    tmp = Uint8List.sublistView(src, firstRow * w * 3, lastRow * w * 3);
  } else {
    final cx = _coeffs(w, outW);
    tmp = Uint8List(rows * outW * 3);
    var o = 0;
    for (var y = 0; y < rows; y++) {
      final row = (y + firstRow) * w * 3;
      for (var xx = 0; xx < outW; xx++) {
        var s0 = half, s1 = half, s2 = half;
        var p = row + cx.start[xx] * 3;
        final kOff = xx * cx.ksize;
        final n = cx.count[xx];
        for (var x = 0; x < n; x++) {
          final c = cx.k[kOff + x];
          s0 += src[p] * c;
          s1 += src[p + 1] * c;
          s2 += src[p + 2] * c;
          p += 3;
        }
        tmp[o] = _clip8(s0);
        tmp[o + 1] = _clip8(s1);
        tmp[o + 2] = _clip8(s2);
        o += 3;
      }
    }
  }
  if (h == outH) return tmp;

  // Lượt dọc
  final stride = outW * 3;
  final out = Uint8List(outH * stride);
  var o = 0;
  for (var yy = 0; yy < outH; yy++) {
    final kOff = yy * cy.ksize;
    final n = cy.count[yy];
    final base = (cy.start[yy] - firstRow) * stride;
    for (var i = 0; i < stride; i++) {
      var s = half;
      var p = base + i;
      for (var y = 0; y < n; y++) {
        s += tmp[p] * cy.k[kOff + y];
        p += stride;
      }
      out[o++] = _clip8(s);
    }
  }
  return out;
}

/// int(round(x)) của Python: làm tròn nửa về số chẵn.
int pythonRound(double x) {
  final f = x.floorToDouble();
  final d = x - f;
  if (d < 0.5) return f.toInt();
  if (d > 0.5) return f.toInt() + 1;
  return f.toInt().isEven ? f.toInt() : f.toInt() + 1;
}

/// (rộng, cao) như torchvision Resize(size) với size là một số.
(int, int) resizedSize(int w, int h, int size) {
  final short = math.min(w, h);
  final long = math.max(w, h);
  final newLong = (size * long / short).toInt();
  return w <= h ? (size, newLong) : (newLong, size);
}

/// Giải mã -> xoay EXIF -> RGB 8 bit.
(Uint8List, int, int) decodeRgb(Uint8List bytes, {required bool exifRotate}) {
  img.Image? im;
  try {
    im = img.decodeImage(bytes);
  } catch (_) {
    throw ImageDecodeError();
  }
  if (im == null) throw ImageDecodeError();
  if (exifRotate) im = img.bakeOrientation(im);
  if (im.format != img.Format.uint8 || im.numChannels != 3 || im.hasPalette) {
    im = im.convert(format: img.Format.uint8, numChannels: 3, noAnimation: true);
  }
  return (im.getBytes(order: img.ChannelOrder.rgb), im.width, im.height);
}

/// RGB 8 bit đã giải mã -> tensor float32 theo layout của model.
Float32List tensorFromRgb(Uint8List rgb, int w, int h, PreprocessSpec spec) {
  final (rw, rh) = resizedSize(w, h, spec.resizeShort);
  final resized = resizeBicubicRgb(rgb, w, h, rw, rh);
  final size = spec.imgSize;
  final top = pythonRound((rh - size) / 2.0);
  final left = pythonRound((rw - size) / 2.0);

  // Tính theo float32 như torch: x/255, trừ mean, chia std.
  final f = Float32List(1);
  double f32(double v) {
    f[0] = v;
    return f[0];
  }

  final lut = List.generate(3, (c) {
    final mean = f32(spec.mean[c]), std = f32(spec.std[c]);
    return Float32List.fromList(List.generate(256, (v) => f32(f32(f32(v / 255.0) - mean) / std)));
  });

  final out = Float32List(size * size * 3);
  for (var y = 0; y < size; y++) {
    var p = ((top + y) * rw + left) * 3;
    for (var x = 0; x < size; x++) {
      for (var c = 0; c < 3; c++) {
        final idx = spec.nchw ? c * size * size + y * size + x : (y * size + x) * 3 + c;
        out[idx] = lut[c][resized[p + c]];
      }
      p += 3;
    }
  }
  return out;
}

Float32List preprocessBytes(Uint8List bytes, PreprocessSpec spec) {
  final (rgb, w, h) = decodeRgb(bytes, exifRotate: spec.exifRotate);
  return tensorFromRgb(rgb, w, h, spec);
}
