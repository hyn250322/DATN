package com.datn.rau_cu_qua

import android.content.ContentValues
import android.os.Build
import android.os.Environment
import android.provider.MediaStore
import io.flutter.embedding.android.FlutterActivity
import io.flutter.embedding.engine.FlutterEngine
import io.flutter.plugin.common.MethodChannel
import java.io.File

class MainActivity : FlutterActivity() {
    override fun configureFlutterEngine(flutterEngine: FlutterEngine) {
        super.configureFlutterEngine(flutterEngine)
        // Chép một tệp của app vào Download/<thuMuc> qua MediaStore (Android 10+, không cần quyền bộ nhớ) để người dùng
        // lấy bằng cáp USB chế độ Truyền tệp. Dùng cho zip của chế độ thu thập (bản debug).
        MethodChannel(flutterEngine.dartExecutor.binaryMessenger, "com.datn.rau_cu_qua/tai_xuong")
            .setMethodCallHandler { call, result ->
                if (call.method != "luuVaoDownload") {
                    result.notImplemented()
                    return@setMethodCallHandler
                }
                val path = call.argument<String>("path")
                val ten = call.argument<String>("ten")
                val thuMuc = call.argument<String>("thuMuc") ?: "DATN"
                if (path == null || ten == null) {
                    result.error("THAM_SO", "thiếu path hoặc ten", null)
                    return@setMethodCallHandler
                }
                if (Build.VERSION.SDK_INT < Build.VERSION_CODES.Q) {
                    result.error("CU", "Cần Android 10 trở lên để lưu vào Download qua MediaStore", null)
                    return@setMethodCallHandler
                }
                // Chép trên luồng nền (zip có thể lớn), trả kết quả trên luồng giao diện.
                Thread {
                    try {
                        val values = ContentValues().apply {
                            put(MediaStore.MediaColumns.DISPLAY_NAME, ten)
                            put(MediaStore.MediaColumns.MIME_TYPE, "application/zip")
                            put(MediaStore.MediaColumns.RELATIVE_PATH, Environment.DIRECTORY_DOWNLOADS + "/" + thuMuc)
                            put(MediaStore.MediaColumns.IS_PENDING, 1)
                        }
                        val uri = contentResolver.insert(MediaStore.Downloads.EXTERNAL_CONTENT_URI, values)
                            ?: throw IllegalStateException("MediaStore không tạo được mục mới")
                        val out = contentResolver.openOutputStream(uri)
                            ?: throw IllegalStateException("không mở được tệp đích")
                        out.use { o -> File(path).inputStream().use { it.copyTo(o) } }
                        values.clear()
                        values.put(MediaStore.MediaColumns.IS_PENDING, 0)
                        contentResolver.update(uri, values, null, null)
                        runOnUiThread { result.success(Environment.DIRECTORY_DOWNLOADS + "/" + thuMuc + "/" + ten) }
                    } catch (e: Exception) {
                        runOnUiThread { result.error("LOI", e.toString(), null) }
                    }
                }.start()
            }
    }
}
