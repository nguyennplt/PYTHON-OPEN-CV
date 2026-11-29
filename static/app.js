// Giao diện chỉ gửi ảnh và tham số; OpenCV xử lý ảnh trong app.py.
const operationButtons = document.querySelectorAll("[data-operation]");
const sampleSelect = document.getElementById("sample-select");
const imageInput = document.getElementById("image-input");
const statusMessage = document.getElementById("status-message");
const downloadButton = document.getElementById("download-button");
const processingLabel = document.getElementById("processing-label");
const descriptions = {
  grayscale: "Giữ lại độ sáng của ảnh, chuyển từ ảnh màu sang ảnh xám.",
  blur: "Làm mờ ảnh. Tăng mức làm mờ để thấy chi tiết thay đổi.",
  threshold: "Chuyển ảnh thành các vùng đen và trắng theo ngưỡng sáng đã chọn.",
  canny: "Làm nổi bật các đường biên trong ảnh. Thử thay đổi hai ngưỡng để so sánh.",
  resize: "Thu nhỏ hoặc phóng to ảnh theo tỉ lệ đã chọn. Xem kích thước mới ở dưới kết quả.",
  flip: "Lật ảnh theo chiều ngang, chiều dọc hoặc cả hai chiều.",
  rotate: "Xoay ảnh theo góc đã chọn và quan sát hướng của ảnh."
};
let selectedOperation = "grayscale";
let uploadedImage = null;
let latestRequest = 0;

// Chỉ hiện thanh tham số của phép xử lý đang chọn.
function updateControls() {
  for (const button of operationButtons) {
    const active = button.dataset.operation === selectedOperation;
    button.classList.toggle("active", active);
    button.setAttribute("aria-pressed", String(active));
  }
  for (const operation of ["blur", "threshold", "canny", "resize", "flip", "rotate"]) {
    document.getElementById(`${operation}-controls`).hidden = selectedOperation !== operation;
  }
  document.getElementById("apply-button").hidden = selectedOperation === "grayscale";
  document.getElementById("operation-description").textContent = descriptions[selectedOperation];
}

function showMessage(message, isError = false) {
  statusMessage.textContent = message;
  statusMessage.classList.toggle("error", isError);
}

async function processImage() {
  const requestNumber = ++latestRequest;
  const formData = new FormData();
  formData.append("operation", selectedOperation);
  formData.append("sample", sampleSelect.value);
  formData.append("blur_size", document.getElementById("blur-size").value);
  formData.append("threshold", document.getElementById("threshold").value);
  formData.append("canny_low", document.getElementById("canny-low").value);
  formData.append("canny_high", document.getElementById("canny-high").value);
  formData.append("resize_percent", document.getElementById("resize-percent").value);
  formData.append("flip_direction", document.getElementById("flip-direction").value);
  formData.append("rotate_angle", document.getElementById("rotate-angle").value);
  if (uploadedImage) formData.append("image", uploadedImage);

  processingLabel.hidden = false;
  downloadButton.hidden = true;
  showMessage("Đang xử lý ảnh bằng OpenCV…");
  document.getElementById("demo-panel").setAttribute("aria-busy", "true");

  try {
    const response = await fetch("/process", { method: "POST", body: formData });
    const data = await response.json();
    // Bỏ qua kết quả cũ khi người dùng đã chọn thao tác khác.
    if (requestNumber !== latestRequest) return;
    if (!response.ok) throw new Error(data.error || "Chưa xử lý được ảnh. Vui lòng thử lại.");

    document.getElementById("original-image").src = data.original;
    const resultImage = document.getElementById("result-image");
    resultImage.src = data.result;
    // Khi thu nhỏ, giảm cả khung chứa ảnh theo cùng tỉ lệ để thấy khác biệt.
    // Ảnh phóng to vẫn co vừa khung; số pixel thực được ghi bên dưới.
    const displayScale = selectedOperation === "resize" ? Math.min(1, data.result_width / data.width) : 1;
    resultImage.style.width = `${displayScale * 100}%`;
    resultImage.style.height = `${displayScale * 100}%`;
    document.getElementById("result-title").textContent = data.operation_label;
    document.getElementById("original-info").textContent = `${data.width} × ${data.height} px · ${data.original_channels} kênh màu`;
    document.getElementById("result-info").textContent = `${data.result_width} × ${data.result_height} px · ${data.result_channels} kênh · ${data.elapsed_ms} ms`;
    document.getElementById("python-code").textContent = data.code;
    downloadButton.href = data.result;
    downloadButton.download = `opencv-${selectedOperation}.png`;
    downloadButton.hidden = false;
    document.getElementById("filename").textContent = uploadedImage ? uploadedImage.name : `Ảnh mẫu · ${sampleSelect.selectedOptions[0].textContent}`;
    showMessage(data.notice || "Đã xử lý xong. Có thể chọn thao tác khác hoặc tải kết quả về máy.");
  } catch (error) {
    if (requestNumber !== latestRequest) return;
    const message = error instanceof TypeError ? "Không kết nối được với Python. Hãy kiểm tra cửa sổ đang chạy app.py rồi thử lại." : error.message;
    showMessage(message, true);
  } finally {
    if (requestNumber === latestRequest) {
      processingLabel.hidden = true;
      document.getElementById("demo-panel").setAttribute("aria-busy", "false");
    }
  }
}

for (const button of operationButtons) {
  button.addEventListener("click", () => {
    selectedOperation = button.dataset.operation;
    updateControls();
    processImage();
  });
}

sampleSelect.addEventListener("change", () => {
  uploadedImage = null;
  imageInput.value = "";
  processImage();
});
document.getElementById("upload-button").addEventListener("click", () => imageInput.click());
imageInput.addEventListener("change", () => {
  const file = imageInput.files[0];
  if (!file) return;
  if (file.size > 10 * 1024 * 1024) {
    showMessage("Ảnh quá lớn. Hãy chọn ảnh không quá 10 MB.", true);
    imageInput.value = "";
    return;
  }
  uploadedImage = file;
  processImage();
});

// Kéo thanh trượt chỉ đổi con số; bấm Áp dụng mới gửi yêu cầu xử lý.
for (const name of ["blur-size", "threshold", "canny-low", "canny-high", "resize-percent"]) {
  document.getElementById(name).addEventListener("input", (event) => {
    const outputId = name === "blur-size" ? "blur-value" : `${name}-value`;
    document.getElementById(outputId).textContent = event.target.value;
  });
}
document.getElementById("parameter-form").addEventListener("submit", (event) => {
  event.preventDefault();
  processImage();
});

document.getElementById("reset-button").addEventListener("click", () => {
  selectedOperation = "grayscale";
  uploadedImage = null;
  sampleSelect.value = "scene";
  imageInput.value = "";
  for (const [name, value] of [["blur-size", 9], ["threshold", 127], ["canny-low", 80], ["canny-high", 160], ["resize-percent", 50]]) {
    const slider = document.getElementById(name);
    slider.value = value;
    slider.dispatchEvent(new Event("input"));
  }
  document.getElementById("flip-direction").value = "horizontal";
  document.getElementById("rotate-angle").value = "90";
  updateControls();
  processImage();
});

document.getElementById("copy-code-button").addEventListener("click", async (event) => {
  try {
    await navigator.clipboard.writeText(document.getElementById("python-code").textContent);
    event.target.textContent = "Đã sao chép";
    setTimeout(() => { event.target.textContent = "Sao chép code"; }, 1800);
  } catch {
    showMessage("Chưa sao chép tự động được. Có thể chọn đoạn code để sao chép thủ công.", true);
  }
});

const fullscreenButton = document.getElementById("fullscreen-button");
fullscreenButton.addEventListener("click", async () => {
  try {
    if (document.fullscreenElement) await document.exitFullscreen();
    else await document.documentElement.requestFullscreen();
  } catch {
    showMessage("Trình duyệt chưa hỗ trợ nút này. Có thể nhấn F11 để trình chiếu toàn màn hình.");
  }
});
document.addEventListener("fullscreenchange", () => {
  fullscreenButton.textContent = document.fullscreenElement ? "Thoát toàn màn hình" : "Toàn màn hình";
});

updateControls();
processImage();
