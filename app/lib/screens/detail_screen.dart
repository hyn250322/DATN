import 'package:flutter/material.dart';
import 'package:flutter/services.dart';

import '../classify/decision.dart';
import '../main.dart';
import '../nutrition/nutrition_repo.dart';
import '../ui/sao_nguon.dart';
import '../ui/loi_luu_y.dart';
import '../ui/theme.dart';
import '../ui/widgets.dart';
import 'routes.dart';

const String kChuaCoDuLieu = 'chưa có dữ liệu';

/// Thẻ một loại: từ nhận diện (có ảnh, độ tin cậy, gợi ý khác) hoặc từ tra cứu / xếp hạng.
class DetailScreen extends StatefulWidget {
  const DetailScreen({
    super.key,
    required this.services,
    required this.classId,
    this.anh,
    this.nhanTinCay,
    this.goiYKhac = const [],
    this.lichSuId,
    this.phienBanModel,
    this.extra,
  });
  final Services services;
  final String classId;
  final Uint8List? anh;

  /// Vd. "Tin cậy 97%" hoặc "Gợi ý · 2%"; null khi mở từ tra cứu.
  final String? nhanTinCay;
  final List<Candidate> goiYKhac;

  /// Mục lịch sử của lần nhận diện này (để ghi "đã thêm X g").
  final int? lichSuId;

  /// Mở lại từ lịch sử: phiên bản model đã cho kết quả.
  final String? phienBanModel;

  /// Phần thêm ở cuối (ghi nhãn ở chế độ thu thập, chỉ bản debug).
  final Widget? extra;
  @override
  State<DetailScreen> createState() => _DetailScreenState();
}

class _DetailScreenState extends State<DetailScreen> {
  NutritionCard? _card;
  Recommendation? _rec;
  double _homNay = 0;
  String _gamText = '';
  final _gamCtl = TextEditingController();
  Object? _loi;

  Services get s => widget.services;

  @override
  void initState() {
    super.initState();
    // Đọc từ controller (không chỉ onChanged): trên máy thật, bộ gõ có thể cập nhật ô mà không gọi onChanged.
    _gamCtl.addListener(() {
      if (_gamCtl.text != _gamText) setState(() => _gamText = _gamCtl.text);
    });
    _load();
  }

  @override
  void dispose() {
    _gamCtl.dispose();
    super.dispose();
  }

  Future<void> _load() async {
    try {
      final c = await s.nutrition.card(widget.classId);
      final r = await s.nutrition.recommendations();
      final g = await s.intake.tongNgay(null, _boQua(r.isEmpty ? null : r.first));
      if (mounted) {
        setState(() {
          _card = c;
          _rec = r.isEmpty ? null : r.first;
          _homNay = g;
        });
      }
    } on Object catch (e) {
      if (mounted) setState(() => _loi = e);
    }
  }

  Set<String> _boQua(Recommendation? r) => r == null ? const {} : r.loaiTru.keys.toSet();

  /// Lý do loại này không cộng vào mức tham chiếu (null nếu có cộng).
  String? get _lyDoLoaiTru => _rec?.loaiTru[widget.classId];

  Future<void> _them(double g) async {
    await s.intake.add(classId: widget.classId, gam: g, lichSuId: widget.lichSuId);
    s.baoThayDoi();
    final tong = await s.intake.tongNgay(null, _boQua(_rec));
    if (!mounted) return;
    setState(() {
      _homNay = tong;
      _gamText = '';
      _gamCtl.clear();
    });
    ScaffoldMessenger.of(context).showSnackBar(SnackBar(content: Text('Đã thêm ${so1(g)} g vào hôm nay.')));
  }

  Widget _header(NutritionCard c) => Container(
    decoration: const BoxDecoration(
      color: Mau.xanh,
      borderRadius: BorderRadius.vertical(bottom: Radius.circular(40)),
    ),
    clipBehavior: Clip.antiAlias,
    child: Stack(
      children: [
        const Positioned(right: -60, top: -70, child: Tron(200, Mau.nhan)),
        const Positioned(left: -60, bottom: -80, child: Tron(200, Mau.xanhVua)),
        SafeArea(
          bottom: false,
          child: Padding(
            padding: const EdgeInsets.fromLTRB(8, 4, 20, 28),
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                Row(
                  children: [
                    IconButton(
                      tooltip: 'Quay lại',
                      icon: const Icon(Icons.arrow_back_ios_new, color: Mau.trang),
                      onPressed: () => Navigator.of(context).maybePop(),
                    ),
                    Text(
                      widget.anh != null ? 'Kết quả nhận diện' : 'Thông tin loại',
                      style: const TextStyle(color: Mau.trang, fontSize: 18, fontWeight: FontWeight.w700),
                    ),
                  ],
                ),
                const SizedBox(height: 12),
                Row(
                  children: [
                    const SizedBox(width: 12),
                    Transform.rotate(
                      angle: -0.04,
                      child: Container(
                        width: 120,
                        height: 120,
                        decoration: BoxDecoration(
                          color: const Color(0xFFD3DDCD),
                          borderRadius: BorderRadius.circular(30),
                          border: Border.all(color: Mau.trang, width: 5),
                        ),
                        clipBehavior: Clip.antiAlias,
                        child: widget.anh != null
                            ? Image.memory(widget.anh!, fit: BoxFit.cover)
                            : Center(
                                child: LoaiAvatar(classId: widget.classId, ten: c.tenViet, nhom: c.nhom, size: 72),
                              ),
                      ),
                    ),
                    const SizedBox(width: 18),
                    Expanded(
                      child: Column(
                        crossAxisAlignment: CrossAxisAlignment.start,
                        children: [
                          Text(
                            hoaDau(c.tenViet),
                            style: const TextStyle(
                              color: Mau.trang,
                              fontSize: 32,
                              fontWeight: FontWeight.w800,
                              height: 1.1,
                            ),
                          ),
                          if (c.nhom != null)
                            Text(
                              hoaDau(c.nhom!.replaceAll('/', ', ')),
                              style: const TextStyle(color: Color(0xFFDDE8D6), fontSize: 14),
                            ),
                          if (c.tenGoiKhac.isNotEmpty)
                            Text(
                              'Còn gọi là ${c.tenGoiKhac.join(', ')}',
                              style: const TextStyle(color: Color(0xFFDDE8D6), fontSize: 13),
                            ),
                          if (widget.nhanTinCay != null) ...[
                            const SizedBox(height: 8),
                            Pill(widget.nhanTinCay!, icon: Icons.check),
                          ],
                        ],
                      ),
                    ),
                  ],
                ),
              ],
            ),
          ),
        ),
      ],
    ),
  );

  Widget _oSo(NutrientRow r, String nhan, {bool noiBat = false}) => Expanded(
    child: Container(
      height: 112,
      padding: const EdgeInsets.all(10),
      decoration: BoxDecoration(color: noiBat ? Mau.nhan : Mau.trang, borderRadius: BorderRadius.circular(24)),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        mainAxisAlignment: MainAxisAlignment.center,
        children: [
          FittedBox(
            fit: BoxFit.scaleDown,
            alignment: Alignment.centerLeft,
            child: Row(
              mainAxisSize: MainAxisSize.min,
              children: [
                Text(
                  r.giaTriGoc == null ? '–' : (noiBat ? r.giaTriGoc! : '${r.giaTriGoc} ${r.donVi}'),
                  style: TextStyle(fontSize: noiBat ? 30 : 22, fontWeight: FontWeight.w800),
                ),
                SaoNguon(nguon: r.nguon, ghiChu: r.ghiChuNguon),
              ],
            ),
          ),
          Text(nhan, maxLines: 2, style: TextStyle(fontSize: 12, color: noiBat ? Mau.chu : Mau.chuPhu)),
        ],
      ),
    ),
  );

  Widget _dong(NutrientRow r, Color cham) => InkWell(
    key: ValueKey('chat_${r.chat}'),
    onTap: () => moChat(context, s, r.chat),
    child: Padding(
      padding: const EdgeInsets.symmetric(vertical: 6),
      child: Row(
        children: [
          Tron(12, cham),
          const SizedBox(width: 10),
          Expanded(
            child: Text.rich(
              TextSpan(
                text: r.ten,
                children: [
                  if (r.ghiChuChat != null && r.ghiChuChat!.isNotEmpty)
                    TextSpan(text: ' (${r.ghiChuChat})', style: const TextStyle(fontSize: 12)),
                ],
              ),
              style: const TextStyle(fontSize: 16, color: Mau.chuPhu),
            ),
          ),
          Text(
            r.giaTriGoc == null ? '–' : '${r.giaTriGoc} ${r.donVi}',
            style: const TextStyle(fontSize: 16, fontWeight: FontWeight.w700),
          ),
          SaoNguon(nguon: r.nguon, ghiChu: r.ghiChuNguon),
          const Icon(Icons.chevron_right, size: 18, color: Mau.chuPhu),
        ],
      ),
    ),
  );

  static const _mauCham = [Mau.xanh, Mau.vang, Mau.ca, Color(0xFF8FA595), Color(0xFF7A1F12)];

  /// Các chất ngoài ô số lớn, chia theo nhóm của bảng `chat` (thứ tự theo CSDL).
  List<Widget> _nhomChat(NutritionCard c) {
    final out = <Widget>[];
    var i = 0;
    String? nhomTruoc;
    for (final r in c.rows) {
      if (kOSoChinh.contains(r.chat)) continue;
      if (r.nhom != nhomTruoc) {
        if (nhomTruoc != null) out.add(const SizedBox(height: 8));
        out.add(Text(tenNhomChat(r.nhom), style: Chu.dam));
        nhomTruoc = r.nhom;
      }
      out.add(_dong(r, _mauCham[i++ % _mauCham.length]));
    }
    return out;
  }

  Widget _soLieu(NutritionCard c) {
    if (!c.coDuLieu) {
      return const The(
        child: Text('Loại này $kChuaCoDuLieu dinh dưỡng từ Viện Dinh dưỡng.', style: TextStyle(fontSize: 16)),
      );
    }
    final n = c.nguon.isEmpty ? null : c.nguon.first;
    final ten = c.choDoiChieu || c.tenTrenTrang == null ? '' : '"${c.tenTrenTrang}", ';
    return Column(
      children: [
        Row(
          children: [
            _oSo(c.row('nang_luong'), 'kcal / 100 g', noiBat: true),
            for (final ma in kOSoChinh.skip(1)) ...[const SizedBox(width: 8), _oSo(c.row(ma), c.row(ma).ten)],
          ],
        ),
        const SizedBox(height: 14),
        The(
          child: Column(
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              ..._nhomChat(c),
              const SizedBox(height: 6),
              const Text('Dấu "–": trang nguồn không có số liệu cho chất này.', style: Chu.nho),
              const Divider(height: 24),
              if (n != null)
                Text(
                  'Nguồn: Viện Dinh dưỡng, ${ten}mã số ${n.maSo}, tính trên 100 g ăn được. '
                  'Truy cập ${ngayViet(n.ngayTruyCap)}.',
                  style: Chu.nho,
                ),
              if (c.choDoiChieu)
                const Text(
                  'Số liệu chờ đối chiếu nguồn.',
                  style: TextStyle(fontSize: 12, color: Mau.doTuoi, fontWeight: FontWeight.w600),
                ),
              const SizedBox(height: 6),
              const Text(kLuuYSoLieu, key: Key('luu_y_so_lieu'), style: Chu.nho),
            ],
          ),
        ),
      ],
    );
  }

  /// "150 g ≈ 36 kcal, 60 mg vitamin C": phép nhân số liệu 100 g theo số gam, chỉ với chất có số.
  String _quyDoi(NutritionCard c, double g) {
    final p = <String>[];
    final e = c.row('nang_luong'), vc = c.row('vit_c');
    if (e.giaTri != null) p.add('${so1(e.giaTri! * g / 100)} kcal');
    if (vc.giaTri != null) p.add('${so1(vc.giaTri! * g / 100)} ${vc.donVi} vitamin C');
    return p.isEmpty ? '' : '${so1(g)} g ≈ ${p.join(', ')}. ';
  }

  Widget _nhapGam(NutritionCard c) {
    final g = parseGrams(_gamText);
    final hopLe = g != null && g > 0;
    final r = _rec;
    return The(
      color: Mau.xanh,
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          const Text(
            'Bạn ăn khoảng bao nhiêu gam?',
            style: TextStyle(color: Mau.trang, fontSize: 18, fontWeight: FontWeight.w700),
          ),
          const SizedBox(height: 14),
          Row(
            children: [
              Expanded(
                flex: 2,
                child: TextField(
                  key: const Key('nhap_gam'),
                  keyboardType: const TextInputType.numberWithOptions(decimal: true),
                  controller: _gamCtl,
                  style: const TextStyle(fontSize: 20, fontWeight: FontWeight.w600),
                  decoration: const InputDecoration(
                    hintText: '150',
                    hintStyle: TextStyle(color: Mau.vien, fontWeight: FontWeight.w400),
                    suffixText: 'g',
                  ),
                ),
              ),
              const SizedBox(width: 12),
              Expanded(
                flex: 3,
                child: NutLon(
                  'Thêm vào hôm nay',
                  coChu: 14,
                  bg: Mau.nhan,
                  fg: Mau.chu,
                  onPressed: hopLe ? () => _them(g) : null,
                ),
              ),
            ],
          ),
          const SizedBox(height: 10),
          if (_gamText.trim().isNotEmpty && !hopLe)
            const Text('Nhập một số gam lớn hơn 0.', style: TextStyle(color: Mau.nhan)),
          if (hopLe)
            Text(
              _lyDoLoaiTru != null
                  ? '${_quyDoi(c, g)}Hôm nay vẫn là ${so1(_homNay)}'
                        '${r == null ? ' g' : ' / ${so1(r.giaTri)} ${r.donVi}'} rau và trái cây.'
                  : '${_quyDoi(c, g)}Hôm nay sẽ là ${so1(_homNay + g)}'
                        '${r == null ? ' g' : ' / ${so1(r.giaTri)} ${r.donVi}'}.',
              key: const Key('xem_truoc_gam'),
              style: const TextStyle(color: Mau.trang, fontSize: 15),
            ),
          if (_lyDoLoaiTru != null)
            Text(
              _lyDoLoaiTru!,
              key: const Key('khong_tinh_400'),
              style: const TextStyle(color: Mau.trang, fontSize: 14, fontWeight: FontWeight.w600),
            ),
          if (r != null)
            Text(
              'Mức tham chiếu ${r.toChuc}: ${r.moTa.toLowerCase()} (${r.doiTuong}). '
              '${r.nguonUrl == null ? 'Chưa có đường dẫn tài liệu.' : 'Nguồn: ${r.nguonUrl}'} '
              'Đây chỉ là phép cộng và so sánh số học, không phải lời khuyên ăn uống cho cá nhân.',
              style: const TextStyle(color: Color(0xFFCFE0C8), fontSize: 12),
            ),
        ],
      ),
    );
  }

  @override
  Widget build(BuildContext context) {
    final c = _card;
    if (_loi != null) return Scaffold(body: Center(child: Text('Không đọc được dữ liệu: $_loi')));
    if (c == null) {
      return const Scaffold(
        body: Center(child: CircularProgressIndicator(color: Mau.xanh)),
      );
    }
    return AnnotatedRegion<SystemUiOverlayStyle>(
      value: SystemUiOverlayStyle.light,
      child: Scaffold(
        body: ListView(
          padding: EdgeInsets.zero,
          children: [
            _header(c),
            Padding(
              padding: const EdgeInsets.fromLTRB(16, 16, 16, 32),
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.stretch,
                children: [
                  if (widget.goiYKhac.isNotEmpty) ...[
                    Wrap(
                      spacing: 10,
                      runSpacing: 8,
                      crossAxisAlignment: WrapCrossAlignment.center,
                      children: [
                        const Text(
                          'Không đúng?',
                          style: TextStyle(fontWeight: FontWeight.w700, color: Mau.chuPhu),
                        ),
                        for (final g in widget.goiYKhac)
                          ActionChip(
                            backgroundColor: Mau.trang,
                            shape: const StadiumBorder(side: BorderSide(color: Mau.vien)),
                            label: Text('${hoaDau(g.name)} · ${phanTram(g.confidence)}'),
                            onPressed: () => moChiTiet(
                              context,
                              s,
                              g.classId,
                              anh: widget.anh,
                              nhanTinCay: 'Gợi ý · ${phanTram(g.confidence)}',
                              lichSuId: widget.lichSuId,
                              phienBanModel: widget.phienBanModel,
                            ),
                          ),
                      ],
                    ),
                    const SizedBox(height: 14),
                  ],
                  _soLieu(c),
                  const SizedBox(height: 14),
                  _nhapGam(c),
                  const SizedBox(height: 14),
                  NutLon(
                    'So sánh với loại khác',
                    fg: Mau.xanh,
                    vien: Mau.xanh,
                    onPressed: () => moSoSanh(context, s, a: widget.classId),
                  ),
                  if (widget.extra != null) ...[const SizedBox(height: 20), The(child: widget.extra!)],
                  const SizedBox(height: 16),
                  Text(
                    widget.phienBanModel != null
                        ? 'Chỉ mang tính tham khảo, không phải tư vấn y khoa. Kết quả đã lưu, từ model ${widget.phienBanModel}.'
                        : 'Chỉ mang tính tham khảo, không phải tư vấn y khoa. '
                              'Model ${s.config.version}: ${s.config.trangThai}.',
                    style: Chu.nho,
                    textAlign: TextAlign.center,
                  ),
                ],
              ),
            ),
          ],
        ),
      ),
    );
  }
}
