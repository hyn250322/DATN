/// Tra bảng dinh dưỡng theo class_id. Không suy ra số: ô NULL giữ null, app hiện "chưa có dữ liệu" / "–".
typedef QueryFn = Future<List<Map<String, Object?>>> Function(String sql, List<Object?> args);

/// Ô số lớn ở đầu trang chi tiết (bố cục giao diện, theo mã chất). Tên, đơn vị, thứ tự và nhóm của cả 21 chất
/// đọc từ bảng `chat` trong CSDL, không viết cứng ở đây.
const List<String> kOSoChinh = ['nang_luong', 'chat_bot_duong', 'chat_dam', 'chat_beo'];
const String kGhiChuChoPdf = 'chờ PDF gốc';

/// Nhãn của nhóm chất (cột chat.nhom).
String tenNhomChat(String nhom) => switch (nhom) {
  'chinh' => 'Thành phần chính',
  'vitamin' => 'Vitamin',
  'khoang' => 'Khoáng chất',
  'khac' => 'Khác',
  _ => nhom,
};

/// Một dòng của bảng `chat`.
class ChatInfo {
  const ChatInfo({required this.ma, required this.ten, required this.donVi, required this.nhom, this.ghiChu});
  final String ma;
  final String ten;
  final String donVi;
  final String nhom;

  /// Ghi chú hiển thị cạnh tên (vd. "tiền chất vitamin A"); null nếu không có.
  final String? ghiChu;
}

/// Nhóm trong classes.csv -> nhãn ngắn của bộ lọc.
String nhomNgan(String? nhom) => switch (nhom) {
  'quả/củ dùng làm rau' => 'Rau củ',
  'rau lá' => 'Rau lá',
  'trái cây' => 'Trái cây',
  _ => nhom ?? '',
};

/// Viết hoa chữ cái đầu: "súp lơ xanh" -> "Súp lơ xanh".
String hoaDau(String s) => s.isEmpty ? s : s[0].toUpperCase() + s.substring(1);

/// Vai trò và biểu hiện khi thiếu của một chất (bảng chat_thong_tin; chỉ có sau khi người dùng duyệt nội dung).
class ChatThongTin {
  const ChatThongTin({
    required this.vaiTro,
    required this.bieuHienThieu,
    required this.nguonUrl,
    required this.ngayTruyCap,
    this.hienThieu = true,
    this.lienKetThieu,
  });
  final String vaiTro;
  final String bieuHienThieu;

  /// false: ẩn mục "Biểu hiện khi thiếu" (nguồn không nêu; người dùng duyệt 2026-12-08: chất bột đường, chất xơ).
  final bool hienThieu;

  /// Mã chất mà mục "Biểu hiện khi thiếu" trỏ sang (beta_caroten -> vit_a_rae); null = hiện chữ bình thường.
  final String? lienKetThieu;

  /// Các URL nguồn (cột nguon_url, ngăn bởi " | ").
  final List<String> nguonUrl;
  final String ngayTruyCap;
}

class NutrientRow {
  const NutrientRow({
    required this.chat,
    required this.ten,
    this.nhom = '',
    this.ghiChuChat,
    this.giaTriGoc,
    this.giaTri,
    this.donVi,
    this.choDoiChieu = false,
    this.nguon,
    this.ghiChuNguon,
  });

  /// Mã chất (chat.ma), vd. "vit_c".
  final String chat;
  final String ten;
  final String nhom;
  final String? ghiChuChat;

  /// Số nguyên văn như trên trang Viện Dinh dưỡng ("0,0", "88,1", "1.512"); null = trang không có số (app hiện "–").
  final String? giaTriGoc;

  /// Cùng số, dạng thực (để so sánh, tính theo khẩu phần); null = chưa có dữ liệu.
  final double? giaTri;
  final String? donVi;
  final bool choDoiChieu;

  /// Cột `nguon`: null = Viện Dinh dưỡng; khác null = số đã thay do nghi lỗi nguồn gốc (app hiện dấu *).
  final String? nguon;

  /// Cột `ghi_chu` của ô đã thay (lý do thay); null khi nguon == null.
  final String? ghiChuNguon;
}

class SourceInfo {
  const SourceInfo(this.maSo, this.url, this.ngayTruyCap);
  final String maSo;
  final String url;
  final String ngayTruyCap;
}

/// Bỏ dấu tiếng Việt, chữ thường, gộp khoảng trắng: "Bông  Cải" -> "bong cai". Dùng để tìm theo tên.
String boDau(String s) {
  const co = 'àáạảãâầấậẩẫăằắặẳẵèéẹẻẽêềếệểễìíịỉĩòóọỏõôồốộổỗơờớợởỡùúụủũưừứựửữỳýỵỷỹđ';
  const khong = 'aaaaaaaaaaaaaaaaaeeeeeeeeeeeiiiiiooooooooooooooooouuuuuuuuuuuyyyyyd';
  final out = StringBuffer();
  for (final r in s.toLowerCase().runes) {
    if (r >= 0x300 && r <= 0x36F) continue; // dấu tổ hợp (chuỗi dạng NFD)
    final ch = String.fromCharCode(r);
    final i = co.indexOf(ch);
    out.write(i < 0 ? ch : khong[i]);
  }
  return out.toString().trim().replaceAll(RegExp(r'\s+'), ' ');
}

class SearchHit {
  const SearchHit({
    required this.classId,
    required this.tenViet,
    required this.tenGoiKhac,
    required this.coDuLieu,
    this.nhom,
    this.kcalGoc,
  });
  final String classId;
  final String tenViet;
  final List<String> tenGoiKhac;
  final bool coDuLieu;
  final String? nhom;

  /// Năng lượng nguyên văn (kcal/100 g ăn được); null = chưa có.
  final String? kcalGoc;
}

class RankItem {
  const RankItem({
    required this.classId,
    required this.tenViet,
    required this.tenGoiKhac,
    required this.giaTri,
    required this.giaTriGoc,
    required this.donVi,
    this.nguon,
    this.ghiChuNguon,
  });
  final String classId;
  final String tenViet;
  final List<String> tenGoiKhac;
  final double giaTri;
  final String giaTriGoc;
  final String donVi;

  /// Như NutrientRow.nguon / ghiChuNguon.
  final String? nguon;
  final String? ghiChuNguon;
}

List<String> _splitAliases(Object? v) =>
    ((v as String?) ?? '').split(',').map((x) => x.trim()).where((x) => x.isNotEmpty).toList();

class NutritionCard {
  const NutritionCard({
    required this.tenViet,
    required this.coDuLieu,
    required this.rows,
    required this.nguon,
    this.tenGoiKhac = const [],
    this.nhom,
    this.tenTrenTrang,
  });
  final String tenViet;
  final List<String> tenGoiKhac;
  final bool coDuLieu;
  final List<NutrientRow> rows;
  final List<SourceInfo> nguon;
  final String? nhom;

  /// Tên thực phẩm trên trang của Viện Dinh dưỡng (vd. "Quả cà chua, tươi").
  final String? tenTrenTrang;
  bool get choDoiChieu => rows.any((r) => r.choDoiChieu);
  NutrientRow row(String chat) => rows.firstWhere(
    (r) => r.chat == chat,
    orElse: () => NutrientRow(chat: chat, ten: chat),
  );
}

class Recommendation {
  const Recommendation({
    this.ma = '',
    this.loaiTru = const {},
    required this.moTa,
    required this.giaTri,
    required this.donVi,
    required this.doiTuong,
    required this.toChuc,
    this.nguonUrl,
  });
  final String ma;

  /// class_id không cộng vào mức này -> lý do (bảng khuyen_nghi_loai_tru; vd. khoai tây, khoai lang: củ giàu tinh bột).
  final Map<String, String> loaiTru;
  final String moTa;

  /// Mức tham chiếu lấy từ CSDL (vd. 400 g/ngày), không viết cứng trong app.
  final double giaTri;
  final String donVi;
  final String doiTuong;
  final String toChuc;
  final String? nguonUrl;

  /// Tỉ lệ (0..∞) của lượng nhập so với mức tham chiếu. Chỉ là phép chia, không phải lời khuyên.
  double tiLe(double luong) => luong / giaTri;
}

/// "150", "150,5", " 80 g" -> số; rỗng/sai/âm -> null.
double? parseGrams(String s) {
  final t = s.trim().toLowerCase().replaceAll(RegExp(r'\s*g$'), '').replaceAll(',', '.');
  final v = double.tryParse(t);
  return v == null || v < 0 || v.isNaN || v.isInfinite ? null : v;
}

/// Kết quả so sánh hai loại trên các chất cả hai cùng có số.
class SoSanh {
  SoSanh(this.aCaoHon, this.bCaoHon, this.gan);

  /// Mã chất A cao hơn B từ 10% trở lên (và ngược lại); "gần bằng": chênh dưới 10% (tính theo giá trị lớn hơn)
  /// hoặc cả hai bằng 0. Chất thiếu số ở một bên ("–") không so sánh.
  /// Theo thứ tự của bảng `chat`.
  final List<String> aCaoHon;
  final List<String> bCaoHon;
  final List<String> gan;
}

/// Ngưỡng "gần bằng": chênh dưới 10% của giá trị lớn hơn (người dùng chốt 06/12/2026). Chỉ là quy ước hiển thị.
const double kNguongGanBang = 0.10;

SoSanh soSanh(NutritionCard a, NutritionCard b) {
  final ah = <String>[], bh = <String>[], gan = <String>[];
  for (final r in a.rows) {
    final chat = r.chat;
    final x = r.giaTri, y = b.row(chat).giaTri;
    if (x == null || y == null) continue;
    final m = x > y ? x : y;
    if (m == 0 || (x - y).abs() < kNguongGanBang * m) {
      gan.add(chat);
    } else if (x > y) {
      ah.add(chat);
    } else {
      bh.add(chat);
    }
  }
  return SoSanh(ah, bh, gan);
}

class NutritionRepo {
  NutritionRepo(this._query);
  final QueryFn _query;
  List<ChatInfo>? _chat;

  /// 21 chất theo thứ tự hiển thị (bảng `chat`).
  Future<List<ChatInfo>> danhMucChat() async => _chat ??= [
    for (final r in await _query('SELECT ma, ten_hien_thi, don_vi, nhom, ghi_chu FROM chat ORDER BY thu_tu', []))
      ChatInfo(
        ma: r['ma'] as String,
        ten: r['ten_hien_thi'] as String,
        donVi: r['don_vi'] as String,
        nhom: r['nhom'] as String,
        ghiChu: r['ghi_chu'] as String?,
      ),
  ];

  Future<NutritionCard> card(String classId) async {
    final lop = await _query(
      'SELECT ten_viet, co_du_lieu, ten_goi_khac, nhom, ten_tren_trang FROM lop WHERE class_id = ?',
      [classId],
    );
    if (lop.isEmpty) throw ArgumentError('không có class_id $classId trong CSDL');
    final rows = await _query(
      'SELECT chat, don_vi, gia_tri, gia_tri_goc, ma_so_vdd, nguon_url, ngay_truy_cap, ghi_chu, nguon '
      'FROM chat_dinh_duong WHERE class_id = ?',
      [classId],
    );
    final byChat = {for (final r in rows) r['chat'] as String: r};
    final dm = await danhMucChat();
    final nguon = <String, SourceInfo>{};
    for (final r in rows) {
      final s = SourceInfo(r['ma_so_vdd'] as String, r['nguon_url'] as String, r['ngay_truy_cap'] as String);
      nguon['${s.maSo}|${s.url}|${s.ngayTruyCap}'] = s;
    }
    return NutritionCard(
      tenViet: lop.first['ten_viet'] as String,
      tenGoiKhac: _splitAliases(lop.first['ten_goi_khac']),
      coDuLieu: lop.first['co_du_lieu'] == 1,
      nhom: lop.first['nhom'] as String?,
      tenTrenTrang: lop.first['ten_tren_trang'] as String?,
      nguon: nguon.values.toList(),
      rows: [
        for (final ch in dm)
          NutrientRow(
            chat: ch.ma,
            ten: ch.ten,
            nhom: ch.nhom,
            ghiChuChat: ch.ghiChu,
            giaTriGoc: byChat[ch.ma]?['gia_tri_goc'] as String?,
            // Trang không có chất đó -> không có dòng trong CSDL (src/build_nutrition_db.py).
            giaTri: byChat[ch.ma]?['gia_tri_goc'] == null ? null : (byChat[ch.ma]?['gia_tri'] as num?)?.toDouble(),
            donVi: (byChat[ch.ma]?['don_vi'] as String?) ?? ch.donVi,
            choDoiChieu: ((byChat[ch.ma]?['ghi_chu'] as String?) ?? '').contains(kGhiChuChoPdf),
            nguon: byChat[ch.ma]?['nguon'] as String?,
            ghiChuNguon: byChat[ch.ma]?['nguon'] == null ? null : byChat[ch.ma]?['ghi_chu'] as String?,
          ),
      ],
    );
  }

  /// Một chất trong bảng `chat` theo mã; null nếu không có.
  Future<ChatInfo?> chat(String ma) async {
    for (final c in await danhMucChat()) {
      if (c.ma == ma) return c;
    }
    return null;
  }

  /// Vai trò / biểu hiện thiếu của chất; null khi chưa có (nội dung chờ người dùng duyệt).
  Future<ChatThongTin?> thongTinChat(String ma) async {
    final r = await _query(
      'SELECT vai_tro, bieu_hien_thieu, nguon_url, ngay_truy_cap, hien_thieu, lien_ket_thieu FROM chat_thong_tin '
      'WHERE ma = ?',
      [ma],
    );
    if (r.isEmpty) return null;
    return ChatThongTin(
      vaiTro: r.first['vai_tro'] as String,
      bieuHienThieu: r.first['bieu_hien_thieu'] as String,
      nguonUrl: (r.first['nguon_url'] as String).split('|').map((x) => x.trim()).where((x) => x.isNotEmpty).toList(),
      ngayTruyCap: r.first['ngay_truy_cap'] as String,
      hienThieu: (r.first['hien_thieu'] as int? ?? 1) == 1,
      lienKetThieu: r.first['lien_ket_thieu'] as String?,
    );
  }

  /// Tìm lớp theo tên hiển thị hoặc tên gọi khác, không phân biệt hoa thường và dấu ("bong cai" khớp "bông cải xanh").
  /// Ô tìm rỗng: trả về mọi lớp (danh sách đầy đủ).
  Future<List<SearchHit>> searchByName(String query) async {
    final q = boDau(query);
    final rows = await _query(
      'SELECT class_id, ten_viet, ten_goi_khac, co_du_lieu, nhom FROM lop ORDER BY CAST(class_id AS INTEGER)',
      [],
    );
    final kcal = <String, String>{};
    for (final r in await _query(
      'SELECT class_id, gia_tri_goc FROM chat_dinh_duong WHERE chat = ? AND gia_tri_goc IS NOT NULL',
      ['nang_luong'],
    )) {
      final id = r['class_id'] as String?, v = r['gia_tri_goc'] as String?;
      if (id != null && v != null) kcal[id] = v;
    }
    return [
      for (final r in rows)
        if (q.isEmpty ||
            [r['ten_viet'] as String, ..._splitAliases(r['ten_goi_khac'])].any((n) => boDau(n).contains(q)))
          SearchHit(
            classId: r['class_id'] as String,
            tenViet: r['ten_viet'] as String,
            tenGoiKhac: _splitAliases(r['ten_goi_khac']),
            coDuLieu: r['co_du_lieu'] == 1,
            nhom: r['nhom'] as String?,
            kcalGoc: kcal[r['class_id'] as String],
          ),
    ];
  }

  /// Xếp hạng theo một chất, nhiều nhất trước. Chỉ gồm loại có số cho chất đó (ô thiếu không xếp hạng).
  /// Bằng nhau: class_id nhỏ trước.
  Future<List<RankItem>> ranking(String chat) async {
    final lop = {
      for (final r in await _query('SELECT class_id, ten_viet, ten_goi_khac FROM lop', [])) r['class_id'] as String: r,
    };
    final rows = await _query(
      'SELECT class_id, gia_tri, gia_tri_goc, don_vi, nguon, ghi_chu FROM chat_dinh_duong WHERE chat = ? AND gia_tri_goc IS NOT NULL',
      [chat],
    );
    final out = [
      for (final r in rows)
        if (r['gia_tri'] != null && lop.containsKey(r['class_id']))
          RankItem(
            classId: r['class_id'] as String,
            tenViet: lop[r['class_id']]!['ten_viet'] as String,
            tenGoiKhac: _splitAliases(lop[r['class_id']]!['ten_goi_khac']),
            giaTri: (r['gia_tri'] as num).toDouble(),
            giaTriGoc: r['gia_tri_goc'] as String,
            donVi: r['don_vi'] as String,
            nguon: r['nguon'] as String?,
            ghiChuNguon: r['nguon'] == null ? null : r['ghi_chu'] as String?,
          ),
    ];
    out.sort((a, b) {
      final c = b.giaTri.compareTo(a.giaTri);
      return c != 0 ? c : int.parse(a.classId).compareTo(int.parse(b.classId));
    });
    return out;
  }

  Future<List<Recommendation>> recommendations() async {
    final rows = await _query(
      'SELECT ma, mo_ta, gia_tri, don_vi, doi_tuong, to_chuc, nguon_url FROM khuyen_nghi_tham_chieu',
      [],
    );
    final loaiTru = await _query('SELECT ma, class_id, ly_do FROM khuyen_nghi_loai_tru', []);
    return [
      for (final r in rows)
        Recommendation(
          ma: (r['ma'] as String?) ?? '',
          loaiTru: {
            for (final x in loaiTru)
              if (x['ma'] == r['ma']) x['class_id'] as String: x['ly_do'] as String,
          },
          moTa: r['mo_ta'] as String,
          giaTri: (r['gia_tri'] as num).toDouble(),
          donVi: r['don_vi'] as String,
          doiTuong: r['doi_tuong'] as String,
          toChuc: r['to_chuc'] as String,
          nguonUrl: r['nguon_url'] as String?,
        ),
    ];
  }
}
