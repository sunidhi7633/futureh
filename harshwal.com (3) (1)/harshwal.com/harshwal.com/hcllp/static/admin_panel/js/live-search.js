class GlobalSearch {
  constructor() {
    this.searchInput = document.getElementById("global-search");
    this.resultsContainer = document.getElementById("search-results");
    this.searchData = [];
    if (!this.searchInput || !this.resultsContainer) return;
    this.init();
  }

  init() {
    this.loadSearchData();
    this.setupEventListeners();
    this.setupKeyboardShortcuts();
  }

  async loadSearchData() {
    const url = document.body.dataset.searchUrl;
    if (!url) return;
    try {
      const resp = await fetch(url);
      if (!resp.ok) return;
      this.searchData = await resp.json();
    } catch (_) {
      // ignore
    }
  }

  setupEventListeners() {
    this.searchInput.addEventListener("input", (e) => {
      this.performSearch(e.target.value);
    });

    document.addEventListener("click", (e) => {
      if (e.target === this.searchInput || this.searchInput.contains(e.target)) return;
      if (this.resultsContainer.contains(e.target)) return;
      this.resultsContainer.classList.remove("active");
    });
  }

  setupKeyboardShortcuts() {
    document.addEventListener("keydown", (e) => {
      if ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === "k") {
        e.preventDefault();
        this.searchInput.focus();
      }
    });

    this.searchInput.addEventListener("keydown", (e) => {
      if (e.key === "Escape") {
        this.searchInput.value = "";
        this.resultsContainer.classList.remove("active");
      }
    });
  }

  performSearch(query) {
    const q = (query || "").trim();
    if (q.length < 2) {
      this.resultsContainer.classList.remove("active");
      return;
    }

    const ql = q.toLowerCase();
    const results = this.searchData.filter((item) => {
      const title = (item.title || "").toLowerCase();
      const description = (item.description || "").toLowerCase();
      const tags = Array.isArray(item.tags) ? item.tags : [];
      return (
        title.includes(ql) ||
        description.includes(ql) ||
        tags.some((t) => String(t).toLowerCase().includes(ql))
      );
    });

    this.displayResults(results.slice(0, 10), q);
  }

  displayResults(results, query) {
    if (!results.length) {
      this.resultsContainer.innerHTML = '<div class="no-results">No results found</div>';
      this.resultsContainer.classList.add("active");
      return;
    }

    this.resultsContainer.innerHTML = results
      .map((r) => {
        const icon = r.icon ? `fas ${r.icon}` : "fas fa-magnifying-glass";
        return `
          <a href="${r.url}" class="search-result-item">
            <i class="${icon}"></i>
            <div>
              <strong>${this.highlightText(this.escapeHtml(r.title || ""), query)}</strong>
              <small>${this.escapeHtml(r.type || "")}</small>
            </div>
          </a>
        `;
      })
      .join("");
    this.resultsContainer.classList.add("active");
  }

  highlightText(text, query) {
    const safeQuery = String(query).replace(/[.*+?^${}()|[\]\\]/g, "\\$&");
    const regex = new RegExp(`(${safeQuery})`, "gi");
    return text.replace(regex, "<mark>$1</mark>");
  }

  escapeHtml(str) {
    return String(str)
      .replaceAll("&", "&amp;")
      .replaceAll("<", "&lt;")
      .replaceAll(">", "&gt;")
      .replaceAll('"', "&quot;")
      .replaceAll("'", "&#039;");
  }
}

document.addEventListener("DOMContentLoaded", () => new GlobalSearch());

