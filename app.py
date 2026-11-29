"""Điểm vào Flask: nhận yêu cầu, gọi xử lý ảnh, trả dữ liệu cho giao diện."""

from pathlib import Path
from time import perf_counter

from cv2 import error as OpenCVError
from flask import Flask, jsonify, render_template, request

from algorithms import process_image
from image_io import decode_image, image_to_data_url


app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 10 * 1024 * 1024
app.json.ensure_ascii = False
SAMPLE_DIR = Path(__file__).parent / "static" / "samples"
SAMPLES = {"scene": "scene.jpg", "shapes": "shapes.png"}


def read_image():
    """Ưu tiên ảnh tải lên; nếu không có thì dùng ảnh mẫu đã chọn."""
    uploaded = request.files.get("image")
    if uploaded and uploaded.filename:
        image_bytes = uploaded.read()
    else:
        sample = request.form.get("sample", "scene")
        if sample not in SAMPLES:
            raise ValueError("Ảnh mẫu không hợp lệ.")
        image_bytes = (SAMPLE_DIR / SAMPLES[sample]).read_bytes()

    return decode_image(image_bytes)


@app.get("/")
def index():
    return render_template("index.html")


@app.post("/process")
def process():
    try:
        image, notice = read_image()
        operation = request.form.get("operation", "grayscale")
        start = perf_counter()
        result, label, code = process_image(image, operation, request.form)
        elapsed_ms = round((perf_counter() - start) * 1000, 2)
        height, width = image.shape[:2]
        result_height, result_width = result.shape[:2]
        return jsonify(
            original=image_to_data_url(image),
            result=image_to_data_url(result),
            width=width, height=height, original_channels=3,
            result_width=result_width, result_height=result_height,
            result_channels=1 if result.ndim == 2 else result.shape[2],
            operation_label=label, elapsed_ms=elapsed_ms, code=code,
            filename=f"opencv_{operation}.png", notice=notice,
        )
    except ValueError as error:
        return jsonify(error=str(error)), 400
    except OpenCVError:
        return jsonify(error="OpenCV không đọc hoặc xử lý được ảnh này. Hãy chọn ảnh khác."), 400


@app.errorhandler(413)
def image_too_large(error):
    return jsonify(error="File quá lớn. Hãy chọn ảnh nhỏ hơn 10 MB."), 413


if __name__ == "__main__":
    # Chỉ phục vụ trên máy đang chạy, không công khai ra mạng.
    app.run(host="127.0.0.1", port=5000, debug=False)
