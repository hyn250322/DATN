# Các cách xuất `mobilenetv3_large_100` (PyTorch) sang định dạng chạy trên điện thoại

Tra cứu 2026-11-05 từ tài liệu chính thức và danh sách file trên PyPI; **chưa cài gì**. Máy này: Windows 10, Python
3.12.10, torch 2.9.1+cpu.

## Đã kiểm tra trên máy (không cần cài thêm)
`torch.export.export` trên `runs/baseline-mnv3/best.pt` chạy được, lệch đầu ra so với model gốc = 0.0 trên một đầu vào
ngẫu nhiên. Tài liệu LiteRT yêu cầu model tương thích `torch.export`, nên điều kiện đầu vào đã đạt. Điều này **chưa**
chứng minh bước chuyển sang `.tflite` thành công.

## Các phương án

| # | Cách | Nơi chạy | Cần cài | Đánh giá |
|---|---|---|---|---|
| A | **`litert-torch`** (tên mới của AI Edge Torch, của Google): `litert_torch.convert(model.eval(), (mẫu,))` rồi `.export("x.tflite")` | Kaggle hoặc Colab (Linux) | `litert-torch==0.10.0`, kéo theo `litert-converter` (63–70 MB), `ai-edge-litert`, `ai-edge-quantizer`, `torchao`, `jax`, `transformers`, ... | **Đề xuất.** Đúng đề cương, đường chính thức. Máy này không cài gì |
| B | Như A, chạy trong WSL2 trên máy này | Máy này | WSL2 + như A | Không đề xuất: thêm WSL trên máy RAM 7,9 GB mà không lợi gì hơn A |
| C | **ONNX**: `torch.onnx.export(..., dynamo=True)`, chạy bằng ONNX Runtime Mobile | Máy này | `onnx` (7–10 MB), `onnxscript` (1 MB), `onnxruntime` (15–24 MB); đều có bản cho Windows, Python 3.12 | **Dự phòng** nếu A vướng. Lệch đề cương chính (LiteRT) nhưng CLAUDE.md cho phép |
| D | PyTorch → ONNX → TensorFlow → `.tflite` (`onnx2tf`, cần TensorFlow 223–573 MB) | Máy này | Nặng | Không đề xuất: nhiều bước chuyển, nhiều chỗ sai lệch; thừa khi đã có A |

Vì sao không chạy A trên máy này:
- README của `litert-torch` ghi hệ điều hành: Linux, khuyên Python 3.11.
- `litert-converter 0.5.0` (phụ thuộc bắt buộc) chỉ có wheel cho `manylinux` và `macosx`, **không có Windows**.
- Có wheel Python 3.13 (cp313), khớp Python 3.13 đã thấy trên Kaggle; `torch<2.15` cũng khớp torch 2.11 trên Kaggle.

Tùy chọn: `ai-edge-litert` (13–22 MB) **có** wheel Windows Python 3.12. Nếu cài trên máy này thì đo được độ trễ `.tflite`
ngay trên CPU máy bạn. Không bắt buộc, vì `kaggle/export.ipynb` đã kiểm tra trên Kaggle.

## Lượng tử hóa (làm sau bản FP32)
Tài liệu chuyển PyTorch sang LiteRT không nói về lượng tử hóa. Công cụ là LiteRT Quantizer (tên cũ AI Edge Quantizer),
recipe `dynamic_wi8_afp32` là loại khuyên dùng cho CPU/GPU; FP16 dùng thuật toán float-casting 16 bit. **Tên hàm cụ thể
phải đọc lại tài liệu khi làm.** Mỗi bản lượng tử hóa chạy lại `verify_export.py`; đặc biệt xem cột trùng quyết định, vì
ngưỡng 0,9961 nằm sát 1,0.

## Nguồn
- [google-ai-edge/litert-torch](https://github.com/google-ai-edge/litert-torch)
- [PyTorch to LiteRT quickstart](https://developers.google.com/edge/litert/conversion/pytorch/overview)
- [LiteRT migration guide (Python Interpreter)](https://developers.google.com/edge/litert/migration)
- [Interpreter API reference (num_threads, allocate_tensors)](https://developers.google.com/edge/api/tflite/python/tf/lite/Interpreter)
- [TFLite Quantizer to LiteRT Quantizer migration](https://developers.google.com/edge/litert/quantization/tflq_to_litertq_migration)
- [ONNX Runtime on mobile](https://onnxruntime.ai/docs/tutorials/mobile/)
- PyPI: [litert-torch](https://pypi.org/project/litert-torch/), [litert-converter](https://pypi.org/project/litert-converter/), [ai-edge-litert](https://pypi.org/project/ai-edge-litert/), [onnx](https://pypi.org/project/onnx/), [onnxruntime](https://pypi.org/project/onnxruntime/)
