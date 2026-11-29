// Giao diện gửi ảnh và tham số; algorithms.py thực hiện các phép OpenCV.
import { showSyntaxHelp } from "./syntax-help.js";

const operationButtons = document.querySelectorAll("[data-operation]");
const sampleSelect = document.getElementById("sample-select");
const imageInput = document.getElementById("image-input");
const errorMessage = document.getElementById("error-message");
const downloadButton = document.getElementById("download-button");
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
  document.getElementById("parameter-form").hidden = selectedOperation === "grayscale";
  showSyntaxHelp(selectedOperation);
}

function showError(message) {
  errorMessage.textContent = message;
  errorMessage.hidden = !message;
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

  downloadButton.hidden = true;
  showError("");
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
    downloadButton.download = data.filename;
    downloadButton.hidden = false;
    document.getElementById("filename").textContent = uploadedImage ? uploadedImage.name : "";
  } catch (error) {
    if (requestNumber !== latestRequest) return;
    const message = error instanceof TypeError ? "Không kết nối được với Python. Hãy kiểm tra cửa sổ đang chạy app.py rồi thử lại." : error.message;
    showError(message);
  } finally {
    if (requestNumber === latestRequest) {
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
    showError("Ảnh quá lớn. Hãy chọn ảnh không quá 10 MB.");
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
  // Lấy giá trị mặc định từ HTML, không khai báo lại trong JavaScript.
  document.getElementById("parameter-form").reset();
  for (const slider of document.querySelectorAll('#parameter-form input[type="range"]')) {
    slider.dispatchEvent(new Event("input"));
  }
  updateControls();
  processImage();
});

document.getElementById("copy-code-button").addEventListener("click", async () => {
  try {
    await navigator.clipboard.writeText(document.getElementById("python-code").textContent);
  } catch {
    showError("Không sao chép được code.");
  }
});

updateControls();
processImage();
