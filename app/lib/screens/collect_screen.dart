import 'dart:io';

import 'package:flutter/material.dart';
import 'package:path_provider/path_provider.dart';

import '../collect/collect_repo.dart';
import '../collect/tai_xuong.dart';
import '../core/model_config.dart';
import '../ui/widgets.dart';

/// Ghi nhãn đúng cho một ảnh thu thập (đặt dưới trang kết quả). Chỉ dùng trong bản debug.
class LabelForm extends StatefulWidget {
  const LabelForm({super.key, required this.repo, required this.item, required this.config, this.onSaved});
  final CollectRepo repo;
  final CollectItem item;
  final ModelConfig config;
  final VoidCallback? onSaved;
  @override
  State<LabelForm> createState() => _LabelFormState();
}

class _LabelFormState extends State<LabelForm> {
  late String? _cls = widget.item.classId;
  late String? _dang = widget.item.dangAnh;
  late final _moTa = TextEditingController(text: widget.item.moTaOos);
  bool _saved = false;

  /// Lý do loại đang áp dụng (null = ảnh dùng được) và lý do đang chọn để loại.
  late String? _daLoai = widget.item.loaiBo;
  String? _lyDo;

  @override
  void dispose() {
    _moTa.dispose();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    final labels = widget.config.labels;
    final err = kiemTraNhan(_cls, _dang, _moTa.text, labels);
    final text = Theme.of(context).textTheme;
    return Column(
      crossAxisAlignment: CrossAxisAlignment.stretch,
      children: [
        Text('Thu thập: ghi nhãn đúng (phiên ${widget.item.phienChup})', style: text.titleMedium),
        const Text('Ảnh đã được lưu vào bộ thu thập, kể cả khi app đoán sai.'),
        const SizedBox(height: 8),
        DropdownButtonFormField<String>(
          key: const Key('nhan_dung'),
          initialValue: _cls,
          isExpanded: true,
          decoration: const InputDecoration(labelText: 'Nhãn đúng'),
          items: [
            const DropdownMenuItem(value: kOos, child: Text('Ngoài phạm vi')),
            for (final id in widget.config.classOrder) DropdownMenuItem(value: id, child: Text('$id. ${labels[id]}')),
          ],
          onChanged: (v) => setState(() {
            _cls = v;
            _saved = false;
          }),
        ),
        if (_cls == kOos)
          TextField(
            key: const Key('mo_ta_oos'),
            controller: _moTa,
            decoration: const InputDecoration(labelText: 'Mô tả ngắn (vd. "cái cốc", "quả na")'),
            onChanged: (_) => setState(() => _saved = false),
          ),
        const SizedBox(height: 8),
        const Text('Dạng ảnh'),
        Wrap(
          spacing: 8,
          children: [
            for (final e in kDangAnh.entries)
              ChoiceChip(
                label: Text(e.value),
                selected: _dang == e.key,
                onSelected: (_) => setState(() {
                  _dang = e.key;
                  _saved = false;
                }),
              ),
          ],
        ),
        if (err != null) Text(err, style: TextStyle(color: Theme.of(context).colorScheme.error)),
        const SizedBox(height: 8),
        FilledButton(
          onPressed: err != null
              ? null
              : () async {
                  await widget.repo.ghiNhan(widget.item, classId: _cls!, dangAnh: _dang!, moTa: _moTa.text);
                  if (!mounted) return;
                  setState(() => _saved = true);
                  widget.onSaved?.call();
                },
          child: const Text('Lưu nhãn'),
        ),
        if (_saved) const Text('Đã lưu nhãn.'),
        const Divider(height: 28),
        _phanLoai(context),
      ],
    );
  }

  /// Loại ảnh hỏng: giữ tệp và dòng trên máy, không vào zip, bỏ loại được.
  Widget _phanLoai(BuildContext context) {
    final text = Theme.of(context).textTheme;
    if (_daLoai != null) {
      return Column(
        crossAxisAlignment: CrossAxisAlignment.stretch,
        children: [
          Text(
            'Ảnh này đã bị loại: ${kLyDoLoai[_daLoai] ?? _daLoai}. Ảnh vẫn giữ trên máy nhưng không vào zip.',
            key: const Key('da_loai'),
          ),
          OutlinedButton(
            onPressed: () async {
              await widget.repo.boLoai(widget.item);
              if (!mounted) return;
              setState(() => _daLoai = null);
              widget.onSaved?.call();
            },
            child: const Text('Bỏ loại'),
          ),
        ],
      );
    }
    return Column(
      crossAxisAlignment: CrossAxisAlignment.stretch,
      children: [
        Text('Ảnh hỏng?', style: text.titleSmall),
        const Text(
          'Chỉ loại ảnh không dùng được (mờ, chụp nhầm, trùng). Ảnh app đoán sai thì KHÔNG loại: ghi nhãn đúng ở trên.',
        ),
        Wrap(
          spacing: 8,
          children: [
            for (final e in kLyDoLoai.entries)
              ChoiceChip(
                label: Text(e.value),
                selected: _lyDo == e.key,
                onSelected: (_) => setState(() => _lyDo = e.key),
              ),
          ],
        ),
        OutlinedButton(
          onPressed: _lyDo == null
              ? null
              : () async {
                  await widget.repo.loai(widget.item, _lyDo!);
                  if (!mounted) return;
                  setState(() => _daLoai = _lyDo);
                  widget.onSaved?.call();
                },
          child: const Text('Loại ảnh này'),
        ),
      ],
    );
  }
}

String _moTaNhan(CollectItem it, Map<String, String> labels) {
  if (it.biLoai) return 'Đã loại: ${kLyDoLoai[it.loaiBo] ?? it.loaiBo}';
  if (!it.daGhiNhan) return 'Chưa ghi nhãn';
  final ten = it.classId == kOos ? 'Ngoài phạm vi: ${it.moTaOos}' : '${it.classId}. ${labels[it.classId]}';
  return '$ten · ${kDangAnh[it.dangAnh] ?? it.dangAnh}';
}

/// Màn chế độ thu thập: phiên chụp, thống kê so với mục tiêu, ảnh chưa ghi nhãn, xuất zip. Chỉ dùng trong bản debug.
class CollectScreen extends StatefulWidget {
  const CollectScreen({super.key, required this.repo, required this.config, this.exportDir, this.luuRaNgoai});
  final CollectRepo repo;
  final ModelConfig config;

  /// Chép zip ra Download/DATN; null = MediaStore qua MainActivity.kt (test thay bằng hàm giả).
  final LuuRaNgoai? luuRaNgoai;

  /// Thư mục ghi zip; null = `<support>/xuat`.
  final Directory? exportDir;
  @override
  State<CollectScreen> createState() => _CollectScreenState();
}

class _CollectScreenState extends State<CollectScreen> {
  final _ten = TextEditingController();
  String? _phien;
  List<CollectItem>? _items;
  String? _thongBao;
  bool _dangXuat = false;

  /// Bộ lọc danh sách: chua / tat_ca / da_loai; null = tự chọn (còn ảnh chưa ghi nhãn thì 'chua').
  String? _loc;

  @override
  void initState() {
    super.initState();
    _load();
  }

  @override
  void dispose() {
    _ten.dispose();
    super.dispose();
  }

  Future<void> _load() async {
    final phien = await widget.repo.phienHienTai();
    final items = await widget.repo.all();
    if (mounted) {
      setState(() {
        _phien = phien;
        _items = items;
      });
    }
  }

  Future<void> _xuat() async {
    setState(() {
      _dangXuat = true;
      _thongBao = null;
    });
    try {
      final dir = widget.exportDir ?? Directory('${(await getApplicationSupportDirectory()).path}/xuat');
      final (f, n, gps) = await widget.repo.export(dir);
      final mb = (await f.length()) / (1024 * 1024);
      final dau =
          'Đã xuất $n ảnh, ${mb.toStringAsFixed(1).replaceAll('.', ',')} MB (xóa GPS ở $gps ảnh).\n'
          'Trong app: ${f.path}';
      try {
        final ra = await (widget.luuRaNgoai ?? luuVaoDownload)(f);
        _thongBao =
            '$dau\nĐã chép ra điện thoại: $ra\n'
            'Cắm cáp USB, chọn "Truyền tệp", mở bộ nhớ trong > Download > DATN.';
      } on Exception catch (e) {
        _thongBao = '$dau\nKhông chép được vào Download: $e\nDự phòng: chạy tools\\lay_zip.cmd trên máy tính.';
      }
    } on StateError catch (e) {
      _thongBao = 'Không xuất: ${e.message}';
    } finally {
      if (mounted) setState(() => _dangXuat = false);
    }
  }

  void _openItem(CollectItem it) => Navigator.of(context)
      .push(
        MaterialPageRoute<void>(
          builder: (_) => Scaffold(
            appBar: AppBar(title: Text(it.imageId)),
            body: ListView(
              padding: const EdgeInsets.all(16),
              children: [
                Image.file(it.tep, height: 240, fit: BoxFit.contain),
                Text('App đoán: ${it.decision.top3.first.name} ${phanTram(it.decision.msp)}'),
                const SizedBox(height: 8),
                LabelForm(repo: widget.repo, item: it, config: widget.config, onSaved: _load),
              ],
            ),
          ),
        ),
      )
      .then((_) => _load());

  @override
  Widget build(BuildContext context) {
    final items = _items;
    final text = Theme.of(context).textTheme;
    if (items == null) return const Scaffold(body: Center(child: CircularProgressIndicator()));
    final st = CollectRepo.thongKe(items);
    final labels = widget.config.labels;
    final loc = _loc ?? (st.chuaGhiNhan > 0 ? 'chua' : 'tat_ca');
    final hien = [
      for (final it in items.reversed) // mới nhất trước
        if (loc == 'tat_ca' && !it.biLoai ||
            loc == 'chua' && !it.biLoai && !it.daGhiNhan ||
            loc == 'da_loai' && it.biLoai)
          it,
    ];
    return Scaffold(
      appBar: AppBar(title: const Text('Thu thập ảnh (debug)')),
      body: ListView(
        padding: const EdgeInsets.all(16),
        children: [
          if (_phien != null) ...[
            Text('Đang thu thập: $_phien', style: text.titleMedium),
            const Text('Mọi ảnh nhận diện sẽ được lưu vào bộ thu thập.'),
            OutlinedButton(
              onPressed: () async {
                await widget.repo.dung();
                await _load();
              },
              child: const Text('Dừng thu thập'),
            ),
          ] else ...[
            TextField(
              key: const Key('ten_phien'),
              controller: _ten,
              decoration: const InputDecoration(labelText: 'Tên phiên chụp (vd. chợ A, bếp nhà)'),
            ),
            FilledButton(
              onPressed: () async {
                if (_ten.text.trim().isEmpty) return;
                await widget.repo.batDau(_ten.text);
                await _load();
              },
              child: const Text('Bắt đầu phiên'),
            ),
          ],
          const Divider(),
          Text(
            'Đã thu ${st.tong} ảnh dùng được, chưa ghi nhãn ${st.chuaGhiNhan}, đã loại ${st.daLoai}',
            key: const Key('tong_thu_thap'),
            style: text.titleMedium,
          ),
          const Text('Chạm vào ảnh để sửa nhãn hoặc loại ảnh hỏng.'),
          Wrap(
            spacing: 8,
            children: [
              for (final (k, v) in [('chua', 'Chưa ghi nhãn'), ('tat_ca', 'Tất cả'), ('da_loai', 'Đã loại')])
                ChoiceChip(label: Text(v), selected: loc == k, onSelected: (_) => setState(() => _loc = k)),
            ],
          ),
          if (hien.isEmpty) const Padding(padding: EdgeInsets.all(8), child: Text('Không có ảnh nào.')),
          for (final it in hien)
            ListTile(
              key: ValueKey('anh_${it.id}'),
              contentPadding: EdgeInsets.zero,
              leading: ClipRRect(
                borderRadius: BorderRadius.circular(8),
                child: SizedBox(
                  width: 52,
                  height: 52,
                  child: Image.file(
                    it.tep,
                    fit: BoxFit.cover,
                    cacheWidth: 160,
                    errorBuilder: (_, _, _) => const Icon(Icons.image_not_supported_outlined),
                  ),
                ),
              ),
              title: Text(_moTaNhan(it, labels)),
              subtitle: Text(
                'app đoán ${it.decision.top3.first.name} ${phanTram(it.decision.msp)} · ${it.phienChup} · '
                '${gioPhut(it.thoiGian)}',
              ),
              trailing: Icon(
                it.biLoai
                    ? Icons.block
                    : it.daGhiNhan
                    ? Icons.check_circle_outline
                    : Icons.label_off_outlined,
              ),
              onTap: () => _openItem(it),
            ),
          const Divider(),
          Text('Theo loại (mục tiêu $kMucTieuMoiLoai/loại, $kMucTieuOos ảnh ngoài phạm vi)', style: text.titleMedium),
          for (final id in [...widget.config.classOrder, kOos])
            Row(
              children: [
                Expanded(child: Text(id == kOos ? 'Ngoài phạm vi' : '$id. ${labels[id]}')),
                Text(
                  '${st.theoLoai[id] ?? 0}/${id == kOos ? kMucTieuOos : kMucTieuMoiLoai}',
                  key: Key('dem_$id'),
                  style: (st.theoLoai[id] ?? 0) >= (id == kOos ? kMucTieuOos : kMucTieuMoiLoai)
                      ? const TextStyle(fontWeight: FontWeight.bold)
                      : null,
                ),
              ],
            ),
          const Divider(),
          Text('Theo phiên', style: text.titleMedium),
          for (final e in st.theoPhien.entries) Text('${e.key}: ${e.value} ảnh'),
          const Divider(),
          FilledButton.icon(
            onPressed: _dangXuat || st.tong == 0 || st.chuaGhiNhan > 0 ? null : _xuat,
            icon: const Icon(Icons.archive_outlined),
            label: const Text('Xuất zip (ảnh gốc + CSV)'),
          ),
          if (st.chuaGhiNhan > 0) Text('Ghi nhãn hết ${st.chuaGhiNhan} ảnh trước khi xuất.'),
          if (_dangXuat) const LinearProgressIndicator(),
          if (_thongBao != null) SelectableText(_thongBao!),
        ],
      ),
    );
  }
}
