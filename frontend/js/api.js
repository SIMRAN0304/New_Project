/**
 * API helper - all fetch calls to Flask backend with session cookies.
 */
const API_BASE = "";

async function apiRequest(endpoint, options = {}) {
  const config = {
    credentials: "include",
    headers: {
      "Content-Type": "application/json",
      ...(options.headers || {}),
    },
    ...options,
  };

  const response = await fetch(`${API_BASE}${endpoint}`, config);
  let data = {};
  try {
    data = await response.json();
  } catch {
    data = {};
  }

  if (!response.ok) {
    const error = new Error(data.error || "Request failed");
    error.status = response.status;
    throw error;
  }

  return data;
}

function showAlert(message, type = "success") {
  const existing = document.querySelector(".alert-floating");
  if (existing) existing.remove();

  const alert = document.createElement("div");
  alert.className = `alert alert-${type} alert-floating alert-dismissible fade show`;
  alert.innerHTML = `
    ${message}
    <button type="button" class="btn-close" data-bs-dismiss="alert"></button>
  `;
  document.body.appendChild(alert);
  setTimeout(() => alert.remove(), 4000);
}

async function requireAuth() {
  try {
    const data = await apiRequest("/api/me");
    return data.user;
  } catch {
    window.location.href = "/index.html";
    return null;
  }
}

async function logout() {
  try {
    await apiRequest("/api/logout", { method: "POST" });
  } catch {
    /* ignore */
  }
  window.location.href = "/index.html";
}

function formatDate(dateStr) {
  if (!dateStr) return "-";
  const d = new Date(dateStr + "T00:00:00");
  return d.toLocaleDateString(undefined, { year: "numeric", month: "short", day: "numeric" });
}

function difficultyBadge(difficulty) {
  const cls = {
    Easy: "badge-easy",
    Medium: "badge-medium",
    Hard: "badge-hard",
  }[difficulty] || "badge-medium";
  return `<span class="badge ${cls}">${difficulty}</span>`;
}

function statusBadge(status) {
  const cls = status === "Completed" ? "badge-completed" : "badge-pending";
  return `<span class="badge ${cls}">${status}</span>`;
}

function initSidebar() {
  const toggle = document.getElementById("sidebarToggle");
  const sidebar = document.getElementById("sidebar");
  const overlay = document.getElementById("sidebarOverlay");

  if (toggle && sidebar) {
    toggle.addEventListener("click", () => {
      sidebar.classList.toggle("open");
      overlay?.classList.toggle("show");
    });
  }

  if (overlay) {
    overlay.addEventListener("click", () => {
      sidebar?.classList.remove("open");
      overlay.classList.remove("show");
    });
  }

  const currentPage = window.location.pathname.split("/").pop() || "dashboard.html";
  document.querySelectorAll(".sidebar-nav a").forEach((link) => {
    if (link.getAttribute("href") === currentPage) {
      link.classList.add("active");
    }
  });

  const logoutBtn = document.getElementById("logoutBtn");
  if (logoutBtn) {
    logoutBtn.addEventListener("click", (e) => {
      e.preventDefault();
      logout();
    });
  }
}

function renderAppShell(userName) {
  const userEl = document.getElementById("userNameDisplay");
  if (userEl) userEl.textContent = userName || "Student";

  const dateEl = document.getElementById("navbarDate");
  if (dateEl) {
    dateEl.textContent = new Date().toLocaleDateString(undefined, {
      weekday: "long",
      month: "short",
      day: "numeric",
    });
  }
}
