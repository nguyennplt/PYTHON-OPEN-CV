"""Đọc, giới hạn kích thước và mã hóa ảnh để hiển thị trên trình duyệt."""

import base64

import cv2
import numpy as np


def decode_image(image_bytes):
    """Giải mã bytes thành ảnh màu BGR, trả thêm thông báo nếu thu nhỏ ảnh."""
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


