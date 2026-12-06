import 'package:flutter/foundation.dart';
import 'package:flutter/material.dart';
import 'package:flutter/services.dart';
import 'package:image_picker/image_picker.dart';
import 'package:path_provider/path_provider.dart';

import '../classify/preprocess.dart';
import '../collect/collect_repo.dart';
import '../core/don_dep.dart';
import '../history/history_repo.dart';
import '../main.dart';
import '../ui/theme.dart';
import 'collect_screen.dart';
import 'gioi_thieu_screen.dart';
import 'history_screen.dart';
import 'home_screen.dart';
import 'ranking_screen.dart';
import 'routes.dart';
import 'search_screen.dart';

/// Khung chính: 4 tab (Trang chủ, Tra cứu, Xếp hạng, Lịch sử) + nút chụp ở giữa thanh dưới. Giữ luồng chụp/nhận diện.
class AppShell extends StatefulWidget {
  const AppShell({super.key, required this.services, this.picker});
  final Services services;

  /// Cho test thay trình chọn ảnh; null = image_picker.
  final ImagePicker? picker;
  @override
  State<AppShell> createState() => AppShellState();
}

class AppShellState extends State<AppShell> {
  late final ImagePicker _picker = widget.picker ?? ImagePicker();
  final _timFocus = FocusNode();
  int _tab = 0;
  bool _busy = false;

  Services get s => widget.services;

  @override
  void initState() {
    super.initState();
    _recoverLost();
    // Dọn tệp tạm của image_picker còn sót từ các lần trước (bản thừa: lịch sử/thu thập đã có bản sao riêng).
    getTemporaryDirectory().then(donCacheCu).ignore();
    // Lưu ý khi sử dụng: hiện một lần ở lần mở app đầu tiên.
    WidgetsBinding.instance.addPostFrameCallback((_) {
      if (mounted) hienLuuYLanDau(context, s.caiDat);
    });
  }

  @override
  void dispose() {
    _timFocus.dispose();
    super.dispose();
  }

  void moTab(int i, {bool focusTim = false}) {
    setState(() => _tab = i);
    if (focusTim) WidgetsBinding.instance.addPostFrameCallback((_) => _timFocus.requestFocus());
  }

  /// Android có thể hủy Activity khi mở camera; lấy lại ảnh ở lần mở sau.
  Future<void> _recoverLost() async {
    final LostDataResponse lost;
    try {
      lost = await _picker.retrieveLostData();
    } on Exception {
      return; // không có plugin (vd. test) hoặc nền tảng không hỗ trợ
    }
    // Android hủy Activity chủ yếu khi đang mở camera -> coi ảnh khôi phục là ảnh camera.
    if (!lost.isEmpty && lost.file != null) await _classify(lost.file!, tuCamera: true);
  }

  void _bao(String msg) {
    if (mounted) ScaffoldMessenger.of(context).showSnackBar(SnackBar(content: Text(msg)));
  }

  Future<void> chup(ImageSource source) async {
    try {
      // Không đặt maxWidth/maxHeight/imageQuality: image_picker_android (ImageResizer.resizeImageIfNeeded) khi đó trả đúng
      // tệp gốc camera ghi ra, không mã hóa lại. Ảnh thu thập và tiền xử lý đều dùng byte gốc này.
      final file = await _picker.pickImage(source: source);
      if (file != null) await _classify(file, tuCamera: source == ImageSource.camera);
    } on Exception catch (e) {
      _bao('Không lấy được ảnh: $e');
    }
  }

  Future<void> _classify(XFile file, {required bool tuCamera}) async {
    var xoaTam = false;
    setState(() => _busy = true);
    try {
      final Uint8List bytes = await file.readAsBytes();
      final d = await s.classifier.classifyBytes(bytes);
      // Tệp tạm của camera chỉ xóa sau khi lịch sử đã có bản sao; ảnh thư viện thì bản gốc vẫn còn trong máy.
      xoaTam = !tuCamera;
      HistoryEntry? h;
      try {
        h = await s.history.add(bytes: bytes, tenTep: file.name, decision: d, phienBanModel: s.config.version);
        xoaTam = true;
      } on Exception catch (e) {
        _bao('Không lưu được lịch sử: $e');
      }
      final c = s.collect;
      CollectItem? item;
      // Chỉ ảnh chụp bằng camera mới vào bộ thu thập (thời gian lưu gần thời gian chụp).
      if (kDebugMode && tuCamera && c != null && await c.phienHienTai() != null) {
        try {
          item = await c.add(bytes: bytes, tenTep: file.name, decision: d, modelVersion: s.config.version);
        } on Exception catch (e) {
          _bao('Không lưu được ảnh vào bộ thu thập: $e');
        }
      }
      s.baoThayDoi();
      if (!mounted) return;
      setState(() => _busy = false);
      await moKetQua(
        context,
        s,
        bytes,
        d,
        lichSuId: h?.id,
        extra: item == null ? null : LabelForm(repo: c!, item: item, config: s.config),
        onChupLai: () {
          Navigator.of(context).pop();
          chup(ImageSource.camera);
        },
        onTimTheoTen: () {
          Navigator.of(context).pop();
          moTab(1, focusTim: true);
        },
      );
      s.baoThayDoi();
    } on ImageDecodeError {
      _bao('Không đọc được ảnh này. Hãy thử ảnh JPEG hoặc PNG.');
    } finally {
      if (mounted && _busy) setState(() => _busy = false);
      if (xoaTam) {
        try {
          await donTepTam(file.path, await getTemporaryDirectory());
        } on Exception {
          // dọn tệp tạm thất bại không ảnh hưởng kết quả (vd. test không có plugin)
        }
      }
    }
  }

  @override
  Widget build(BuildContext context) => AnnotatedRegion<SystemUiOverlayStyle>(
    // Trang chủ, Tra cứu: đầu trang xanh -> biểu tượng sáng; Xếp hạng, Lịch sử: nền sáng -> biểu tượng tối.
    value: _tab <= 1 ? SystemUiOverlayStyle.light : SystemUiOverlayStyle.dark,
    child: Scaffold(
      extendBody: true,
      body: Stack(
        children: [
          IndexedStack(
            index: _tab,
            children: [
              HomeScreen(
                services: s,
                onChup: () => chup(ImageSource.camera),
                onThuVien: () => chup(ImageSource.gallery),
                onTim: () => moTab(1, focusTim: true),
                onXepHang: () => moTab(2),
                onThuThap: kDebugMode && s.collect != null
                    ? () => Navigator.of(context)
                          .push(
                            MaterialPageRoute<void>(
                              builder: (_) => CollectScreen(repo: s.collect!, config: s.config),
                            ),
                          )
                          .then((_) => s.baoThayDoi()) // phiên có thể đã bắt đầu/dừng: trang chủ ẩn/hiện "Thư viện"
                    : null,
              ),
              SearchScreen(services: s, focusNode: _timFocus),
              RankingScreen(services: s),
              HistoryScreen(services: s),
            ],
          ),
          if (_busy)
            const ColoredBox(
              color: Color(0x66000000),
              child: Center(child: CircularProgressIndicator(color: Mau.nhan)),
            ),
        ],
      ),
      bottomNavigationBar: ThanhDuoi(tab: _tab, onTab: (i) => moTab(i), onChup: () => chup(ImageSource.camera)),
    ),
  );
}

/// Thanh điều hướng dưới: nền xanh bo tròn, nút chụp tròn màu nhấn ở giữa.
class ThanhDuoi extends StatelessWidget {
  const ThanhDuoi({super.key, required this.tab, required this.onTab, required this.onChup});
  final int tab;
  final ValueChanged<int> onTab;
  final VoidCallback onChup;

  Widget _muc(int i, IconData icon, String label) {
    final on = tab == i;
    final c = on ? Mau.nhan : Mau.trang;
    return Expanded(
      child: InkWell(
        onTap: () => onTab(i),
        child: Semantics(
          selected: on,
          child: Column(
            mainAxisSize: MainAxisSize.min,
            children: [
              Icon(icon, color: c, size: 24),
              const SizedBox(height: 2),
              Text(
                label,
                style: TextStyle(color: c, fontSize: 12, fontWeight: FontWeight.w600),
              ),
            ],
          ),
        ),
      ),
    );
  }

  @override
  Widget build(BuildContext context) => SafeArea(
    child: Container(
      margin: const EdgeInsets.fromLTRB(16, 0, 16, 8),
      height: 68,
      decoration: BoxDecoration(color: Mau.xanh, borderRadius: BorderRadius.circular(34)),
      child: Row(
        children: [
          _muc(0, Icons.home_outlined, 'Trang chủ'),
          _muc(1, Icons.search, 'Tra cứu'),
          Padding(
            padding: const EdgeInsets.symmetric(horizontal: 4),
            child: Material(
              color: Mau.nhan,
              shape: const CircleBorder(),
              child: InkWell(
                customBorder: const CircleBorder(),
                onTap: onChup,
                child: const SizedBox(
                  width: 58,
                  height: 58,
                  child: Icon(Icons.photo_camera_outlined, color: Mau.chu, size: 28, semanticLabel: 'Chụp ảnh'),
                ),
              ),
            ),
          ),
          _muc(2, Icons.bar_chart, 'Xếp hạng'),
          _muc(3, Icons.history, 'Lịch sử'),
        ],
      ),
    ),
  );
}
