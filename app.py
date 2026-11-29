"""Web demo OpenCV: đọc ảnh, xử lý bằng Python và trả kết quả cho giao diện."""

import base64
from pathlib import Path
from time import perf_counter

import cv2
import numpy as np
from flask import Flask, jsonify, render_template, request


app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 10 * 1024 * 1024  # Tối đa 10 MB mỗi lượt gửi.
app.json.ensure_ascii = False
SAMPLE_DIR = Path(__file__).parent / "static" / "samples"
SAMPLES = {"scene": "scene.jpg", "shapes": "shapes.png"}


def read_number(name, default, minimum, maximum):
    """Đọc một tham số nguyên và kiểm tra khoảng cho phép."""
    try:
        value = int(request.form.get(name, default))
    except (ValueError, TypeError):
        raise ValueError("Tham số phải là số nguyên.") from None
    if not minimum <= value <= maximum:
        raise ValueError(f"Tham số {name} phải từ {minimum} đến {maximum}.")
    return value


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

    if not image_bytes:
        raise ValueError("File ảnh đang trống. Hãy chọn một ảnh khác.")
    image = cv2.imdecode(np.frombuffer(image_bytes, np.uint8), cv2.IMREAD_COLOR)
    if image is None:
        raise ValueError("Không đọc được ảnh. Hãy chọn file JPG, PNG, WebP hoặc BMP.")

    # Giới hạn kích thước để web phản hồi nhanh khi trình chiếu.
    height, width = image.shape[:2]
    notice = ""
    if max(height, width) > 1600:
        scale = 1600 / max(height, width)
        image = cv2.resize(
            image, (max(1, round(width * scale)), max(1, round(height * scale))),
            interpolation=cv2.INTER_AREA,
        )
        notice = "Ảnh lớn đã được thu nhỏ về cạnh dài 1600 px để demo nhanh hơn."
    return image, notice


def image_to_data_url(image):
    """Mã hóa ảnh PNG để trình duyệt hiển thị mà không cần lưu file tải lên."""
    success, buffer = cv2.imencode(".png", image)
    if not success:
        raise ValueError("Không tạo được ảnh kết quả.")
    encoded = base64.b64encode(buffer).decode("ascii")
    return "data:image/png;base64," + encoded


def process_image(image, operation):
    """Mỗi nhánh gọi trực tiếp hàm OpenCV để dễ đọc và dễ trình bày."""
    if operation == "grayscale":
        result = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        label = "Ảnh xám"
        code = "result = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)"

    elif operation == "blur":
        size = read_number("blur_size", 9, 1, 31)
        if size % 2 == 0:
            raise ValueError("Kích thước làm mờ phải là số lẻ: 1, 3, 5, …, 31.")
        result = cv2.GaussianBlur(image, (size, size), 0)
        label = "Làm mờ Gaussian"
        code = f"result = cv2.GaussianBlur(image, ({size}, {size}), 0)"

    elif operation == "threshold":
        threshold = read_number("threshold", 127, 0, 255)
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        _, result = cv2.threshold(gray, threshold, 255, cv2.THRESH_BINARY)
        label = "Phân ngưỡng"
        code = (
            "gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)\n"
            f"_, result = cv2.threshold(gray, {threshold}, 255, cv2.THRESH_BINARY)"
        )

    elif operation == "canny":
        low = read_number("canny_low", 80, 0, 255)
        high = read_number("canny_high", 160, 0, 255)
        if low >= high:
            raise ValueError("Ngưỡng thấp của Canny phải nhỏ hơn ngưỡng cao.")
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        blurred = cv2.GaussianBlur(gray, (5, 5), 0)
        result = cv2.Canny(blurred, low, high)
        label = "Tìm biên Canny"
        code = (
            "gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)\n"
            "blurred = cv2.GaussianBlur(gray, (5, 5), 0)\n"
            f"result = cv2.Canny(blurred, {low}, {high})"
        )

    elif operation == "resize":
        percent = read_number("resize_percent", 50, 25, 150)
        height, width = image.shape[:2]
        new_width = max(1, round(width * percent / 100))
        new_height = max(1, round(height * percent / 100))
        result = cv2.resize(image, (new_width, new_height))
        label = "Đổi kích thước"
        code = (
            "height, width = image.shape[:2]\n"
            f"new_width = max(1, round(width * {percent} / 100))\n"
            f"new_height = max(1, round(height * {percent} / 100))\n"
            "result = cv2.resize(image, (new_width, new_height))"
        )

    elif operation == "flip":
        direction = request.form.get("flip_direction", "horizontal")
        flip_codes = {"horizontal": 1, "vertical": 0, "both": -1}
        if direction not in flip_codes:
            raise ValueError("Hướng lật ảnh không hợp lệ.")
        flip_code = flip_codes[direction]
        result = cv2.flip(image, flip_code)
        label = "Lật ảnh"
        code = f"result = cv2.flip(image, {flip_code})"

    elif operation == "rotate":
        angle = read_number("rotate_angle", 90, 90, 270)
        rotations = {
            90: "ROTATE_90_CLOCKWISE",
            180: "ROTATE_180",
            270: "ROTATE_90_COUNTERCLOCKWISE",
        }
        if angle not in rotations:
            raise ValueError("Chọn góc xoay 90°, 180° hoặc 270°.")
        result = cv2.rotate(image, getattr(cv2, rotations[angle]))
        label = "Xoay ảnh"
        code = f"result = cv2.rotate(image, cv2.{rotations[angle]})"

    else:
        raise ValueError("Phép xử lý không hợp lệ.")

    # Đoạn code hiển thị tập trung vào xử lý ảnh, có thể chạy độc lập.
    snippet = (
        'import cv2\n\n'
        '# Đặt ảnh của bạn cùng thư mục với file Python.\n'
        'image = cv2.imread("image.jpg")\n'
        'if image is None:\n'
        '    raise ValueError("Khong doc duoc anh")\n\n'
        f'{code}\n\n'
        'cv2.imwrite("result.png", result)'
    )
    return result, label, snippet


@app.get("/")
def index():
    return render_template("index.html")


@app.post("/process")
def process():
    try:
        image, notice = read_image()
        operation = request.form.get("operation", "grayscale")
        start = perf_counter()
        result, label, code = process_image(image, operation)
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
    except cv2.error:
        return jsonify(error="OpenCV không đọc hoặc xử lý được ảnh này. Hãy chọn ảnh khác."), 400


@app.errorhandler(413)
def image_too_large(error):
    return jsonify(error="File quá lớn. Hãy chọn ảnh nhỏ hơn 10 MB."), 413


if __name__ == "__main__":
    # Chỉ phục vụ trên máy đang chạy, không công khai ra mạng.
    app.run(host="127.0.0.1", port=5000, debug=False)
