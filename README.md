# OpenCV bằng Python

Ứng dụng web chạy trên máy, dùng Python và OpenCV để xử lý ảnh. Giao diện dành cho máy tính, chiều rộng tối thiểu 1100 px.

## Chạy trên Windows

Nhấp đúp `run.cmd`, giữ cửa sổ vừa mở và truy cập [http://127.0.0.1:5000](http://127.0.0.1:5000). Lần đầu cần Internet để tạo môi trường `.venv` và cài thư viện; những lần sau có thể chạy khi không có mạng.

Hoặc mở terminal tại thư mục chứa `app.py` và chạy:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -X utf8 -m pip install --progress-bar off -r requirements.txt
.\.venv\Scripts\python.exe app.py
```

Dừng server bằng `Ctrl+C` trong cửa sổ đang chạy. Trong VS Code, chọn interpreter `.venv\Scripts\python.exe` của dự án.

## Chức năng

- Chọn ảnh mẫu hoặc tải ảnh JPG, PNG, WebP, BMP từ máy.
- Chuyển ảnh xám, làm mờ Gaussian, phân ngưỡng, tìm biên Canny, đổi kích thước, lật và xoay ảnh.
- So sánh ảnh gốc với kết quả, xem kích thước và số kênh.
- Mở cú pháp và giải thích tham số của từng chức năng.
- Xem, sao chép đoạn Python tương ứng và tải ảnh kết quả dạng PNG.

Mỗi phép xử lý bắt đầu từ ảnh gốc đang chọn. Điều chỉnh tham số rồi bấm **Áp dụng**; chọn chức năng hoặc ảnh mẫu thì ứng dụng tự xử lý. **Đặt lại** khôi phục ảnh mẫu và tham số mặc định.

## Tổ chức mã nguồn

```text
PYTHON-OPEN-CV/
├── app.py                   # Flask: nhận yêu cầu, gọi xử lý và trả JSON
├── algorithms.py            # Thuật toán OpenCV và kiểm tra tham số
├── image_io.py              # Giải mã, giới hạn kích thước, mã hóa ảnh
├── requirements.txt         # Thư viện Python
├── run.cmd                  # Chạy nhanh trên Windows
├── templates/
│   └── index.html           # Cấu trúc giao diện
└── static/
    ├── style.css            # Bố cục và màu sắc
    ├── app.js               # Thao tác giao diện và gọi API
    ├── syntax-help.js       # Hiển thị giải thích cú pháp
    ├── operation-help.json  # Nội dung cú pháp và tham số
    └── samples/
        ├── scene.jpg        # Ảnh mèo mẫu
        └── shapes.png       # Ảnh hình học mẫu
```

`algorithms.py` không phụ thuộc Flask. Hàm `process_image(image, operation, parameters)` nhận ảnh NumPy, tên chức năng và dictionary tham số; trả ảnh kết quả, tên thao tác và đoạn code minh họa.

`app.py` cung cấp trang `/` và API `POST /process`. `image_io.py` đọc bytes ảnh và mã hóa kết quả PNG để trình duyệt hiển thị. HTML, CSS và JavaScript nằm riêng trong `templates/` và `static/`.

## Giới hạn và lưu ý

- Mỗi lượt gửi tối đa 10 MB. Ảnh có cạnh dài trên 1600 px được thu nhỏ trước khi xử lý.
- Ảnh tải lên được xử lý trong bộ nhớ, không lưu xuống thư mục dự án.
- Thời gian dưới ảnh là thời gian chạy phép xử lý, chưa tính đọc ảnh, mã hóa và truyền dữ liệu.
- Server chỉ nghe tại `127.0.0.1:5000`. Dừng phiên cũ trước khi mở phiên mới trên cùng cổng.
- Dùng `opencv-python-headless` vì ảnh hiển thị trên trình duyệt. Thư viện này không hỗ trợ cửa sổ `cv2.imshow()`.
- Code minh họa chạy độc lập với ảnh `image.jpg` đặt cạnh file Python và lưu kết quả thành `result.png`.
