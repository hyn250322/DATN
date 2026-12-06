import 'package:flutter/material.dart';

import '../main.dart';
import '../nutrition/nutrition_repo.dart';
import '../ui/theme.dart';
import '../ui/widgets.dart';
import 'routes.dart';

/// Tra cứu: gõ tên có/không dấu (cả tên gọi khác), lọc theo nhóm, chạm để xem thẻ.
class SearchScreen extends StatefulWidget {
  const SearchScreen({super.key, required this.services, this.focusNode});
  final Services services;
  final FocusNode? focusNode;
  @override
  State<SearchScreen> createState() => _SearchScreenState();
}

class _SearchScreenState extends State<SearchScreen> {
  String _query = '';
  String _nhom = 'Tất cả';
  List<SearchHit>? _hits;

  @override
  void initState() {
    super.initState();
    _search('');
  }

  Future<void> _search(String q) async {
    _query = q;
    final hits = await widget.services.nutrition.searchByName(q);
    if (mounted && q == _query) setState(() => _hits = hits);
  }

  @override
  Widget build(BuildContext context) {
    final all = _hits;
    final hits = all?.where((h) => _nhom == 'Tất cả' || nhomNgan(h.nhom) == _nhom).toList();
    return ListView(
      padding: const EdgeInsets.only(bottom: 120),
      children: [
        Container(
          decoration: const BoxDecoration(
            color: Mau.xanh,
            borderRadius: BorderRadius.vertical(bottom: Radius.circular(40)),
          ),
          clipBehavior: Clip.antiAlias,
          child: Stack(
            children: [
              const Positioned(right: -60, top: -70, child: Tron(200, Mau.nhan)),
              const Positioned(right: 140, top: 50, child: Tron(36, Mau.vang)),
              SafeArea(
                bottom: false,
                child: Padding(
                  padding: const EdgeInsets.fromLTRB(20, 24, 20, 24),
                  child: Column(
                    crossAxisAlignment: CrossAxisAlignment.start,
                    children: [
                      const Text(
                        'Tra cứu',
                        style: TextStyle(color: Mau.trang, fontSize: 34, fontWeight: FontWeight.w800),
                      ),
                      const SizedBox(height: 4),
                      const Text(
                        'Gõ có dấu hoặc không dấu',
                        style: TextStyle(color: Color(0xFFCFE0C8), fontSize: 14, fontWeight: FontWeight.w600),
                      ),
                      const SizedBox(height: 12),
                      TextField(
                        key: const Key('o_tra_cuu'),
                        focusNode: widget.focusNode,
                        style: const TextStyle(fontSize: 18),
                        decoration: const InputDecoration(
                          hintText: 'cà chua, bông cải, thơm…',
                          border: OutlineInputBorder(
                            borderRadius: BorderRadius.all(Radius.circular(40)),
                            borderSide: BorderSide.none,
                          ),
                          enabledBorder: OutlineInputBorder(
                            borderRadius: BorderRadius.all(Radius.circular(40)),
                            borderSide: BorderSide.none,
                          ),
                        ),
                        onChanged: _search,
                      ),
                    ],
                  ),
                ),
              ),
            ],
          ),
        ),
        Padding(
          padding: const EdgeInsets.fromLTRB(16, 16, 16, 0),
          child: Column(
            crossAxisAlignment: CrossAxisAlignment.stretch,
            children: [
              Wrap(
                spacing: 8,
                runSpacing: 8,
                children: [
                  for (final n in ['Tất cả', 'Rau củ', 'Rau lá', 'Trái cây'])
                    ChipChon(n, selected: _nhom == n, onTap: () => setState(() => _nhom = n)),
                ],
              ),
              const SizedBox(height: 14),
              if (hits == null) const LinearProgressIndicator(color: Mau.xanh),
              if (hits != null)
                Text(
                  hits.isEmpty
                      ? 'Không tìm thấy loại nào.'
                      : '${hits.length} kết quả trong ${widget.services.config.classOrder.length} loại',
                  key: const Key('dem_ket_qua'),
                  style: const TextStyle(fontWeight: FontWeight.w600, color: Mau.chuPhu),
                ),
              const SizedBox(height: 10),
              for (final h in hits ?? const <SearchHit>[])
                Padding(
                  padding: const EdgeInsets.only(bottom: 12),
                  child: Material(
                    color: Mau.trang,
                    borderRadius: BorderRadius.circular(28),
                    child: InkWell(
                      borderRadius: BorderRadius.circular(28),
                      onTap: () => moChiTiet(context, widget.services, h.classId),
                      child: Padding(
                        padding: const EdgeInsets.all(14),
                        child: Row(
                          children: [
                            LoaiAvatar(classId: h.classId, ten: h.tenViet, nhom: h.nhom),
                            const SizedBox(width: 14),
                            Expanded(
                              child: Column(
                                crossAxisAlignment: CrossAxisAlignment.start,
                                children: [
                                  Text(hoaDau(h.tenViet), style: Chu.ten),
                                  Text(
                                    h.tenGoiKhac.isEmpty ? nhomNgan(h.nhom) : 'Còn gọi là ${h.tenGoiKhac.join(', ')}',
                                    style: Chu.phu,
                                  ),
                                ],
                              ),
                            ),
                            if (h.kcalGoc != null)
                              Pill('${h.kcalGoc} kcal')
                            else
                              const Text('Chưa có dữ liệu', style: Chu.phu),
                          ],
                        ),
                      ),
                    ),
                  ),
                ),
              const Text('Số kcal tính cho 100 g ăn được, theo Viện Dinh dưỡng.', style: Chu.nho),
            ],
          ),
        ),
      ],
    );
  }
}
