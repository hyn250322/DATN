import 'dart:io';

import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:rau_cu_qua/classify/decision.dart';
import 'package:rau_cu_qua/history/history_repo.dart';
import 'package:rau_cu_qua/main.dart';
import 'package:rau_cu_qua/screens/compare_screen.dart';
import 'package:rau_cu_qua/screens/detail_screen.dart';
import 'package:rau_cu_qua/screens/history_screen.dart';
import 'package:rau_cu_qua/screens/ranking_screen.dart';
import 'package:rau_cu_qua/screens/reject_screen.dart';
import 'package:rau_cu_qua/screens/search_screen.dart';
import 'package:rau_cu_qua/ui/theme.dart';

import 'fakes.dart';

/// Màn cao để mọi phần nằm trong khung (không cần cuộn khi tìm widget).
Future<void> pump(WidgetTester t, Widget w) async {
  await t.binding.setSurfaceSize(const Size(800, 3000));
  addTearDown(() => t.binding.setSurfaceSize(null));
  await t.pumpWidget(
    MaterialApp(
      theme: appTheme(),
      home: Scaffold(body: w),
    ),
  );
  await t.pumpAndSettle();
}

const top3 = [Candidate('1', 'cà chua', 0.997), Candidate('12', 'ớt', 0.002), Candidate('19', 'cam', 0.001)];

void main() {
  group('chi tiết loại', () {
    testWidgets('cà chua: tên, nhóm, tin cậy, gợi ý khác, 4 ô số và dòng nguồn từ CSDL', (t) async {
      final s = fakeServices();
      await pump(
        t,
        DetailScreen(services: s, classId: '1', nhanTinCay: 'Tin cậy 97%', goiYKhac: top3.skip(1).toList()),
      );
      expect(find.text('Cà chua'), findsOneWidget);
      expect(find.text('Quả, củ dùng làm rau'), findsOneWidget);
      expect(find.text('Tin cậy 97%'), findsOneWidget);
      expect(find.text('Ớt · 0%'), findsOneWidget);
      expect(find.text('24'), findsOneWidget); // năng lượng, ô nổi bật
      expect(find.text('4,7 g'), findsOneWidget);
      expect(find.text('275,2 mg'), findsOneWidget);
      expect(find.textContaining('"Quả cà chua, tươi", mã số 4005'), findsOneWidget);
      expect(find.textContaining('Truy cập 12/11/2026'), findsOneWidget);
      // 21 chất từ bảng chat; trang ghi 0,0 thì hiện "0,0" (vitamin B6, đồng), không hiện "–".
      expect(find.text('0,0 mg'), findsNWidgets(2));
      expect(find.text('–'), findsNothing);
      expect(find.text('Beta-caroten'), findsNothing); // tên + ghi chú nằm chung một dòng chữ
      expect(find.text('Beta-caroten (tiền chất vitamin A)'), findsOneWidget);
      expect(find.text('648 mcg'), findsOneWidget);
      for (final n in ['Vitamin', 'Khoáng chất', 'Khác']) {
        expect(find.text(n), findsOneWidget);
      }
    });

    // CSDL thật (2026-12-08) không còn ô "chờ PDF gốc": giả lập cho sầu riêng bằng queryBienDoi.
    testWidgets('sầu riêng (chờ PDF gốc): không hiện tên lạ trên trang, có dòng chờ đối chiếu', (t) async {
      await pump(
        t,
        DetailScreen(
          services: fakeServices(query: queryBienDoi(choPdf: {'28'})),
          classId: '28',
        ),
      );
      expect(find.textContaining('trò chuyện'), findsNothing);
      expect(find.text('Số liệu chờ đối chiếu nguồn.'), findsOneWidget);
    });

    testWidgets('nhãn: chất trang không có hiện "–", không hiện 0', (t) async {
      await pump(t, DetailScreen(services: fakeServices(), classId: '29'));
      final co = kDb['chat_dinh_duong']!.where((r) => r['class_id'] == '29').length;
      expect(find.text('–'), findsNWidgets(21 - co)); // 13 chất, gồm chất béo
      expect(find.byKey(const ValueKey('chat_vit_e')), findsOneWidget);
      expect(find.text('0 g'), findsNothing);
      expect(find.text('0,0 g'), findsNothing);
    });

    // CSDL thật (2026-12-08) đủ 30 lớp: giả lập mít chưa có số liệu.
    testWidgets('loại chưa có số liệu: không có bảng số', (t) async {
      await pump(
        t,
        DetailScreen(
          services: fakeServices(query: queryBienDoi(boLop: {'27'})),
          classId: '27',
        ),
      );
      expect(find.textContaining('chưa có dữ liệu dinh dưỡng'), findsOneWidget);
      expect(find.text('kcal / 100 g'), findsNothing);
    });

    testWidgets('nhập gam: xem trước quy đổi + tổng hôm nay, thêm thì lưu, sai thì khóa nút', (t) async {
      final store = MemoryIntakeStore();
      final s = fakeServices(intake: store, now: () => DateTime(2026, 11, 12, 9, 40));
      await s.intake.add(classId: '22', gam: 100);
      await pump(t, DetailScreen(services: s, classId: '1', lichSuId: 7));
      await t.enterText(find.byKey(const Key('nhap_gam')), '150');
      await t.pump();
      expect(
        (t.widget(find.byKey(const Key('xem_truoc_gam'))) as Text).data,
        '150 g ≈ 36 kcal, 60 mg vitamin C. Hôm nay sẽ là 250 / 400 g.',
      );
      expect(find.textContaining('không phải lời khuyên ăn uống cho cá nhân'), findsOneWidget);
      await t.tap(find.text('Thêm vào hôm nay'));
      await t.pumpAndSettle();
      expect(store.rows.last, containsPair('gam', 150.0));
      expect(store.rows.last, containsPair('lich_su_id', 7));
      expect(store.rows.last, containsPair('ngay', '2026-11-12'));
      await t.enterText(find.byKey(const Key('nhap_gam')), '0');
      await t.pump();
      expect(find.text('Nhập một số gam lớn hơn 0.'), findsOneWidget);
    });

    testWidgets('khoai tây: vẫn ghi và hiện dinh dưỡng, nhưng không cộng vào mức 400 g', (t) async {
      final store = MemoryIntakeStore();
      final s = fakeServices(intake: store, now: () => DateTime(2026, 11, 12, 9, 40));
      await s.intake.add(classId: '22', gam: 100);
      await s.intake.add(classId: '16', gam: 300); // khoai lang hôm nay: không tính
      await pump(t, DetailScreen(services: s, classId: '3'));
      expect(find.text('96'), findsOneWidget);
      await t.enterText(find.byKey(const Key('nhap_gam')), '150');
      await t.pump();
      expect(
        (t.widget(find.byKey(const Key('xem_truoc_gam'))) as Text).data,
        '150 g ≈ 144 kcal, 15 mg vitamin C. Hôm nay vẫn là 100 / 400 g rau và trái cây.',
      );
      expect((t.widget(find.byKey(const Key('khong_tinh_400'))) as Text).data, contains('không tính vào mức 400 g'));
      await t.tap(find.text('Thêm vào hôm nay'));
      await t.pumpAndSettle();
      expect(store.rows.last, containsPair('class_id', '3'));
      expect(store.rows.last, containsPair('gam', 150.0));
    });

    testWidgets('loại được cộng thì không có dòng "không tính"', (t) async {
      await pump(t, DetailScreen(services: fakeServices(), classId: '1'));
      expect(find.byKey(const Key('khong_tinh_400')), findsNothing);
    });
  });

  testWidgets('từ chối: câu giải thích (số loại từ config), 3 gợi ý, mẹo, nút chụp lại / tìm theo tên', (t) async {
    final s = fakeServices();
    var chupLai = 0, tim = 0;
    await pump(
      t,
      RejectScreen(
        services: s,
        anh: null,
        decision: const Decision(
          [Candidate('19', 'cam', 0.41), Candidate('25', 'ổi', 0.23), Candidate('20', 'xoài', 0.12)],
          0.41,
          Muc.tuChoi,
        ),
        onChupLai: () => chupLai++,
        onTimTheoTen: () => tim++,
      ),
    );
    expect(find.text('Mình chưa chắc đây là gì'), findsOneWidget);
    expect(find.textContaining('không thuộc ${s.config.classOrder.length} loại được hỗ trợ'), findsOneWidget);
    expect(find.text('Cam'), findsOneWidget);
    expect(find.text('41%'), findsOneWidget);
    expect(find.text('Mẹo chụp lại'), findsOneWidget);
    await t.tap(find.text('Chụp lại'));
    await t.tap(find.text('Tìm theo tên'));
    expect((chupLai, tim), (1, 1));
  });

  testWidgets('tra cứu: đếm trong 30 loại, không dấu, tên gọi khác, lọc nhóm, kcal hoặc "Chưa có dữ liệu"', (t) async {
    await pump(
      t,
      SearchScreen(
        services: fakeServices(query: queryBienDoi(boLop: {'27'})),
      ),
    ); // mít giả lập chưa có số
    expect((t.widget(find.byKey(const Key('dem_ket_qua'))) as Text).data, '30 kết quả trong 30 loại');
    await t.enterText(find.byKey(const Key('o_tra_cuu')), 'cai');
    await t.pumpAndSettle();
    expect(find.text('Súp lơ xanh'), findsOneWidget);
    expect(find.text('Còn gọi là bông cải xanh, broccoli'), findsOneWidget);
    expect(find.text('39 kcal'), findsOneWidget);
    expect(find.text('Bắp cải'), findsOneWidget);
    expect(find.text('Chưa có dữ liệu'), findsNothing);
    await t.enterText(find.byKey(const Key('o_tra_cuu')), 'mit');
    await t.pumpAndSettle();
    expect(find.text('Mít'), findsOneWidget);
    expect(find.text('Chưa có dữ liệu'), findsOneWidget);
    await t.enterText(find.byKey(const Key('o_tra_cuu')), 'khom');
    await t.pumpAndSettle();
    expect(find.text('Dứa'), findsOneWidget);
    await t.enterText(find.byKey(const Key('o_tra_cuu')), '');
    await t.pumpAndSettle();
    await t.tap(find.text('Rau lá').first); // chip lọc (đứng trước dòng phụ "Rau lá" của rau muống)
    await t.pumpAndSettle();
    expect((t.widget(find.byKey(const Key('dem_ket_qua'))) as Text).data, '1 kết quả trong 30 loại');
  });

  testWidgets('xếp hạng: danh sách chất theo bảng chat, Vitamin C đầu là ớt 250 mg, chỉ loại có số; đổi sang Kali', (
    t,
  ) async {
    await pump(t, RankingScreen(services: fakeServices()));
    expect((t.widget(find.byKey(const Key('chat_dang_chon'))) as Text).data, 'Vitamin C');
    await t.tap(find.byKey(const Key('chon_chat')));
    await t.pumpAndSettle();
    for (final c in kDb['chat']!) {
      expect(find.byKey(ValueKey('muc_chat_${c['ma']}')), findsOneWidget);
    }
    await t.tapAt(const Offset(10, 10)); // đóng danh sách, không đổi chất
    await t.pumpAndSettle();
    expect((t.widget(find.byKey(const Key('chat_dang_chon'))) as Text).data, 'Vitamin C');
    expect((t.widget(find.byKey(const Key('hang_1'))) as Text).data, 'Ớt');
    expect(find.text('250'), findsOneWidget);
    expect(find.text('88,1 mg'), findsOneWidget); // súp lơ xanh, hạng 2
    expect(find.text('Nhãn'), findsOneWidget);
    expect(find.text('9,6 mg'), findsOneWidget); // thanh long
    expect(find.text('Chôm chôm'), findsNothing); // không có số vitamin C
    await t.tap(find.byKey(const Key('chon_chat')));
    await t.pumpAndSettle();
    await t.ensureVisible(find.byKey(const ValueKey('muc_chat_kali')));
    await t.pumpAndSettle();
    await t.tap(find.byKey(const ValueKey('muc_chat_kali')));
    await t.pumpAndSettle();
    expect((t.widget(find.byKey(const Key('chat_dang_chon'))) as Text).data, 'Kali');
    expect((t.widget(find.byKey(const Key('hang_1'))) as Text).data, 'Sầu riêng');
    expect(find.text('Thanh long'), findsNothing); // không có số kali
  });

  testWidgets('so sánh nhãn – vải: "–" cho chất thiếu, câu tóm tắt chỉ từ số liệu, nguồn có mã số', (t) async {
    await pump(t, CompareScreen(services: fakeServices(), a: '29', b: '30'));
    final thieu = [
      for (final id in ['29', '30']) 21 - kDb['chat_dinh_duong']!.where((r) => r['class_id'] == id).length,
    ];
    expect(find.text('–'), findsNWidgets(thieu[0] + thieu[1])); // chất trang không có, mỗi bên
    expect(find.text('257,1'), findsOneWidget);
    final tt = (t.widget(find.byKey(const Key('tom_tat_so_sanh'))) as Text).textSpan!.toPlainText();
    expect(
      tt,
      'Điểm khác chính: Nhãn cao hơn ở chất đạm, chất bột đường, vitamin C, kali, canxi, kẽm, mangan, natri; '
      'Vải cao hơn ở sắt; gần bằng (chênh dưới 10%): năng lượng, chất xơ, magie, đồng, nước.',
    );
    expect(find.textContaining('"Nhãn, tươi" mã 5035'), findsOneWidget);
  });

  testWidgets('so sánh với loại chưa có số liệu: không kết luận', (t) async {
    await pump(
      t,
      CompareScreen(
        services: fakeServices(query: queryBienDoi(boLop: {'27'})),
        a: '29',
        b: '27',
      ),
    );
    final tt = (t.widget(find.byKey(const Key('tom_tat_so_sanh'))) as Text).textSpan!.toPlainText();
    expect(tt, contains('chưa so sánh được'));
  });

  group('lịch sử', () {
    HistoryEntry e(int id, DateTime t, Decision d) => HistoryEntry(
      id: id,
      thoiGian: t,
      anhGoc: File('khong_co.jpg'),
      anhNho: File('khong_co.jpg'),
      decision: d,
      phienBanModel: 'v',
    );
    final now = DateTime(2026, 11, 12, 10, 0);
    late Services s;
    late MemoryIntakeStore store;

    setUp(() async {
      store = MemoryIntakeStore();
      s = fakeServices(
        now: () => now,
        intake: store,
        history: [
          e(3, DateTime(2026, 11, 12, 9, 42), const Decision(top3, 0.997, Muc.nhan)),
          e(
            2,
            DateTime(2026, 11, 12, 9, 37),
            const Decision(
              [Candidate('19', 'cam', 0.41), Candidate('25', 'ổi', 0.2), Candidate('20', 'xoài', 0.1)],
              0.41,
              Muc.tuChoi,
            ),
          ),
          // tên cũ đã lưu -> hiện tên hiện tại trong labels.csv
          e(
            1,
            DateTime(2026, 11, 11, 18, 15),
            const Decision(
              [
                Candidate('9', 'bông cải xanh', 0.999),
                Candidate('10', 'súp lơ', 0.0005),
                Candidate('1', 'cà chua', 0.0001),
              ],
              0.999,
              Muc.nhan,
            ),
          ),
        ],
      );
      await s.intake.add(classId: '1', gam: 150, lichSuId: 3);
    });

    testWidgets('thống kê hôm nay, nhóm theo ngày, "đã thêm", từ chối, tên theo nhãn hiện tại', (t) async {
      await pump(t, HistoryScreen(services: s, now: () => now));
      expect(find.text('HÔM NAY'), findsOneWidget);
      expect(find.text('HÔM QUA'), findsOneWidget);
      expect(find.text('lần chụp hôm nay'), findsOneWidget);
      expect(find.text('2'), findsOneWidget); // 2 lần chụp hôm nay
      expect(find.text('150 g'), findsOneWidget);
      expect(find.text('09:42 · đã thêm 150 g'), findsOneWidget);
      expect(find.text('09:37 · gần nhất: cam 41%'), findsOneWidget);
      expect(find.text('Từ chối'), findsOneWidget);
      expect(find.text('Súp lơ xanh'), findsOneWidget);
      expect(find.text('Ảnh và lịch sử chỉ lưu trên máy này, không gửi đi đâu.'), findsOneWidget);
    });

    testWidgets('vuốt để xóa có hỏi lại; xóa tất cả', (t) async {
      await pump(t, HistoryScreen(services: s, now: () => now));
      await t.drag(find.text('Cà chua'), const Offset(-600, 0));
      await t.pumpAndSettle();
      expect(find.text('Xóa mục này?'), findsOneWidget);
      await t.tap(find.text('Hủy'));
      await t.pumpAndSettle();
      expect((s.history as FakeHistory).items.length, 3);
      await t.drag(find.text('Cà chua'), const Offset(-600, 0));
      await t.pumpAndSettle();
      await t.tap(find.text('Xóa'));
      await t.pumpAndSettle();
      expect((s.history as FakeHistory).items.length, 2);
      await t.tap(find.text('Xóa tất cả'));
      await t.pumpAndSettle();
      expect(find.text('Xóa toàn bộ 2 mục lịch sử?'), findsOneWidget);
      await t.tap(find.text('Xóa'));
      await t.pumpAndSettle();
      expect(find.text('Chưa có lần nhận diện nào.'), findsOneWidget);
    });
  });
}
