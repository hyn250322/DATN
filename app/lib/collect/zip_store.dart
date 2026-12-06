import 'dart:convert';
import 'dart:io';
import 'dart:typed_data';

/// Ghi tệp zip kiểu "store" (không nén; ảnh JPEG vốn đã nén) với CRC32, tên UTF-8. Ghi lần lượt ra đĩa, không giữ cả zip
/// trong bộ nhớ. Không hỗ trợ zip64: tổng > 4 GB hoặc > 65535 tệp thì báo lỗi.
class ZipEntry {
  const ZipEntry(this.name, this.data);
  final String name;
  final Uint8List data;
}

final Uint32List _crcTable = () {
  final t = Uint32List(256);
  for (var n = 0; n < 256; n++) {
    var c = n;
    for (var k = 0; k < 8; k++) {
      c = (c & 1) != 0 ? 0xEDB88320 ^ (c >> 1) : c >> 1;
    }
    t[n] = c;
  }
  return t;
}();

int crc32(List<int> data) {
  var c = 0xFFFFFFFF;
  for (final x in data) {
    c = _crcTable[(c ^ x) & 0xFF] ^ (c >> 8);
  }
  return c ^ 0xFFFFFFFF;
}

class _Written {
  _Written(this.name, this.crc, this.size, this.offset);
  final List<int> name;
  final int crc;
  final int size;
  final int offset;
}

class ZipWriter {
  ZipWriter(File out, {DateTime? time}) : _f = out.openSync(mode: FileMode.write), _time = time ?? DateTime.now();
  final RandomAccessFile _f;
  final DateTime _time;
  final _written = <_Written>[];
  var _offset = 0;

  int get _dosTime => (_time.hour << 11) | (_time.minute << 5) | (_time.second ~/ 2);
  int get _dosDate => ((_time.year - 1980) << 9) | (_time.month << 5) | _time.day;

  void _put(BytesBuilder h) {
    final bytes = h.takeBytes();
    _f.writeFromSync(bytes);
    _offset += bytes.length;
  }

  static void _u16(BytesBuilder b, int v) => b.add([v & 0xFF, (v >> 8) & 0xFF]);
  static void _u32(BytesBuilder b, int v) => b.add([v & 0xFF, (v >> 8) & 0xFF, (v >> 16) & 0xFF, (v >> 24) & 0xFF]);

  void add(ZipEntry e) {
    final name = utf8.encode(e.name);
    final crc = crc32(e.data);
    if (_offset + 30 + name.length + e.data.length > 0xFFFFFFFF || _written.length >= 0xFFFF) {
      throw StateError('zip quá lớn (cần zip64)');
    }
    final h = BytesBuilder();
    _u32(h, 0x04034b50);
    _u16(h, 20); // version needed
    _u16(h, 0x0800); // cờ: tên UTF-8
    _u16(h, 0); // store
    _u16(h, _dosTime);
    _u16(h, _dosDate);
    _u32(h, crc);
    _u32(h, e.data.length);
    _u32(h, e.data.length);
    _u16(h, name.length);
    _u16(h, 0);
    h.add(name);
    final at = _offset;
    _put(h);
    _f.writeFromSync(e.data);
    _offset += e.data.length;
    _written.add(_Written(name, crc, e.data.length, at));
  }

  void close() {
    final start = _offset;
    final c = BytesBuilder();
    for (final w in _written) {
      _u32(c, 0x02014b50);
      _u16(c, 20); // version made by
      _u16(c, 20);
      _u16(c, 0x0800);
      _u16(c, 0);
      _u16(c, _dosTime);
      _u16(c, _dosDate);
      _u32(c, w.crc);
      _u32(c, w.size);
      _u32(c, w.size);
      _u16(c, w.name.length);
      _u16(c, 0); // extra
      _u16(c, 0); // comment
      _u16(c, 0); // disk
      _u16(c, 0); // internal attr
      _u32(c, 0); // external attr
      _u32(c, w.offset);
      c.add(w.name);
    }
    final cd = c.takeBytes();
    _f.writeFromSync(cd);
    _offset += cd.length;
    final e = BytesBuilder();
    _u32(e, 0x06054b50);
    _u16(e, 0);
    _u16(e, 0);
    _u16(e, _written.length);
    _u16(e, _written.length);
    _u32(e, cd.length);
    _u32(e, start);
    _u16(e, 0);
    _put(e);
    _f.closeSync();
  }
}
