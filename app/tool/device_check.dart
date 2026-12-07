// Kiểm tra trên điện thoại thật, không có màn hình: nạp model, logits trên tensor/ảnh do Python chuẩn bị, độ trễ, SQLite.
// Đầu vào: `python src/device_check.py` chép vào <getApplicationSupportDirectory>/device_check/ bằng `adb shell run-as`
// (chỉ APK debug). Android 15 không cho app đọc tệp adb đẩy vào Android/data của nó.
// Kết quả: <getApplicationSupportDirectory>/device_check_out/, in "DEVICE_CHECK_DONE" ra logcat khi xong.
import 'dart:convert';
import 'dart:io';

import 'package:flutter/foundation.dart';
import 'package:flutter/services.dart';
import 'package:flutter/widgets.dart';
import 'package:image/image.dart' as img;
import 'package:path_provider/path_provider.dart';
import 'package:rau_cu_qua/classify/classifier.dart';
import 'package:rau_cu_qua/classify/preprocess.dart';
import 'package:rau_cu_qua/classify/decision.dart';
import 'package:rau_cu_qua/core/model_config.dart';
import 'package:rau_cu_qua/history/history_db.dart';
import 'package:rau_cu_qua/nutrition/nutrition_repo.dart';
import 'package:rau_cu_qua/nutrition/open_db.dart';

bool _eq(List<int> a, List<int> b) {
  if (a.length != b.length) return false;
  for (var i = 0; i < a.length; i++) {
    if (a[i] != b[i]) return false;
  }
  return true;
}

/// Chế độ chỉ đo trễ (chạy được ở bản release, không cần run-as): đầu vào tự sinh, kết quả in ra logcat.
/// Nội dung ảnh không ảnh hưởng thời gian suy luận của model này (shape cố định).
Future<void> _chiDoTre() async {
  final out = <String, Object?>{'che_do': kProfileMode ? 'profile' : (kReleaseMode ? 'release' : 'debug')};
  try {
    final cfg = ModelConfig.parse(
      await rootBundle.loadString('assets/model/model_config.json'),
      await rootBundle.loadString('assets/model/labels.csv'),
    );
    var sw = Stopwatch()..start();
    final clf = await Classifier.load(cfg);
    out['nap_model_ms'] = _ms(sw);
    final s = cfg.preprocess.imgSize;
    final t0 = Float32List(3 * s * s);
    for (var i = 0; i < t0.length; i++) {
      t0[i] = ((i * 7919) % 1000) / 500.0 - 1.0;
    }
    for (var i = 0; i < 5; i++) {
      await clf.logits(t0);
    }
    final tre = <double>[];
    for (var i = 0; i < 50; i++) {
      sw = Stopwatch()..start();
      await clf.logits(t0);
      tre.add(_ms(sw));
    }
    out['tre_ms'] = tre;
    // Toàn bộ đường đi của app (giải mã JPEG + tiền xử lý + suy luận + quyết định) trên ảnh 4000x3000 tự sinh.
    final big = img.Image(width: 4000, height: 3000);
    for (final px in big) {
      px.r = px.x % 256;
      px.g = px.y % 256;
      px.b = (px.x + px.y) % 256;
    }
    final jpg = img.encodeJpg(big, quality: 90);
    final full = <double>[];
    for (var i = 0; i < 5; i++) {
      sw = Stopwatch()..start();
      await clf.classifyBytes(jpg);
      full.add(_ms(sw));
    }
    out['toan_bo_4000x3000_ms'] = full;
    out['jpeg_byte'] = jpg.length;
    await clf.close();
  } catch (e, st) {
    out['loi'] = '$e\n$st';
  }
  debugPrint('DEVICE_LATENCY ${jsonEncode(out)}');
  debugPrint('DEVICE_CHECK_DONE ${out.containsKey('loi') ? 'LOI' : 'OK'}');
}

Float32List _readTensor(File f) => Float32List.view(Uint8List.fromList(f.readAsBytesSync()).buffer);

double _ms(Stopwatch s) => s.elapsedMicroseconds / 1000;

Future<void> main() async {
  WidgetsFlutterBinding.ensureInitialized();
  runApp(const SizedBox.shrink());
  final base = await getApplicationSupportDirectory();
  if (!File('${base.path}/device_check/manifest.json').existsSync()) {
    await _chiDoTre();
    return;
  }
  final dir = Directory('${base.path}/device_check');
  final outDir = Directory('${base.path}/device_check_out')..createSync(recursive: true);
  final out = <String, Object?>{
    'che_do': kProfileMode ? 'profile' : (kReleaseMode ? 'release' : 'debug'),
    'he_dieu_hanh': Platform.operatingSystemVersion,
    'so_cpu': Platform.numberOfProcessors,
  };
  try {
    final m = jsonDecode(File('${dir.path}/manifest.json').readAsStringSync()) as Map<String, dynamic>;
    final cfg = ModelConfig.parse(
      await rootBundle.loadString('assets/model/model_config.json'),
      await rootBundle.loadString('assets/model/labels.csv'),
    );
    var sw = Stopwatch()..start();
    final clf = await Classifier.load(cfg); // kiểm tra kiểu và shape vào/ra theo config, sai thì ném lỗi
    out['nap_model_ms'] = _ms(sw);
    out['tep_mo_hinh'] = cfg.tepMoHinh;

    final logits = <String, List<double>>{};
    final tienXuLy = <String, double>{};
    for (final it in (m['muc'] as List).cast<Map<String, dynamic>>()) {
      final ten = it['ten'] as String;
      final f = File('${dir.path}/${it['tep']}');
      Float32List t;
      if (it['loai'] == 'tensor') {
        t = _readTensor(f);
      } else {
        final bytes = f.readAsBytesSync();
        sw = Stopwatch()..start();
        t = preprocessBytes(bytes, cfg.preprocess);
        tienXuLy[ten] = _ms(sw);
        File('${outDir.path}/dev_$ten.bin').writeAsBytesSync(Uint8List.sublistView(t));
      }
      logits[ten] = (await clf.logits(t)).toList();
    }
    out['logits'] = logits;
    // Chế độ 3 mức đúng như app: decide() với T, t_cao, t_thap trong config.
    out['muc'] = {for (final e in logits.entries) e.key: decide(e.value, cfg).muc.name};
    out['tien_xu_ly_ms'] = tienXuLy;

    // Độ trễ: đúng đường app dùng (Classifier.logits qua IsolateInterpreter), không gồm tiền xử lý.
    final t0 = _readTensor(File('${dir.path}/${m['tensor_do_tre']}'));
    for (var i = 0; i < (m['khoi_dong'] as int); i++) {
      await clf.logits(t0);
    }
    final tre = <double>[];
    for (var i = 0; i < (m['so_lan_do'] as int); i++) {
      sw = Stopwatch()..start();
      await clf.logits(t0);
      tre.add(_ms(sw));
    }
    out['tre_ms'] = tre;
    await clf.close();

    final q = await openNutritionQuery();
    final sql = <String, Object?>{};
    for (final s in (m['sql'] as List).cast<Map<String, dynamic>>()) {
      sql[s['ten'] as String] = await q(s['sql'] as String, (s['args'] as List).cast<Object?>());
    }
    out['sql'] = sql;
    final repo = NutritionRepo(q);
    final tim = <String, List<String>>{};
    for (final k in (m['tim'] as List).cast<String>()) {
      tim[k] = (await repo.searchByName(k)).map((h) => h.classId).toList();
    }
    out['tim'] = tim;
    final the = <String, Object?>{};
    for (final id in (m['the'] as List).cast<String>()) {
      final c = await repo.card(id);
      the[id] = {
        'ten_viet': c.tenViet,
        'ten_goi_khac': c.tenGoiKhac,
        'co_du_lieu': c.coDuLieu,
        'chat': {for (final r in c.rows) r.chat: r.giaTriGoc},
        'nguon': [for (final n in c.nguon) '${n.maSo}|${n.url}|${n.ngayTruyCap}'],
      };
    }
    out['the'] = the;
    out['khuyen_nghi'] = (await repo.recommendations())
        .map((r) => '${r.toChuc}: ${r.moTa}; loai_tru ${r.loaiTru.keys.toList()..sort()}')
        .toList();

    // Lịch sử: sqflite thật, CSDL + ảnh trong thư mục riêng (không đụng lịch sử của app).
    final hDir = Directory('${base.path}/device_check_lich_su');
    if (hDir.existsSync()) hDir.deleteSync(recursive: true);
    hDir.createSync();
    final h = await openHistoryRepo(baseDir: hDir.path);
    final anh = File('${dir.path}/val_0.jpg').readAsBytesSync();
    const d1 = Decision(
      [Candidate('8', 'bắp cải', 0.9999), Candidate('22', 'thanh long', 1e-5), Candidate('10', 'súp lơ trắng', 1e-6)],
      0.9999,
      Muc.nhan,
    );
    const d2 = Decision(
      [Candidate('2', 'cà rốt', 0.243), Candidate('18', 'chuối', 0.125), Candidate('20', 'xoài', 0.121)],
      0.243,
      Muc.tuChoi,
    );
    await h.add(bytes: anh, tenTep: 'val_0.jpg', decision: d1, phienBanModel: cfg.version);
    await h.add(bytes: anh, tenTep: 'b.png', decision: d2, phienBanModel: cfg.version);
    final l = await h.list();
    final ls = <String, Object?>{
      'so_muc': l.length,
      'thu_tu_id': l.map((e) => e.id).toList(),
      'chap_nhan': l.map((e) => e.decision.accepted).toList(),
      'top3_muc_cu': l.last.decision.top3.map((c) => '${c.classId}:${c.confidence}').toList(),
      'msp': l.map((e) => e.decision.msp).toList(),
      'goc_sha_bang': _eq(l.last.anhGoc.readAsBytesSync(), anh),
      'nho_byte': l.map((e) => e.anhNho.existsSync() ? e.anhNho.lengthSync() : -1).toList(),
      'duoi_goc': l.map((e) => e.anhGoc.path.split('.').last).toList(),
      'phien_ban': l.first.phienBanModel,
    };
    await h.delete(l.first);
    ls['sau_xoa_1'] = (await h.list()).length;
    ls['tep_muc_xoa_con'] = l.first.anhGoc.existsSync() || l.first.anhNho.existsSync();
    await h.clear();
    ls['sau_xoa_het'] = (await h.list()).length;
    ls['thu_muc_anh_con'] = Directory('${hDir.path}/lich_su').existsSync();
    out['lich_su'] = ls;

    // Xếp hạng (SQL thật) và năng lượng trong danh sách tra cứu.
    out['xep_hang'] = {
      for (final c in await repo.danhMucChat())
        c.ma: [for (final r in await repo.ranking(c.ma)) '${r.classId}:${r.giaTriGoc}'],
    };
    out['kcal_tra_cuu'] = {for (final h in await repo.searchByName('')) h.classId: h.kcalGoc};

    // Rau quả hôm nay: bảng an_uong thật (CSDL riêng của bộ kiểm tra).
    final iDir = Directory('${base.path}/device_check_an_uong');
    if (iDir.existsSync()) iDir.deleteSync(recursive: true);
    iDir.createSync();
    final ir = await openIntakeRepo(baseDir: iDir.path);
    await ir.add(classId: '1', gam: 150, lichSuId: 3);
    await ir.add(classId: '22', gam: 100.5);
    out['an_uong'] = {
      'tong_hom_nay': await ir.tongNgay(),
      'theo_lich_su': (await ir.theoLichSu()).map((k, v) => MapEntry('$k', v)),
    };
  } catch (e, st) {
    out['loi'] = '$e\n$st';
  }
  File('${outDir.path}/device_result.json').writeAsStringSync(jsonEncode(out));
  debugPrint('DEVICE_CHECK_DONE ${out.containsKey('loi') ? 'LOI' : 'OK'}');
}
