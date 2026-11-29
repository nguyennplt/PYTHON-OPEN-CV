# OpenCV - Xử lý ảnh số bằng Python

Bài tìm hiểu thư viện OpenCV trong môn Lập trình Python. Phần thực hành là một trang web dùng Flask để chọn ảnh, thử các phép xử lý và so sánh với ảnh gốc.

## Chức năng

- Chuyển ảnh xám, làm mờ Gaussian, phân ngưỡng và tìm biên Canny.
- Thay đổi kích thước, lật và xoay ảnh.
- Tải ảnh lên, xem cú pháp từng hàm và lưu ảnh kết quả.

## Cách chạy

Máy cần cài Python. Trên Windows, mở thư mục dự án và chạy `run.cmd`, sau đó truy cập [http://127.0.0.1:5000](http://127.0.0.1:5000).

Lần đầu chạy, chương trình tự tạo môi trường và cài thư viện trong `requirements.txt`. Dừng chương trình bằng `Ctrl+C` trong cửa sổ đang chạy.

## Các file chính

- `app.py`: nhận yêu cầu từ web và trả kết quả.
- `algorithms.py`: các hàm xử lý ảnh bằng OpenCV.
- `image_io.py`: đọc và mã hóa ảnh.
- `templates/index.html`: bố cục trang web.
- `static/`: CSS, JavaScript, phần giải thích cú pháp và ảnh mẫu.

## Ghi chú

Mỗi chức năng lấy ảnh gốc đang chọn làm đầu vào. Giới hạn ảnh tải lên là 10 MB; ảnh có cạnh dài trên 1600 px được thu nhỏ trước khi xử lý.
