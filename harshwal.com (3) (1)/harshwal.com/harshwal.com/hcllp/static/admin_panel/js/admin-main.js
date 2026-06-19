(function () {
  function qs(sel, root) {
    return (root || document).querySelector(sel);
  }
  function qsa(sel, root) {
    return Array.from((root || document).querySelectorAll(sel));
  }

  document.addEventListener("DOMContentLoaded", function () {
    const sidebar = qs("#adminSidebar");
    const sidebarToggle = qs("#sidebarToggle");
    const mobileToggle = qs("#mobileMenuToggle");
    const sidebarSearch = qs("#sidebar-search");
    const userBtn = qs("#userMenuBtn");
    const userDropdown = qs("#userDropdown");

    const SIDEBAR_STORAGE_KEY = "hcllp_sidebar_open_groups";

    function getGroupId(group) {
      const span = group.querySelector(".nav-group-header span");
      return span ? span.textContent.trim() : null;
    }

    function saveOpenGroups() {
      const open = qsa(".nav-group.open")
        .map(getGroupId)
        .filter(Boolean);
      localStorage.setItem(SIDEBAR_STORAGE_KEY, JSON.stringify(open));
    }

    function restoreOpenGroups() {
      // First, auto-open any group that contains an active link
      qsa(".nav-group").forEach(function (group) {
        if (group.querySelector(".nav-link.active")) {
          group.classList.add("open");
        }
      });
      // Then restore any additionally saved groups from localStorage
      try {
        const saved = JSON.parse(localStorage.getItem(SIDEBAR_STORAGE_KEY) || "[]");
        qsa(".nav-group").forEach(function (group) {
          const id = getGroupId(group);
          if (id && saved.includes(id)) {
            group.classList.add("open");
          }
        });
      } catch (e) {}
    }

    function closeAllDropdowns() {
      qsa(".nav-group").forEach(function (group) {
        group.classList.remove("open");
      });
      saveOpenGroups();
    }

    restoreOpenGroups();

    if (sidebarToggle && sidebar) {
      sidebarToggle.addEventListener("click", function () {
        sidebar.classList.toggle("collapsed");
        // Close all dropdowns whenever sidebar collapses
        if (sidebar.classList.contains("collapsed")) {
          closeAllDropdowns();
        }
      });
    }

    if (mobileToggle && sidebar) {
      mobileToggle.addEventListener("click", function () {
        sidebar.classList.toggle("mobile-open");
      });
    }

    qsa(".nav-group-header").forEach((header) => {
      header.addEventListener("click", function () {
        const group = header.closest(".nav-group");
        if (!group) return;
        // Prevent expanding dropdown when sidebar is collapsed
        if (sidebar && sidebar.classList.contains("collapsed")) return;
        group.classList.toggle("open");
        saveOpenGroups();
      });
    });

    if (sidebarSearch) {
      sidebarSearch.addEventListener("input", function (e) {
        const q = (e.target.value || "").toLowerCase().trim();
        const links = qsa("#navMenu a.nav-link");
        if (!q) {
          links.forEach((a) => (a.closest("li").style.display = ""));
          return;
        }
        links.forEach((a) => {
          const txt = (a.textContent || "").toLowerCase();
          a.closest("li").style.display = txt.includes(q) ? "" : "none";
        });
      });
    }

    if (userBtn && userDropdown) {
      userBtn.addEventListener("click", function (e) {
        e.preventDefault();
        userDropdown.classList.toggle("open");
      });
    }

    document.addEventListener("click", function (e) {
      if (userDropdown && userDropdown.classList.contains("open")) {
        if (userBtn && (userBtn === e.target || userBtn.contains(e.target))) return;
        if (userDropdown.contains(e.target)) return;
        userDropdown.classList.remove("open");
      }
    });
  });
})();
