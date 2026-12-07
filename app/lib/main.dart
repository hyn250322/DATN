import 'dart:async';

import 'package:flutter/foundation.dart';
import 'package:flutter/material.dart';
import 'package:flutter/services.dart';

import 'classify/classifier.dart';
import 'collect/collect_repo.dart';
import 'core/cai_dat.dart';
import 'core/model_config.dart';
import 'history/history_db.dart';
import 'history/history_repo.dart';
import 'intake/intake_repo.dart';
import 'nutrition/nutrition_repo.dart';
import 'nutrition/open_db.dart';
import 'screens/shell.dart';
import 'ui/avatars.dart';
import 'ui/theme.dart';

/// Đồng hồ từ lúc vào main(); in `APP_READY <ms>` ra logcat khi model + CSDL đã nạp (để đo thời gian khởi động).
final Stopwatch _khoiDong = Stopwatch();

void main() {
  _khoiDong.start(); // biến cấp cao nhất khởi tạo lười: phải bắt đầu ở đây
  runApp(const App());
}

class Services {
  Services(
    this.config,
    this.classifier,
    this.nutrition,
    this.history,
    this.intake, [
    this.collect,
    this.avatars = AvatarIndex.rong,
    CaiDatRepo? caiDat,
  ]) : caiDat = caiDat ?? CaiDatRepo(MemoryCaiDatStore());
  final CaiDatRepo caiDat;
  final ModelConfig config;
  final Classifier classifier;
  final NutritionRepo nutrition;
  final HistoryRepo history;
  final IntakeRepo intake;

  /// Chế độ thu thập: chỉ có trong bản debug (kDebugMode là hằng số, bản release không chứa phần này).
  final CollectRepo? collect;

  /// assets/avatars/index.json: class_id -> ảnh đại diện.
  final AvatarIndex avatars;

  /// Tăng mỗi khi lịch sử hoặc "rau quả hôm nay" đổi, để các tab tải lại.
  final ValueNotifier<int> thayDoi = ValueNotifier(0);
  void baoThayDoi() => thayDoi.value++;
}

Future<Services> loadServices() async {
  final cfg = ModelConfig.parse(
    await rootBundle.loadString('assets/model/model_config.json'),
    await rootBundle.loadString('assets/model/labels.csv'),
  );
  return Services(
    cfg,
    await Classifier.load(cfg),
    await openNutritionRepo(),
    await openHistoryRepo(),
    await openIntakeRepo(),
    kDebugMode ? await openCollectRepo() : null,
    await AvatarIndex.load(rootBundle),
    await openCaiDatRepo(),
  );
}

class App extends StatefulWidget {
  const App({super.key});
  @override
  State<App> createState() => _AppState();
}

class _AppState extends State<App> {
  // Màn khởi động: logo được nạp sẵn, hiện ít nhất 1 giây kể từ khi logo đã giải mã (không nháy trắng);
  // APP_READY vẫn đo lúc model + CSDL nạp xong.
  final Completer<void> _logoSan = Completer<void>();
  late final Future<Services> _services =
      Future.wait<Object?>([
        loadServices().then((s) {
          debugPrint('APP_READY ${_khoiDong.elapsedMilliseconds}');
          return s;
        }),
        _logoSan.future.then((_) => Future<void>.delayed(const Duration(seconds: 1))),
      ]).then((r) {
        final s = r.first! as Services;
        if (mounted) setState(() => _avatars = s.avatars);
        return s;
      });
  AvatarIndex _avatars = AvatarIndex.rong;

  @override
  void didChangeDependencies() {
    super.didChangeDependencies();
    if (!_logoSan.isCompleted) {
      precacheImage(const AssetImage(kLogo), context).whenComplete(() {
        if (!_logoSan.isCompleted) _logoSan.complete();
      });
    }
  }

  @override
  Widget build(BuildContext context) => MaterialApp(
    title: 'NutriLens',
    theme: appTheme(),
    // Đặt trên Navigator để mọi màn (cả màn mở bằng Navigator.push) đều thấy chỉ mục ảnh đại diện.
    builder: boAvatar(_avatars),
    home: FutureBuilder<Services>(
      future: _services,
      builder: (context, s) {
        if (s.hasError) {
          return Scaffold(
            body: Padding(
              padding: const EdgeInsets.all(24),
              child: Center(child: Text('Không khởi động được: ${s.error}')),
            ),
          );
        }
        if (!s.hasData) {
          return const ManKhoiDong();
        }
        return AppShell(services: s.data!);
      },
    ),
  );
}

/// Logo NutriLens (bản 720 px của assets/branding/logo.png, sinh bởi src/make_branding.py).
const kLogo = 'assets/branding/logo_720.png';

/// Màn khởi động: logo NutriLens trên nền trắng trong lúc nạp model + CSDL.
class ManKhoiDong extends StatelessWidget {
  const ManKhoiDong({super.key});
  @override
  Widget build(BuildContext context) => Scaffold(
    key: const Key('man_khoi_dong'),
    backgroundColor: Mau.trang,
    body: Center(
      child: Column(
        mainAxisSize: MainAxisSize.min,
        children: [
          ConstrainedBox(
            constraints: const BoxConstraints(maxWidth: 320),
            child: FractionallySizedBox(
              widthFactor: 0.72,
              child: Image.asset(kLogo, semanticLabel: 'NutriLens', gaplessPlayback: true),
            ),
          ),
          const SizedBox(height: 28),
          const SizedBox(width: 28, height: 28, child: CircularProgressIndicator(color: Mau.xanh, strokeWidth: 3)),
        ],
      ),
    ),
  );
}
