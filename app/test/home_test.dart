import 'dart:async';

import 'package:flutter/material.dart';

import 'dart:io';

import 'package:flutter_test/flutter_test.dart';
import 'package:image/image.dart' as img;
import 'package:image_picker/image_picker.dart';
import 'package:rau_cu_qua/classify/decision.dart';
import 'package:rau_cu_qua/screens/shell.dart';
import 'package:rau_cu_qua/ui/theme.dart';

import 'fakes.dart';

Future<void> pumpShell(WidgetTester t, AppShell shell) async {
  await t.binding.setSurfaceSize(const Size(800, 2400));
  addTearDown(() => t.binding.setSurfaceSize(null));
  await t.pumpWidget(MaterialApp(theme: appTheme(), home: shell));
  await t.pumpAndSettle();
}

void main() {
  testWidgets('trang chủ: nút chụp/thư viện, vòng "hôm nay" theo câu trung tính, các tab', (t) async {
    final s = fakeServices(now: () => DateTime(2026, 11, 12, 9));
    await s.intake.add(classId: '1', gam: 150);
    await s.intake.add(classId: '22', gam: 100);
    await s.intake.add(classId: '3', gam: 200); // khoai tây: ghi lại nhưng không cộng vào mức 400 g (CSDL)
    await pumpShell(t, AppShell(services: s));
    expect(find.text('Chụp ảnh'), findsOneWidget);
    expect(find.text('Thư viện'), findsOneWidget);
    expect(find.text('Không cần mạng · ${s.config.classOrder.length} loại'), findsOneWidget);
    expect((t.widget(find.byKey(const Key('tong_hom_nay'))) as Text).textSpan!.toPlainText(), '250 / 400 g');
    expect((t.widget(find.byKey(const Key('vong_phan_tram'))) as Text).data, '63%');
    expect(
      find.text('Bằng 63% mức tham chiếu WHO (ít nhất 400 g rau và trái cây mỗi ngày, người trưởng thành).'),
      findsOneWidget,
    );
    expect(find.textContaining('Còn '), findsNothing); // không nói "còn thiếu"

    await t.tap(find.byKey(const Key('o_tim')));
    await t.pumpAndSettle();
    expect(find.text('Gõ có dấu hoặc không dấu'), findsOneWidget);
    await t.tap(find.text('Xếp hạng').last);
    await t.pumpAndSettle();
    expect(find.text('Loại nào nhiều nhất trong 100 g ăn được?'), findsOneWidget);
    await t.tap(find.text('Lịch sử').last);
    await t.pumpAndSettle();
    expect(find.text('Chưa có lần nhận diện nào.'), findsOneWidget);
  });

  testWidgets('trang chủ (debug, có kho thu thập): có nút thu thập và tên phiên đang mở', (t) async {
    final c = MemoryCollectStore()..settings['phien_chup'] = '2026-11-12_cho-a';
    await pumpShell(t, AppShell(services: fakeServices(collect: c)));
    expect(find.text('Thu thập (debug) · Đang thu thập: 2026-11-12_cho-a'), findsOneWidget);
  });

  testWidgets('ô So sánh mở màn so sánh hai loại có số liệu', (t) async {
    await pumpShell(t, AppShell(services: fakeServices()));
    await t.tap(find.text('So sánh'));
    await t.pumpAndSettle();
    expect(find.text('So sánh hai loại'), findsOneWidget);
    expect(find.text('Chạm để đổi'), findsNWidgets(2));
  });

  testWidgets('đang thu thập: ẩn "Thư viện", ảnh camera vào bộ thu thập, ảnh thư viện thì không; không đặt resize', (
    t,
  ) async {
    final dir = Directory.systemTemp.createTempSync('chon_anh_');
    addTearDown(() {
      try {
        dir.deleteSync(recursive: true);
      } on FileSystemException {
        // Windows
      }
    });
    final f = File('${dir.path}/a.jpg')..writeAsBytesSync(img.encodeJpg(img.Image(width: 8, height: 8)));
    final picker = FakePicker(XFile(f.path));
    final c = MemoryCollectStore()..settings['phien_chup'] = '2026-12-05_cho-a';
    final s = fakeServices(
      collect: c,
      result: const Decision(
        [Candidate('8', 'bắp cải', 0.999), Candidate('1', 'cà chua', 1e-4), Candidate('2', 'cà rốt', 1e-5)],
        0.999,
        Muc.nhan,
      ),
    );
    await pumpShell(t, AppShell(services: s, picker: picker));
    expect(find.text('Thư viện'), findsNothing);
    expect(find.byKey(const Key('chi_camera')), findsOneWidget);

    final st = t.state<AppShellState>(find.byType(AppShell));
    // chup() chỉ xong khi màn kết quả đóng: gọi không chờ, cho I/O thật chạy, rồi mới đóng màn kết quả.
    // Vòng quay "đang xử lý" chạy liên tục nên không dùng pumpAndSettle; bơm khung xen I/O thật cho tới khi điều kiện
    // đúng (tối đa ~20 s, máy chậm khi chạy cả bộ test).
    Future<void> choDen(bool Function() dk) async {
      for (var i = 0; i < 200 && !dk(); i++) {
        await t.runAsync(() => Future<void>.delayed(const Duration(milliseconds: 50)));
        await t.pump(const Duration(milliseconds: 50));
      }
    }

    final ketQua = find.text('Kết quả nhận diện');
    unawaited(st.chup(ImageSource.gallery));
    await choDen(() => ketQua.evaluate().isNotEmpty);
    expect(ketQua, findsOneWidget);
    expect(c.rows, isEmpty, reason: 'ảnh thư viện không vào bộ thu thập');
    await t.tap(find.byTooltip('Quay lại'));
    await choDen(() => ketQua.evaluate().isEmpty);
    unawaited(st.chup(ImageSource.camera));
    await choDen(() => c.rows.isNotEmpty && ketQua.evaluate().isNotEmpty);
    expect(c.rows.length, 1);
    expect(c.rows.single['dinh_dang'], 'jpeg');
    expect(picker.goi.every((g) => g.maxWidth == null && g.maxHeight == null && g.imageQuality == null), isTrue);
  });
}

class GoiChon {
  GoiChon(this.source, this.maxWidth, this.maxHeight, this.imageQuality);
  final ImageSource source;
  final double? maxWidth, maxHeight;
  final int? imageQuality;
}

class FakePicker extends ImagePicker {
  FakePicker(this.file);
  final XFile file;
  final goi = <GoiChon>[];
  @override
  Future<XFile?> pickImage({
    required ImageSource source,
    double? maxWidth,
    double? maxHeight,
    int? imageQuality,
    CameraDevice preferredCameraDevice = CameraDevice.rear,
    bool requestFullMetadata = true,
  }) async {
    goi.add(GoiChon(source, maxWidth, maxHeight, imageQuality));
    return file;
  }

  @override
  Future<LostDataResponse> retrieveLostData() async => LostDataResponse.empty();
}
