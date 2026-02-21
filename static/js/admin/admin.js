/* =========================================================
   ADMIN DASHBOARD JS
   - Tab switching
   - Panel visibility
   - Logout hook
========================================================= */

document.addEventListener("DOMContentLoaded", () => {
  initTabs();
  initLogout();
});

/* =========================================================
   TAB NAVIGATION
========================================================= */

function initTabs() {
  const tabs = document.querySelectorAll(".nav-tab");
  const panels = document.querySelectorAll(".panel-container");

  tabs.forEach((tab) => {
    tab.addEventListener("click", () => {
      const target = tab.getAttribute("data-tab");

      // Remove active state from all tabs
      tabs.forEach((t) => t.classList.remove("nav-tab-active"));

      // Hide all panels
      panels.forEach((panel) => panel.classList.add("hidden"));

      // Activate clicked tab
      tab.classList.add("nav-tab-active");

      // Show corresponding panel
      const activePanel = document.getElementById(`panel-${target}`);
      if (activePanel) {
        activePanel.classList.remove("hidden");
      } else {
        console.warn(`Panel not found: panel-${target}`);
      }
    });
  });
}

/* =========================================================
   LOGOUT
========================================================= */

function initLogout() {
  const logoutBtn = document.getElementById("btn-logout");
  if (!logoutBtn) return;

  logoutBtn.addEventListener("click", async () => {
    const confirmed = confirm("Are you sure you want to logout?");
    if (!confirmed) return;

    try {
      const res = await fetch("/admin/logout", {
        method: "POST",
        credentials: "include",
      });

      const data = await res.json();

      if (data.status === "SUCCESS") {
        window.location.href = "/admin/login";
      } else {
        alert(data.message || "Logout failed");
      }
    } catch (err) {
      console.error("Logout error:", err);
      alert("Network error while logging out");
    }
  });
}

/* =========================================================
   PLACEHOLDERS (FOR NEXT STEPS)
========================================================= */

// These functions will be filled later when backend wiring starts

function loadLabOverview() {
  // GET /admin/config
}

function loadLiveStatus() {
  // GET /admin/live-status
}

function loadSessions() {
  // GET /admin/sessions
}

function loadAttendance() {
  // GET /admin/attendance
}

function generateReport(date) {
  // POST /admin/reports/daily
}

function syncToOneDrive() {
  // POST /admin/sync
}

/* =========================================================
   SESSION MANAGEMENT (UI ONLY - NO BACKEND YET)
========================================================= */

document.getElementById("create-session-form")?.addEventListener("submit", (e) => {
  e.preventDefault();

  alert("Session creation will be wired to backend next.");
});

/* =========================================================
   ATTENDANCE VIEWER (UI ONLY - READ ONLY)
========================================================= */

function loadAttendanceUI() {
  const countEl = document.getElementById("attendance-count");
  const tbody = document.querySelector("#attendance-table tbody");

  // Placeholder state
  if (countEl) countEl.textContent = "0 records found";

  if (tbody) {
    tbody.innerHTML = `
      <tr>
        <td colspan="5" class="table-empty">
          No attendance records found for the selected filters
        </td>
      </tr>
    `;
  }
}
