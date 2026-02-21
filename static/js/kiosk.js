// static/js/kiosk.js

const studentIdInput = document.getElementById("studentId");
const systemNumberInput = document.getElementById("systemNumber");
const scanBtn = document.getElementById("scanBtn");
const messageDiv = document.getElementById("message");

function showMessage(text, type) {
  messageDiv.textContent = text;
  messageDiv.className = `message ${type}`;
}

function clearForm() {
  studentIdInput.value = "";
  systemNumberInput.value = "";
  studentIdInput.focus();
}

scanBtn.addEventListener("click", async () => {
  const studentId = studentIdInput.value.trim();
  const systemNumber = systemNumberInput.value.trim();

  if (!studentId || !systemNumber) {
    showMessage("Please enter Student ID and System Number", "error");
    return;
  }

  showMessage("Processing scan...", "success");

  try {
    const response = await fetch("/kiosk/scan", {
      method: "POST",
      headers: {
        "Content-Type": "application/json"
      },
      body: JSON.stringify({
        student_id: studentId,
        system_number: systemNumber
      })
    });

    const data = await response.json();

    if (data.status === "SUCCESS") {
      showMessage(
        `${data.name} | ${data.entry_type} | ${data.action}`,
        "success"
      );
      clearForm();
    } else {
      showMessage(data.message || "Scan failed", "error");
    }
  } catch (err) {
    showMessage("Server not reachable", "error");
  }
});

// Optional: Enter key support (kiosk friendly)
document.addEventListener("keydown", (e) => {
  if (e.key === "Enter") {
    scanBtn.click();
  }
});
