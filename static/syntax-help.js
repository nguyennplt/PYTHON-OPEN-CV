// Chỉ hiển thị nội dung học cú pháp; không thực hiện thuật toán xử lý ảnh.
let helpData;
let currentOperation;

async function loadHelp() {
  if (!helpData) {
    const response = await fetch(new URL("./operation-help.json", import.meta.url));
    if (!response.ok) throw new Error("Không tải được hướng dẫn cú pháp. Hãy tải lại trang.");
    helpData = await response.json();
  }
  return helpData;
}

export async function showSyntaxHelp(operation) {
  currentOperation = operation;
  const content = document.getElementById("syntax-content");
  const status = document.getElementById("syntax-status");
  // Ẩn hướng dẫn cũ trong lúc đổi chức năng, tránh hiển thị sai cú pháp.
  content.hidden = true;
  status.hidden = true;
  status.textContent = "";
  try {
    const allHelp = await loadHelp();
    if (operation !== currentOperation) return;
    const help = allHelp[operation];
    document.getElementById("syntax-operation").textContent = help.title;
    document.getElementById("syntax-function").textContent = help.function;
    document.getElementById("syntax-code").textContent = help.syntax;
    document.getElementById("syntax-note").textContent = help.note;
    document.getElementById("syntax-source").href = help.source;

    const rows = help.parameters.map(([name, explanation]) => {
      const row = document.createElement("tr");
      const term = document.createElement("th");
      term.scope = "row";
      const code = document.createElement("code");
      code.textContent = name;
      term.append(code);
      const meaning = document.createElement("td");
      meaning.textContent = explanation;
      row.append(term, meaning);
      return row;
    });
    document.getElementById("syntax-parameters").replaceChildren(...rows);
    content.hidden = false;
    status.hidden = true;
  } catch (error) {
    if (operation === currentOperation) {
      status.textContent = error.message;
      status.hidden = false;
    }
  }
}
