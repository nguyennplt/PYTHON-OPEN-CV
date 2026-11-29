# Demo OpenCV bằng Python

Web chạy trên máy để trình chiếu phần giới thiệu OpenCV. Giao diện tiếng Việt, có ảnh mẫu và ảnh tải lên, ảnh gốc cạnh kết quả, đoạn Python tương ứng và nút tải ảnh kết quả.

## Chạy demo trên Windows

Nhấp đúp **run.cmd**, giữ cửa sổ vừa mở và truy cập [http://127.0.0.1:5000](http://127.0.0.1:5000). Lần đầu, script tự tạo môi trường `.venv` và cài thư viện nên cần Internet. Những lần sau chạy được khi không có mạng.

Trong web, bấm **Toàn màn hình** hoặc nhấn **F11** khi trình chiếu. Dừng Python bằng **Ctrl+C** trong cửa sổ đang chạy.

Nếu muốn chạy từng lệnh trong terminal của VS Code, mở đúng thư mục `web_demo` rồi chạy:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -X utf8 -m pip install --progress-bar off -r requirements.txt
.\.venv\Scripts\python.exe app.py
```

Python của VS Code: chọn **Python: Select Interpreter**, rồi chọn `.venv\Scripts\python.exe` trong thư mục này.

## Các thao tác trên web

| Thao tác | Hàm xử lý chính | Tham số có thể thử |
| --- | --- | --- |
| Ảnh xám | `cv2.cvtColor` | Không cần |
| Làm mờ Gaussian | `cv2.GaussianBlur` | Mức làm mờ từ 1 đến 31, số lẻ |
| Phân ngưỡng | `cv2.threshold` | Ngưỡng sáng từ 0 đến 255 |
| Tìm biên Canny | `cv2.Canny` | Ngưỡng thấp và ngưỡng cao |
| Đổi kích thước | `cv2.resize` | Tỉ lệ từ 25% đến 150% |
| Lật ảnh | `cv2.flip` | Ngang, dọc hoặc cả hai |
| Xoay ảnh | `cv2.rotate` | 90°, 180° hoặc 270° theo chiều kim đồng hồ |

Mỗi phép xử lý bắt đầu từ ảnh gốc đang chọn. Các thao tác không nối tiếp thành một chuỗi. Kéo thanh tham số rồi bấm **Áp dụng**; chọn phép xử lý hoặc ảnh mẫu thì web tự chạy.

## Gợi ý trình chiếu khoảng 5 phút

1. Giới thiệu OpenCV là thư viện mã nguồn mở hỗ trợ xử lý ảnh và thị giác máy tính.
2. Dùng ảnh mèo, thử ảnh xám và làm mờ. Mở phần **Code Python tương ứng** để cho thấy lệnh xử lý ngắn.
3. Chuyển sang ảnh hình khối, thử phân ngưỡng và tìm biên Canny.
4. Quay lại ảnh mèo, thử đổi kích thước, lật và xoay để nối với các ví dụ Python trong báo cáo.
5. Tải một ảnh bất kỳ lên, thử lại một thao tác và tải kết quả về máy. Kết thúc bằng các ứng dụng ở cuối trang.

## Đọc code theo thứ tự

```text
web_demo/
├── app.py                   # Python: đọc ảnh, xử lý OpenCV, trả kết quả
├── requirements.txt         # Ba thư viện cần cài
├── run.cmd                  # Chạy nhanh trên Windows
├── templates/
│   └── index.html           # Nội dung và các thành phần giao diện
└── static/
    ├── style.css            # Màu sắc, bố cục và kích thước chữ
    ├── app.js               # Đọc thao tác, gọi Python, hiển thị kết quả
    └── samples/
        ├── scene.jpg        # Ảnh mèo từ img/img1.jpg của dự án có sẵn
        └── shapes.png       # Ảnh hình học dùng thử các phép xử lý
```

Trong `app.py`, bắt đầu từ `process_image()`: mỗi nhánh `if/elif` là một thao tác OpenCV. `read_image()` nhận ảnh, `image_to_data_url()` chuyển kết quả thành dữ liệu hiển thị, route `/process` nối Python với giao diện.

Trong `app.js`, `processImage()` gửi ảnh và tham số qua `fetch()`. Trình duyệt hiển thị kết quả do Python trả về; toàn bộ thao tác OpenCV chạy trong `app.py`.

Đoạn code hiển thị trên web có thể chạy độc lập: đặt một ảnh tên `image.jpg` cạnh file Python, chạy code và xem file `result.png`. Phần này tập trung vào xử lý ảnh, không bao gồm code giao diện và giới hạn kích thước của web.

## Một vài lưu ý khi demo

- Ảnh tải lên được xử lý trong bộ nhớ. Web không lưu file tải lên.
- Giới hạn mỗi lượt gửi là 10 MB. Ảnh có cạnh dài trên 1600 px được thu nhỏ trước khi xử lý, có thông báo trên web.
- Thời gian hiển thị là thời gian thực hiện phép xử lý Python, chưa tính đọc ảnh, mã hóa và tải dữ liệu.
- Ảnh kết quả được lưu dưới dạng PNG. Kích thước và số kênh hiển thị dưới từng ảnh.
- Server chỉ nghe tại `127.0.0.1:5000` trên máy đang chạy.
- Dùng `opencv-python-headless` vì giao diện hiển thị ảnh trong trình duyệt. Các file `test*.py` có `cv2.imshow()` ở thư mục gốc vẫn dùng môi trường OpenCV có giao diện riêng của chúng.
- Nếu cổng 5000 đang được một bản demo khác sử dụng, dừng bản đó bằng Ctrl+C trước khi chạy lại.

## Tài liệu tham khảo

Nội dung giới thiệu và các ví dụ biến đổi ảnh được đối chiếu với báo cáo, mã Python và ảnh mẫu do bạn cung cấp. Các lệnh xử lý dùng API của OpenCV:

- [Làm mờ ảnh](https://docs.opencv.org/4.x/d4/d13/tutorial_py_filtering.html)
- [Phân ngưỡng ảnh](https://docs.opencv.org/4.x/d7/d4d/tutorial_py_thresholding.html)
- [Tìm biên Canny](https://docs.opencv.org/4.x/da/d22/tutorial_py_canny.html)
- [Flask Quickstart](https://flask.palletsprojects.com/en/stable/quickstart/)
