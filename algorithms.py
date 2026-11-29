"""Thuật toán OpenCV thuần Python, không phụ thuộc Flask hay giao diện."""

import cv2


def read_number(parameters, name, default, minimum, maximum):
    """Đọc một tham số nguyên và kiểm tra khoảng cho phép."""
    try:
        value = int(parameters.get(name, default))
    except (ValueError, TypeError):
        raise ValueError("Tham số phải là số nguyên.") from None
    if not minimum <= value <= maximum:
        raise ValueError(f"Tham số {name} phải từ {minimum} đến {maximum}.")
    return value


def process_image(image, operation, parameters=None):
    """Mỗi nhánh gọi trực tiếp hàm OpenCV để dễ đọc và dễ trình bày."""
    if parameters is None:
        parameters = {}

    if operation == "grayscale":
        result = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        label = "Ảnh xám"
        code = "result = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)"

    elif operation == "blur":
        size = read_number(parameters, "blur_size", 9, 1, 31)
        if size % 2 == 0:
            raise ValueError("Kích thước làm mờ phải là số lẻ: 1, 3, 5, …, 31.")
        result = cv2.GaussianBlur(image, (size, size), 0)
        label = "Làm mờ Gaussian"
        code = f"result = cv2.GaussianBlur(image, ({size}, {size}), 0)"

    elif operation == "threshold":
        threshold = read_number(parameters, "threshold", 127, 0, 255)
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        _, result = cv2.threshold(gray, threshold, 255, cv2.THRESH_BINARY)
        label = "Phân ngưỡng"
        code = (
            "gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)\n"
            f"_, result = cv2.threshold(gray, {threshold}, 255, cv2.THRESH_BINARY)"
        )

    elif operation == "canny":
        low = read_number(parameters, "canny_low", 80, 0, 255)
        high = read_number(parameters, "canny_high", 160, 0, 255)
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
        percent = read_number(parameters, "resize_percent", 50, 25, 150)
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
        direction = parameters.get("flip_direction", "horizontal")
        flip_codes = {"horizontal": 1, "vertical": 0, "both": -1}
        if direction not in flip_codes:
            raise ValueError("Hướng lật ảnh không hợp lệ.")
        flip_code = flip_codes[direction]
        result = cv2.flip(image, flip_code)
        label = "Lật ảnh"
        code = f"result = cv2.flip(image, {flip_code})"

    elif operation == "rotate":
        angle = read_number(parameters, "rotate_angle", 90, 90, 270)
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


