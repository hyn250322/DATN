import 'dart:io';

import 'package:flutter_test/flutter_test.dart';
import 'package:rau_cu_qua/core/don_dep.dart';

void main() {
  late Directory tmp, cache;
  setUp(() {
    tmp = Directory.systemTemp.createTempSync('don_dep_');
    cache = Directory('${tmp.path}/cache')..createSync();
  });
  tearDown(() => tmp.deleteSync(recursive: true));

  const uuid = '18ac96a5-f24b-4882-acbe-4fd9b0000b22';

  test('donTepTam: xóa ảnh camera ở gốc cache và ảnh thư viện trong thư mục uuid; không đụng tệp khác', () async {
    final cam = File('${cache.path}/${uuid}4043550835103544064.jpg')..writeAsBytesSync([1]);
    final dir = Directory('${cache.path}/$uuid')..createSync();
    final chon = File('${dir.path}/IMG_20261205.jpg')..writeAsBytesSync([1]);
    final la = File('${cache.path}/flutter_engine.bin')..writeAsBytesSync([1]);
    final ngoai = File('${tmp.path}/${uuid}1.jpg')..writeAsBytesSync([1]);

    expect(await donTepTam(cam.path, cache), isTrue);
    expect(cam.existsSync(), isFalse);
    expect(await donTepTam(chon.path, cache), isTrue);
    expect(dir.existsSync(), isFalse, reason: 'thư mục uuid rỗng bị xóa theo');
    expect(await donTepTam(la.path, cache), isFalse);
    expect(await donTepTam(ngoai.path, cache), isFalse);
    expect(la.existsSync() && ngoai.existsSync(), isTrue);
  });

  test('donCacheCu: chỉ xóa tệp/thư mục theo mẫu image_picker và cũ hơn ngưỡng', () async {
    final now = DateTime(2026, 12, 5, 12);
    final cu = File('${cache.path}/${uuid}123.jpg')..writeAsBytesSync([1]);
    cu.setLastModifiedSync(now.subtract(const Duration(hours: 3)));
    final moi = File('${cache.path}/${uuid.replaceFirst('1', '2')}456.jpg')..writeAsBytesSync([1]);
    moi.setLastModifiedSync(now.subtract(const Duration(minutes: 5)));
    final dirCu = Directory('${cache.path}/$uuid')..createSync();
    File('${dirCu.path}/a.jpg').writeAsBytesSync([1]);
    final khac = File('${cache.path}/khac.jpg')..writeAsBytesSync([1]);
    khac.setLastModifiedSync(now.subtract(const Duration(days: 3)));

    // thư mục: thời gian sửa là lúc tạo (bây giờ thật) -> dùng now ở tương lai để nó cũng "cũ"
    final n = await donCacheCu(cache, now: DateTime.now().add(const Duration(hours: 2)));
    expect(n, 3); // cu, moi (so với now tương lai), dirCu
    expect(khac.existsSync(), isTrue);

    final cu2 = File('${cache.path}/${uuid}9.jpg')..writeAsBytesSync([1]);
    cu2.setLastModifiedSync(now.subtract(const Duration(minutes: 10)));
    expect(await donCacheCu(cache, now: now), 0, reason: 'chưa quá 1 giờ');
    expect(cu2.existsSync(), isTrue);
  });

  test('giuZipMoiNhat: xóa thu_thap_*.zip cũ, giữ bản mới và tệp khác', () async {
    final d = Directory('${tmp.path}/xuat')..createSync();
    final cu = File('${d.path}/thu_thap_20261205_165756.zip')..writeAsBytesSync([1]);
    final moi = File('${d.path}/thu_thap_20261205_231918.zip')..writeAsBytesSync([1]);
    final khac = File('${d.path}/ghi_chu.txt')..writeAsBytesSync([1]);
    expect(await giuZipMoiNhat(d, moi), 1);
    expect([cu.existsSync(), moi.existsSync(), khac.existsSync()], [false, true, true]);
  });
}
