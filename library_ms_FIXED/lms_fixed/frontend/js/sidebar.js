/* ============================================================
   Sidebar HTML generator
   ============================================================ */

function renderSidebar(activePage) {
  const adminLinks = `
    <div class="nav-section-label">Management</div>
    <a class="nav-link admin-only" data-page="books" href="books.html">
      <span class="icon">📚</span> Books
    </a>
    <a class="nav-link admin-only" data-page="members" href="members.html">
      <span class="icon">👥</span> Members
    </a>
    <a class="nav-link admin-only" data-page="transactions" href="transactions.html">
      <span class="icon">🔄</span> Transactions
    </a>
    <div class="nav-section-label">Analytics</div>
    <a class="nav-link admin-only" data-page="reports" href="reports.html">
      <span class="icon">📈</span> Reports
    </a>
  `;

  const memberLinks = `
    <div class="nav-section-label">Library</div>
    <a class="nav-link" data-page="member" href="member.html">
      <span class="icon">🏠</span> My Dashboard
    </a>
  `;

  const html = `
    <div class="sidebar-brand">
      <div class="logo"><span>📚</span> Library MS</div>
      <div class="subtitle">Arka Jain University</div>
    </div>
    <div class="sidebar-user">
      <div class="user-name" id="sidebar-name">…</div>
      <div class="user-role" id="sidebar-role">…</div>
    </div>
    <nav class="sidebar-nav">
      <a class="nav-link admin-only" data-page="dashboard" href="dashboard.html">
        <span class="icon">📊</span> Dashboard
      </a>
      ${adminLinks}
      <div class="nav-section-label">Account</div>
      <a class="nav-link" data-page="profile" href="profile.html">
        <span class="icon">⚙️</span> Profile
      </a>
    </nav>
    <div class="sidebar-footer">
      <button class="btn-logout" id="btn-logout">🚪 Logout</button>
    </div>
  `;

  document.getElementById("sidebar-root").innerHTML = html;
  initSidebar(activePage);
}
