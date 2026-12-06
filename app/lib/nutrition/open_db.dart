import 'dart:io';

import 'package:flutter/services.dart';
import 'package:path/path.dart' as p;
import 'package:path_provider/path_provider.dart';
import 'package:sqflite/sqflite.dart';

import 'nutrition_repo.dart';

/// Chép CSDL từ assets ra thư mục của app (mỗi lần mở, để bản mới luôn thay bản cũ) rồi mở chỉ đọc.
Future<QueryFn> openNutritionQuery() async {
  final dir = await getApplicationSupportDirectory();
  final path = p.join(dir.path, 'nutrition.sqlite');
  final data = await rootBundle.load('assets/db/nutrition.sqlite');
  await File(path).writeAsBytes(data.buffer.asUint8List(data.offsetInBytes, data.lengthInBytes), flush: true);
  final db = await openReadOnlyDatabase(path);
  return (sql, args) => db.rawQuery(sql, args);
}

Future<NutritionRepo> openNutritionRepo() async => NutritionRepo(await openNutritionQuery());
