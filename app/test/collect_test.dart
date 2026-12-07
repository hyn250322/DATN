import 'dart:convert';
import 'dart:io';
import 'dart:typed_data';

import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:image/image.dart' as img;
import 'package:rau_cu_qua/classify/decision.dart';
import 'package:rau_cu_qua/collect/collect_repo.dart';
import 'package:rau_cu_qua/collect/exif_gps.dart';
import 'package:rau_cu_qua/collect/zip_store.dart';
import 'package:rau_cu_qua/core/model_config.dart';
import 'package:rau_cu_qua/screens/collect_screen.dart';

class MemoryStore implements CollectStore {
  final rows = <Map<String, Object?>>[];
  final settings = <String, String>{};
  var _next = 1;
  @override
  Future<int> insert(Map<String, Object?> row) async {
    final id = _next++;
    rows.add({...row, 'id': id});
    return id;
  }

  @override
  Future<void> update(int id, Map<String, Object?> values) async {
    final i = rows.indexWhere((r) => r['id'] == id);
    rows[i] = {...rows[i], ...values};
  }

  @override
  Future<List<Map<String, Object?>>> all() async => List.of(rows);
  @override
  Future<String?> getSetting(String key) async => settings[key];
  @override
  Future<void> setSetting(String key, String? value) async =>
      value == null ? settings.remove(key) : settings[key] = value;
}

/// Đọc zip kiểu store (đủ để kiểm tra tệp do ZipWriter ghi): tên -> byte, kèm kiểm tra CRC.
Map<String, Uint8List> readZip(Uint8List z) {
  final out = <String, Uint8List>{};
  final bd = ByteData.sublistView(z);
  var p = 0;
  while (bd.getUint32(p, Endian.little) == 0x04034b50) {
    expect(bd.getUint16(p + 8, Endian.little), 0, reason: 'store');
    final crc = bd.getUint32(p + 14, Endian.little);
    final size = bd.getUint32(p + 18, Endian.little);
    final nl = bd.getUint16(p + 26, Endian.little);
    final el = bd.getUint16(p + 28, Endian.little);
    final name = utf8.decode(z.sublist(p + 30, p + 30 + nl));
    final data = z.sublist(p + 30 + nl + el, p + 30 + nl + el + size);
    expect(crc32(data), crc, reason: name);
    out[name] = data;
    p += 30 + nl + el + size;
  }
  final eocd = z.length - 22;
  expect(bd.getUint32(eocd, Endian.little), 0x06054b50);
  expect(bd.getUint16(eocd + 10, Endian.little), out.length);
  return out;
}

Uint8List jpegWithGps() {
  final im = img.Image(width: 64, height: 32);
  for (final px in im) {
    px.r = px.x * 4;
    px.g = px.y * 8;
    px.b = 100;
  }
  im.exif.imageIfd['Orientation'] = img.IfdValueShort(6);
  im.exif.gpsIfd['GPSLatitudeRef'] = img.IfdValueAscii('N');
  im.exif.gpsIfd['GPSLatitude'] = img.IfdValueRational(1045, 100);
  return img.encodeJpg(im, quality: 90);
}

const dec = Decision(
  [Candidate('8', 'bắp cải', 0.99), Candidate('9', 'súp lơ xanh', 0.005), Candidate('1', 'cà chua', 0.001)],
  0.99,
  Muc.tuChoi,
);

void main() {
  final cfg = ModelConfig.parse(
    File('assets/model/model_config.json').readAsStringSync(),
    File('assets/model/labels.csv').readAsStringSync(),
  );
  late Directory tmp;
  setUp(() => tmp = Directory.systemTemp.createTempSync('thu_thap_'));
  tearDown(() {
    try {
      tmp.deleteSync(recursive: true);
    } on FileSystemException {
      // Windows: tệp còn bị giữ
    }
  });

  test('tên phiên: ngày + chữ không dấu; tên thư mục bỏ ký tự cấm', () {
    expect(slugPhien('Chợ  Thủ Đức!', DateTime(2026, 11, 2)), '2026-11-02_cho-thu-duc');
    expect(slugPhien('  ', DateTime(2026, 1, 9)), '2026-01-09_phien');
    expect(tenThuMuc('cái cốc / đỏ: "to"'), 'cái cốc đỏ to');
  });

  test('quy tắc nhãn: mít/sầu riêng chỉ nguyên quả hoặc múi; ngoài phạm vi cần mô tả', () {
    final l = cfg.labels;
    final mit = l.entries.firstWhere((e) => e.value == 'mít').key;
    expect(kiemTraNhan(null, 'khac', '', l), isNotNull);
    expect(kiemTraNhan('1', null, '', l), isNotNull);
    expect(kiemTraNhan('1', 'khac', '', l), isNull);
    expect(kiemTraNhan(mit, 'cat_lat', '', l), contains('nguyên quả hoặc múi'));
    expect(kiemTraNhan(mit, 'mui', '', l), isNull);
    expect(kiemTraNhan(kOos, 'khac', ' ', l), contains('mô tả'));
    expect(kiemTraNhan(kOos, 'khac', 'cái cốc', l), isNull);
    expect(kiemTraNhan('999', 'khac', '', l), isNotNull);
  });

  test('xóa GPS trên byte: hết GPS, giữ Orientation và điểm ảnh, cùng độ dài', () {
    final src = jpegWithGps();
    final before = img.decodeJpg(src)!;
    expect(before.exif.gpsIfd.isEmpty, isFalse, reason: 'ảnh thử phải có GPS');
    final (out, had) = stripGps(src);
    expect(had, isTrue);
    expect(out.length, src.length);
    final after = img.decodeJpg(out)!;
    expect(after.exif.gpsIfd.isEmpty, isTrue);
    // gói image tự xoay theo Orientation khi giải mã: ảnh 64x32 + Orientation 6 -> 32x64, chứng tỏ thẻ còn nguyên.
    expect([before.width, before.height], [32, 64]);
    expect([after.width, after.height], [32, 64]);
    expect(after.getBytes(), before.getBytes());
    expect(stripGps(Uint8List.fromList([1, 2, 3])).$2, isFalse);
    final png = img.encodePng(img.Image(width: 2, height: 2));
    expect(stripGps(png).$1, png);
  });

  test('zip: CRC32 đúng giá trị chuẩn, tên UTF-8, đọc lại đủ', () {
    expect(crc32(ascii.encode('123456789')), 0xCBF43926);
    final f = File('${tmp.path}/a.zip');
    final w = ZipWriter(f, time: DateTime(2026, 11, 11, 10, 0));
    w.add(ZipEntry('ngoai_pham_vi/p/cái cốc/x.jpg', Uint8List.fromList([1, 2, 3])));
    w.add(ZipEntry('b.csv', Uint8List.fromList(utf8.encode('a,b'))));
    w.close();
    final z = readZip(f.readAsBytesSync());
    expect(z.keys, ['ngoai_pham_vi/p/cái cốc/x.jpg', 'b.csv']);
    expect(z['b.csv'], utf8.encode('a,b'));
  });

  test('thu thập: cần phiên, lưu mọi ảnh, chưa ghi nhãn thì không xuất, xuất đúng cấu trúc ingest_own', () async {
    var t = DateTime(2026, 11, 12, 9, 0, 0);
    final repo = CollectRepo(
      MemoryStore(),
      Directory('${tmp.path}/tt'),
      now: () => t = t.add(const Duration(seconds: 1)),
    );
    expect(() => repo.add(bytes: jpegWithGps(), tenTep: 'a.jpg', decision: dec, modelVersion: 'v'), throwsStateError);
    expect(await repo.batDau('Chợ A'), '2026-11-12_cho-a');
    final a = await repo.add(bytes: jpegWithGps(), tenTep: 'IMG_1.JPG', decision: dec, modelVersion: '0.1.0-tam');
    final b = await repo.add(bytes: jpegWithGps(), tenTep: 'b.jpg', decision: dec, modelVersion: '0.1.0-tam');
    expect(a.tep.readAsBytesSync(), jpegWithGps(), reason: 'lưu nguyên byte');
    expect(CollectRepo.thongKe(await repo.all()).chuaGhiNhan, 2);
    expect(() => repo.export(Directory('${tmp.path}/x')), throwsA(isA<StateError>()));

    await repo.ghiNhan(a, classId: '8', dangAnh: 'nguyen_qua');
    await repo.ghiNhan(b, classId: kOos, dangAnh: 'khac', moTa: 'cái cốc, "đỏ"');
    final st = CollectRepo.thongKe(await repo.all());
    expect(st.theoLoai, {'8': 1, kOos: 1});
    expect(st.theoPhien, {'2026-11-12_cho-a': 2});

    final (f, n, gps) = await repo.export(Directory('${tmp.path}/x'));
    expect((n, gps), (2, 2));
    final z = readZip(f.readAsBytesSync());
    expect(z.keys.toSet(), {
      'trong_pham_vi/8/2026-11-12_cho-a/nguyen_qua/${a.imageId}.jpg',
      'ngoai_pham_vi/2026-11-12_cho-a/cái cốc, đỏ/${b.imageId}.jpg',
      'thu_thap_app.csv',
    });
    for (final k in z.keys.where((k) => k.endsWith('.jpg'))) {
      expect(img.decodeJpg(z[k]!)!.exif.gpsIfd.isEmpty, isTrue, reason: k);
    }
    final raw = z['thu_thap_app.csv']!;
    expect(raw.sublist(0, 3), [0xEF, 0xBB, 0xBF], reason: 'utf-8-sig');
    final lines = utf8.decode(raw.sublist(3)).split('\r\n');
    expect(lines.first, kCotCsv.join(','));
    expect(lines[1], startsWith('${a.imageId},8,,nguyen_qua,2026-11-12_cho-a,'));
    expect(lines[1], endsWith(',8:0.990000|9:0.005000|1:0.001000,0.990000,1,0.1.0-tam,jpeg,'));
    expect(lines[2], contains(',oos,"cái cốc, ""đỏ""",khac,'));
  });

  testWidgets('form nhãn: bắt chọn đủ, ngoài phạm vi bắt mô tả, lưu được', (t) async {
    final store = MemoryStore()..settings['phien_chup'] = '2026-11-12_cho-a';
    final repo = CollectRepo(store, Directory('${tmp.path}/tt'));
    late CollectItem it;
    await t.runAsync(() async {
      it = await repo.add(bytes: jpegWithGps(), tenTep: 'a.jpg', decision: dec, modelVersion: 'v');
    });
    await t.pumpWidget(
      MaterialApp(
        home: Scaffold(
          body: SingleChildScrollView(
            child: LabelForm(repo: repo, item: it, config: cfg),
          ),
        ),
      ),
    );
    expect(find.text('Chọn nhãn đúng.'), findsOneWidget);
    await t.tap(find.byKey(const Key('nhan_dung')));
    await t.pumpAndSettle();
    await t.tap(find.text('Ngoài phạm vi').last);
    await t.pumpAndSettle();
    await t.tap(find.text('Khác').first); // chip dạng ảnh (đứng trước chip lý do loại "Khác")
    await t.pump();
    expect(find.text('Ảnh ngoài phạm vi cần mô tả ngắn.'), findsOneWidget);
    await t.enterText(find.byKey(const Key('mo_ta_oos')), 'cái cốc');
    await t.pump();
    await t.tap(find.text('Lưu nhãn'));
    await t.pumpAndSettle();
    expect(find.text('Đã lưu nhãn.'), findsOneWidget);
    expect(store.rows.single['class_id'], kOos);
    expect(store.rows.single['mo_ta_oos'], 'cái cốc');
    expect(store.rows.single['dang_anh'], 'khac');
  });

  testWidgets('màn thu thập: bắt đầu phiên, đếm theo loại/mục tiêu, chưa ghi nhãn thì khóa nút xuất', (t) async {
    final store = MemoryStore();
    final repo = CollectRepo(store, Directory('${tmp.path}/tt'), now: () => DateTime(2026, 11, 12));
    store.rows.addAll([
      for (var i = 0; i < 3; i++)
        {
          'id': i + 1,
          'image_id': 'APP-$i',
          'tep': 'APP-$i.jpg',
          'phien_chup': '2026-11-11_bep-nha',
          'thoi_gian': '2026-11-11T10:00:00.000',
          'top3': jsonEncode([
            {'class_id': '8', 'ten': 'bắp cải', 'p': 0.9},
          ]),
          'msp': 0.9,
          'chap_nhan': 0,
          'phien_ban_model': 'v',
          'class_id': i < 2 ? '8' : null,
          'dang_anh': i < 2 ? 'nguyen_qua' : null,
        },
    ]);
    await t.binding.setSurfaceSize(const Size(600, 3000));
    addTearDown(() => t.binding.setSurfaceSize(null));
    await t.pumpWidget(
      MaterialApp(
        home: CollectScreen(repo: repo, config: cfg),
      ),
    );
    await t.pumpAndSettle();
    expect(find.text('Đã thu 3 ảnh dùng được, chưa ghi nhãn 1, đã loại 0'), findsOneWidget);
    expect((t.widget(find.byKey(const Key('dem_8'))) as Text).data, '2/$kMucTieuMoiLoai');
    expect((t.widget(find.byKey(const Key('dem_oos'))) as Text).data, '0/$kMucTieuOos');
    expect(find.text('2026-11-11_bep-nha: 3 ảnh'), findsOneWidget);
    final btn = t.widget<ButtonStyleButton>(
      find.ancestor(of: find.text('Xuất zip (ảnh gốc + CSV)'), matching: find.bySubtype<ButtonStyleButton>()),
    );
    expect(btn.onPressed, isNull);
    await t.enterText(find.byKey(const Key('ten_phien')), 'Chợ A');
    await t.tap(find.text('Bắt đầu phiên'));
    await t.pumpAndSettle();
    expect(find.text('Đang thu thập: 2026-11-12_cho-a'), findsOneWidget);
  });

  test('định dạng theo byte đầu tệp; thời gian chụp từ EXIF DateTimeOriginal', () {
    final im = img.Image(width: 8, height: 8);
    im.exif.exifIfd['DateTimeOriginal'] = img.IfdValueAscii('2026:12:05 09:30:15');
    final jpg = img.encodeJpg(im);
    expect(dinhDang(jpg), 'jpeg');
    expect(thoiGianChup(jpg), '2026-12-05T09:30:15');
    expect(thoiGianChup(img.encodeJpg(img.Image(width: 8, height: 8))), isNull);
    final png = img.encodePng(img.Image(width: 2, height: 2));
    expect(dinhDang(png), 'png');
    expect(thoiGianChup(png), isNull);
    final heic = Uint8List.fromList([0, 0, 0, 24, ...'ftypheic'.codeUnits, 0, 0, 0, 0]);
    expect(dinhDang(heic), 'heic');
    expect(dinhDang(Uint8List.fromList([1, 2, 3])), 'khac');
  });

  test('xóa GPS trong chunk eXIf của PNG, CRC của chunk được tính lại', () {
    // TIFF có GPS lấy từ JPEG thật, chèn vào PNG thành chunk eXIf.
    final j = jpegWithGps();
    final s = String.fromCharCodes(j);
    final at = s.indexOf('Exif\u0000\u0000') + 6;
    final segLen = (j[at - 8] << 8) | j[at - 7]; // độ dài đoạn APP1 (tính từ 2 byte độ dài)
    final tiff = j.sublist(at, at - 8 + 2 + segLen);
    final png = img.encodePng(img.Image(width: 4, height: 4));
    Uint8List chunk(String type, List<int> data) {
      final body = [...type.codeUnits, ...data];
      final c = crc32(body);
      final n = data.length;
      return Uint8List.fromList([
        (n >> 24) & 255, (n >> 16) & 255, (n >> 8) & 255, n & 255, ...body, //
        (c >> 24) & 255, (c >> 16) & 255, (c >> 8) & 255, c & 255,
      ]);
    }

    final src = Uint8List.fromList([...png.sublist(0, 33), ...chunk('eXIf', tiff), ...png.sublist(33)]); // sau IHDR
    final (out, had) = stripGps(src);
    expect(had, isTrue);
    expect(out.length, src.length);
    // chunk eXIf trong bản sạch: CRC khớp nội dung mới, nội dung khác bản gốc (GPS đã ghi 0)
    final n = (out[33] << 24) | (out[34] << 16) | (out[35] << 8) | out[36];
    final body = out.sublist(37, 41 + n);
    final crc = (out[41 + n] << 24) | (out[42 + n] << 16) | (out[43 + n] << 8) | out[44 + n];
    expect(String.fromCharCodes(body.sublist(0, 4)), 'eXIf');
    expect(crc, crc32(body));
    expect(body.sublist(4), isNot(tiff));
    expect(img.decodePng(out)!.width, 4); // vẫn là PNG hợp lệ
  });

  test('mít/sầu riêng theo class_id 27, 28 (không theo tên hiển thị)', () {
    final doiTen = {...cfg.labels, '27': 'mít (tên mới)', '28': 'sầu riêng (tên mới)'};
    expect(kiemTraNhan('27', 'cat_lat', '', doiTen), isNotNull);
    expect(kiemTraNhan('28', 'khac', '', doiTen), isNotNull);
    expect(kiemTraNhan('28', 'nguyen_qua', '', doiTen), isNull);
    expect(kCanDangAnh, {'27', '28'});
  });

  testWidgets('xuất zip: hiện số ảnh, đường dẫn trong app và nơi đã chép ra Download/DATN', (t) async {
    final store = MemoryStore()..settings['phien_chup'] = '2026-12-05_cho-a';
    final repo = CollectRepo(store, Directory('${tmp.path}/tt'), now: () => DateTime(2026, 12, 5, 10));
    await t.runAsync(() async {
      final it = await repo.add(bytes: jpegWithGps(), tenTep: 'a.jpg', decision: dec, modelVersion: 'v');
      await repo.ghiNhan(it, classId: '8', dangAnh: 'nguyen_qua');
    });
    File? chep;
    await t.binding.setSurfaceSize(const Size(600, 3200));
    addTearDown(() => t.binding.setSurfaceSize(null));
    await t.pumpWidget(
      MaterialApp(
        home: CollectScreen(
          repo: repo,
          config: cfg,
          exportDir: Directory('${tmp.path}/xuat'),
          luuRaNgoai: (f) async {
            chep = f;
            return 'Download/DATN/${f.uri.pathSegments.last}';
          },
        ),
      ),
    );
    await t.pumpAndSettle();
    await t.tap(find.text('Xuất zip (ảnh gốc + CSV)'));
    for (var i = 0; i < 10; i++) {
      await t.runAsync(() => Future<void>.delayed(const Duration(milliseconds: 100)));
      await t.pump();
    }
    final msg = t.widget<SelectableText>(find.byType(SelectableText)).data!;
    expect(msg, startsWith('Đã xuất 1 ảnh'));
    expect(msg, contains('(xóa GPS ở 1 ảnh)'));
    expect(msg, contains('Trong app: ${tmp.path}'));
    expect(msg, contains('Đã chép ra điện thoại: Download/DATN/thu_thap_20261205_100000.zip'));
    expect(chep!.existsSync(), isTrue);
  });

  test('xuất: ảnh lưu trước CSDL v4 (chưa có dinh_dang) được bổ sung định dạng và thời gian chụp từ tệp', () async {
    final store = MemoryStore()..settings['phien_chup'] = '2026-12-05_sieu-thi';
    final repo = CollectRepo(store, Directory('${tmp.path}/tt'), now: () => DateTime(2026, 12, 5, 17));
    final im = img.Image(width: 8, height: 8);
    im.exif.exifIfd['DateTimeOriginal'] = img.IfdValueAscii('2026:12:05 16:56:50');
    final it = await repo.add(bytes: img.encodeJpg(im), tenTep: 'a.jpg', decision: dec, modelVersion: 'v');
    await repo.ghiNhan(it, classId: kOos, dangAnh: 'khac', moTa: 'khăn');
    store.rows.single
      ..['dinh_dang'] = null
      ..['thoi_gian_chup'] = null; // như dòng cũ trước v4
    final (f, _, _) = await repo.export(Directory('${tmp.path}/x'));
    final csv = utf8.decode(readZip(f.readAsBytesSync())['thu_thap_app.csv']!.sublist(3)).split('\r\n');
    expect(csv[1], endsWith(',jpeg,2026-12-05T16:56:50'));
  });

  test('loại ảnh hỏng: giữ tệp và dòng, không tính thống kê, không vào zip; bỏ loại được; zip cũ bị xóa', () async {
    var t = DateTime(2026, 12, 6, 9);
    final store = MemoryStore()..settings['phien_chup'] = '2026-12-06_cho';
    final repo = CollectRepo(store, Directory('${tmp.path}/tt'), now: () => t = t.add(const Duration(seconds: 1)));
    final a = await repo.add(bytes: jpegWithGps(), tenTep: 'a.jpg', decision: dec, modelVersion: 'v');
    final b = await repo.add(bytes: jpegWithGps(), tenTep: 'b.jpg', decision: dec, modelVersion: 'v');
    await repo.ghiNhan(a, classId: '8', dangAnh: 'nguyen_qua');
    expect(() => repo.loai(b, 'vi_doan_sai'), throwsArgumentError);
    await repo.loai(b, 'mo'); // b chưa ghi nhãn nhưng đã loại -> không chặn xuất
    var st = CollectRepo.thongKe(await repo.all());
    expect((st.tong, st.chuaGhiNhan, st.daLoai), (1, 0, 1));
    expect(b.tep.existsSync(), isTrue, reason: 'không xóa ảnh');
    final x = Directory('${tmp.path}/x');
    final (f1, n1, _) = await repo.export(x);
    expect(n1, 1);
    expect(readZip(f1.readAsBytesSync()).keys.where((k) => k.contains(b.imageId)), isEmpty);
    await repo.boLoai(b);
    st = CollectRepo.thongKe(await repo.all());
    expect((st.tong, st.chuaGhiNhan, st.daLoai), (2, 1, 0));
    await repo.ghiNhan(b, classId: '8', dangAnh: 'nguyen_qua');
    final (f2, n2, _) = await repo.export(x);
    expect(n2, 2);
    expect(f1.existsSync(), isFalse, reason: 'chỉ giữ zip mới nhất');
    expect(x.listSync().length, 1);
    expect(f2.existsSync(), isTrue);
  });

  testWidgets('màn thu thập: lọc chưa ghi nhãn / tất cả / đã loại; mở ảnh để sửa nhãn và loại ảnh', (t) async {
    final store = MemoryStore()..settings['phien_chup'] = '2026-12-06_cho';
    final repo = CollectRepo(store, Directory('${tmp.path}/tt'), now: () => DateTime(2026, 12, 6, 9));
    late CollectItem a;
    await t.runAsync(() async {
      a = await repo.add(bytes: jpegWithGps(), tenTep: 'a.jpg', decision: dec, modelVersion: 'v');
      final b = await repo.add(bytes: jpegWithGps(), tenTep: 'b.jpg', decision: dec, modelVersion: 'v');
      await repo.ghiNhan(b, classId: '8', dangAnh: 'nguyen_qua');
    });
    await t.binding.setSurfaceSize(const Size(600, 4000));
    addTearDown(() => t.binding.setSurfaceSize(null));
    await t.pumpWidget(
      MaterialApp(
        home: CollectScreen(repo: repo, config: cfg),
      ),
    );
    await t.pumpAndSettle();
    expect(
      (t.widget(find.byKey(const Key('tong_thu_thap'))) as Text).data,
      'Đã thu 2 ảnh dùng được, chưa ghi nhãn 1, đã loại 0',
    );
    expect(find.text('Chưa ghi nhãn'), findsWidgets); // chip lọc + tiêu đề dòng của ảnh a
    expect(find.text('8. bắp cải · Nguyên quả'), findsNothing, reason: 'mặc định chỉ hiện ảnh chưa ghi nhãn');
    await t.tap(find.text('Tất cả'));
    await t.pumpAndSettle();
    expect(find.text('8. bắp cải · Nguyên quả'), findsOneWidget, reason: 'ảnh đã ghi nhãn vẫn mở lại để sửa được');

    // mở ảnh a, loại vì mờ
    await t.tap(find.byKey(ValueKey('anh_${a.id}')));
    await t.pumpAndSettle();
    expect(find.text('Loại ảnh này'), findsOneWidget);
    await t.tap(find.text('Mờ / rung'));
    await t.pump();
    await t.tap(find.text('Loại ảnh này'));
    await t.runAsync(() => Future<void>.delayed(const Duration(milliseconds: 50)));
    await t.pumpAndSettle();
    expect(find.byKey(const Key('da_loai')), findsOneWidget);
    expect(store.rows.firstWhere((r) => r['id'] == a.id)['loai_bo'], 'mo');
    await t.pageBack();
    await t.pumpAndSettle();
    expect(
      (t.widget(find.byKey(const Key('tong_thu_thap'))) as Text).data,
      'Đã thu 1 ảnh dùng được, chưa ghi nhãn 0, đã loại 1',
    );
    await t.tap(find.text('Đã loại'));
    await t.pumpAndSettle();
    expect(find.text('Đã loại: Mờ / rung'), findsOneWidget);
  });
}
