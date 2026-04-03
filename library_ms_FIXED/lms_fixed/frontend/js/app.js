/* ============================================================
   Library Management System — Shared JS Utilities
   ============================================================ */

// ── Change this if your Flask runs on a different port ──────
const API_BASE = "http://127.0.0.1:5000/api";

// ── Auth helpers ────────────────────────────────────────────

function getToken()    { return localStorage.getItem("lms_token"); }
function getUser()     { return JSON.parse(localStorage.getItem("lms_user") || "{}"); }
function isAdmin()     { return getUser().role === "admin"; }
function isLoggedIn()  { return !!getToken(); }

function saveSession(data) {
  localStorage.setItem("lms_token", data.token);
  localStorage.setItem("lms_user",  JSON.stringify({ id: data.id, name: data.name, role: data.role }));
}

function clearSession() {
  localStorage.removeItem("lms_token");
  localStorage.removeItem("lms_user");
}

function requireLogin() {
  if (!isLoggedIn()) { window.location.href = "index.html"; }
}

function requireAdmin() {
  requireLogin();
  if (!isAdmin()) { window.location.href = "member.html"; }
}

// ── API fetch wrapper ────────────────────────────────────────

async function api(path, { method = "GET", body, auth = true } = {}) {
  const headers = { "Content-Type": "application/json" };
  if (auth) headers["Authorization"] = `Bearer ${getToken()}`;

  const res = await fetch(`${API_BASE}${path}`, {
    method,
    headers,
    body: body ? JSON.stringify(body) : undefined,
  });

  if (res.status === 401) {
    clearSession();
    window.location.href = "index.html";
    return;
  }

  const json = await res.json().catch(() => ({}));
  if (!res.ok) throw new Error(json.error || `HTTP ${res.status}`);
  return json;
}

// ── Toast ────────────────────────────────────────────────────

function toast(msg, type = "info") {
  let container = document.getElementById("toast-container");
  if (!container) {
    container = document.createElement("div");
    container.id = "toast-container";
    container.className = "toast-container";
    document.body.appendChild(container);
  }

  const el = document.createElement("div");
  el.className = `toast toast-${type}`;
  el.textContent = msg;
  container.appendChild(el);

  setTimeout(() => { el.style.opacity = "0"; el.style.transform = "translateX(40px)"; el.style.transition = "all 0.3s"; setTimeout(() => el.remove(), 300); }, 3500);
}

// ── Modal helpers ─────────────────────────────────────────────

function openModal(id)  { document.getElementById(id)?.classList.add("open"); }
function closeModal(id) { document.getElementById(id)?.classList.remove("open"); }

// Close modal on overlay click
document.addEventListener("click", e => {
  if (e.target.classList.contains("modal-overlay")) {
    e.target.classList.remove("open");
  }
});

// ── Table builder ─────────────────────────────────────────────

function buildTable(containerId, columns, rows, actionsFn = null) {
  const wrap  = document.getElementById(containerId);
  if (!wrap) return;

  if (!rows || rows.length === 0) {
    wrap.innerHTML = `<div class="empty-state"><div class="icon">📭</div><p>No records found</p></div>`;
    return;
  }

  const thead = columns.map(c => `<th>${c.label}</th>`).join("");
  const tbody = rows.map(row => {
    const cells = columns.map(c => {
      const val = typeof c.render === "function" ? c.render(row) : (row[c.key] ?? "—");
      return `<td>${val}</td>`;
    }).join("");
    const actions = actionsFn ? `<td>${actionsFn(row)}</td>` : "";
    const overdue = row.status === "overdue" || (row.status === "issued" && row.days_overdue > 0) ? " class=\"overdue-row\"" : "";
    return `<tr${overdue}>${cells}${actions}</tr>`;
  }).join("");

  const actHeader = actionsFn ? "<th>Actions</th>" : "";
  wrap.innerHTML = `
    <div class="table-wrap">
      <table>
        <thead><tr>${thead}${actHeader}</tr></thead>
        <tbody>${tbody}</tbody>
      </table>
    </div>`;
}

// ── Sidebar init ──────────────────────────────────────────────

function initSidebar(activePage) {
  const user = getUser();
  document.getElementById("sidebar-name")?.innerText && (document.getElementById("sidebar-name").textContent = user.name || "User");
  document.getElementById("sidebar-role")?.innerText && (document.getElementById("sidebar-role").textContent = user.role?.toUpperCase() || "");

  // Set name/role safely
  const nameEl = document.getElementById("sidebar-name");
  const roleEl = document.getElementById("sidebar-role");
  if (nameEl) nameEl.textContent = user.name || "User";
  if (roleEl) roleEl.textContent = user.role?.toUpperCase() || "";

  // Mark active link
  document.querySelectorAll(".nav-link[data-page]").forEach(el => {
    if (el.dataset.page === activePage) el.classList.add("active");
  });

  // Logout
  document.getElementById("btn-logout")?.addEventListener("click", () => {
    clearSession();
    window.location.href = "index.html";
  });

  // Hide admin-only nav items for members
  if (!isAdmin()) {
    document.querySelectorAll(".admin-only").forEach(el => el.style.display = "none");
  }
}

// ── Format helpers ─────────────────────────────────────────────

function fmtDate(d) {
  if (!d) return "—";
  return new Date(d).toLocaleDateString("en-IN", { day: "2-digit", month: "short", year: "numeric" });
}

function fmtMoney(n) {
  return `₹${parseFloat(n || 0).toFixed(2)}`;
}

function badgeStatus(status) {
  const map = { issued: "badge-issued", returned: "badge-returned", overdue: "badge-overdue", lost: "badge-overdue" };
  return `<span class="badge ${map[status] || ''}">${status}</span>`;
}

function badgeYesNo(val, yes = "Yes", no = "No") {
  return val ? `<span class="badge badge-active">${yes}</span>` : `<span class="badge badge-inactive">${no}</span>`;
}
