(() => {
  "use strict";

  const STORAGE_KEYS = {
    favorites: "little-shelf:favorites:v1",
    submissions: "little-shelf:submissions:v1"
  };
  const coverPalette = ["#e7c75d", "#9fb8d8", "#dc8a72", "#a9bfa0", "#d8b9cf", "#e6d8bd"];
  const state = { age: "all", category: "all", query: "", favoritesOnly: false };
  const $ = (selector, root = document) => root.querySelector(selector);
  const $$ = (selector, root = document) => [...root.querySelectorAll(selector)];
  const books = Array.isArray(window.LITTLE_SHELF_BOOKS) ? window.LITTLE_SHELF_BOOKS.filter(isPublished) : [];
  const favorites = new Set(readJSON(STORAGE_KEYS.favorites, []));
  let toastTimer;

  function isPublished(book) {
    return book && book.review_status === "approved" && Number.isInteger(book.age_min) && Number.isInteger(book.age_max);
  }

  function readJSON(key, fallback) {
    try {
      const value = JSON.parse(localStorage.getItem(key));
      return value ?? fallback;
    } catch {
      return fallback;
    }
  }

  function writeJSON(key, value) {
    try {
      localStorage.setItem(key, JSON.stringify(value));
      return true;
    } catch {
      showToast("浏览器存储不可用，本次内容未能保存");
      return false;
    }
  }

  function showToast(message) {
    const toast = $("#toast");
    toast.textContent = message;
    toast.classList.add("show");
    clearTimeout(toastTimer);
    toastTimer = setTimeout(() => toast.classList.remove("show"), 2600);
  }

  function escapeHTML(value) {
    return String(value ?? "").replace(/[&<>'"]/g, char => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", "'": "&#39;", '"': "&quot;" }[char]));
  }

  function colorFor(id) {
    const hash = [...String(id)].reduce((sum, char) => sum + char.charCodeAt(0), 0);
    return coverPalette[hash % coverPalette.length];
  }

  function ageLabel(book) {
    return `${book.age_min}–${book.age_max} 岁`;
  }

  function matchesAge(book, age) {
    if (age === "all") return true;
    const [min, max] = age.split("-").map(Number);
    return book.age_min === min && book.age_max === max;
  }

  function filteredBooks() {
    const query = state.query.trim().toLocaleLowerCase("zh-CN");
    return books.filter(book => {
      if (!matchesAge(book, state.age)) return false;
      if (state.category !== "all" && !book.categories?.includes(state.category)) return false;
      if (state.favoritesOnly && !favorites.has(book.id)) return false;
      if (!query) return true;
      return [book.title, book.original_title, book.author, book.summary, ...(book.aliases || []), ...(book.tags || []), ...(book.categories || [])]
        .join(" ").toLocaleLowerCase("zh-CN").includes(query);
    });
  }

  function renderCategories() {
    const counts = new Map();
    books.forEach(book => (book.categories || []).forEach(category => counts.set(category, (counts.get(category) || 0) + 1)));
    const categories = [...counts.entries()].sort((a, b) => b[1] - a[1] || a[0].localeCompare(b[0], "zh-CN"));
    $("#category-filters").innerHTML = [
      `<button class="category-button is-active" type="button" data-category="all">全部主题</button>`,
      ...categories.map(([name, count]) => `<button class="category-button" type="button" data-category="${escapeHTML(name)}">${escapeHTML(name)} <span>${count}</span></button>`)
    ].join("");
  }

  function coverMarkup(book, detail = false) {
    const fallback = `<div class="cover-fallback" style="--cover-color:${colorFor(book.id)}"><span>${escapeHTML(book.title)}</span><small>${escapeHTML(book.author || "小小书架")}</small></div>`;
    const image = book.cover_url
      ? `<img src="${escapeHTML(book.cover_url)}" alt="《${escapeHTML(book.title)}》封面" loading="${detail ? "eager" : "lazy"}" onerror="this.style.display='none'">`
      : "";
    return image + fallback;
  }

  function renderBooks() {
    const list = filteredBooks();
    const grid = $("#book-grid");
    $("#result-summary").textContent = list.length
      ? `找到 ${list.length} 本适合一起读的书${state.age !== "all" ? ` · ${state.age.replace("-", "–")} 岁` : ""}`
      : "没有符合条件的书";
    grid.innerHTML = list.map(book => `
      <article class="book-card">
        <button class="book-cover-button" type="button" data-book-id="${escapeHTML(book.id)}" aria-label="查看《${escapeHTML(book.title)}》详情">
          <div class="cover-stage">
            <span class="age-badge">${ageLabel(book)}</span>
            ${coverMarkup(book)}
          </div>
        </button>
        <button class="favorite-button" type="button" data-favorite-id="${escapeHTML(book.id)}" aria-pressed="${favorites.has(book.id)}" aria-label="${favorites.has(book.id) ? "取消收藏" : "收藏"}《${escapeHTML(book.title)}》">${favorites.has(book.id) ? "♥" : "♡"}</button>
        <div class="book-info">
          <h3><button class="text-button" type="button" data-book-id="${escapeHTML(book.id)}">《${escapeHTML(book.title)}》</button></h3>
          <p class="book-author">${escapeHTML(book.author || "作者待核对")}</p>
          <div class="book-meta"><span>${escapeHTML(book.difficulty || "亲子共读")}</span><span>约 ${Number(book.minutes) || 5} 分钟</span></div>
        </div>
      </article>`).join("");
    $("#empty-state").hidden = list.length > 0;
    syncFilterUI();
  }

  function syncFilterUI() {
    $$("[data-filter-age]").forEach(button => {
      const active = button.dataset.filterAge === state.age;
      button.classList.toggle("is-active", active);
      button.setAttribute("aria-pressed", String(active));
    });
    $$("[data-category]").forEach(button => button.classList.toggle("is-active", button.dataset.category === state.category));
    $("#favorites-only").checked = state.favoritesOnly;
  }

  function toggleFavorite(id) {
    if (favorites.has(id)) {
      favorites.delete(id);
      showToast("已从收藏中移除");
    } else {
      favorites.add(id);
      showToast("已收藏，下次打开还在");
    }
    writeJSON(STORAGE_KEYS.favorites, [...favorites]);
    renderBooks();
  }

  function openBook(id) {
    const book = books.find(item => item.id === id);
    if (!book) return;
    const isFavorite = favorites.has(id);
    const sources = (book.source_urls || []).filter(Boolean);
    const contentSources = (book.content_sources || []).filter(Boolean);
    $("#dialog-content").innerHTML = `
      <div class="detail-layout">
        <div class="detail-cover">${coverMarkup(book, true)}</div>
        <div class="detail-copy">
          <span class="age-badge" style="position:static;display:inline-block;box-shadow:none">${ageLabel(book)}</span>
          <h2 id="dialog-book-title">《${escapeHTML(book.title)}》</h2>
          <p class="detail-author">${escapeHTML(book.author || "作者待核对")}${book.illustrator ? ` · 绘 ${escapeHTML(book.illustrator)}` : ""}${book.translator ? ` · ${escapeHTML(book.translator)} 译` : ""}</p>
          ${book.publisher || book.published_year || book.isbn || book.edition ? `<p class="detail-edition">${[book.publisher, book.published_year ? String(book.published_year) : "", book.isbn, book.edition].filter(Boolean).map(escapeHTML).join(" · ")}</p>` : ""}
          <div class="detail-tags">${(book.categories || []).map(item => `<span>${escapeHTML(item)}</span>`).join("")}${(book.tags || []).slice(0, 2).map(item => `<span>${escapeHTML(item)}</span>`).join("")}</div>
          <h3>为什么值得读</h3><p>${escapeHTML(book.why_read)}</p>
          <h3>这本书讲什么</h3><p>${escapeHTML(book.summary)}</p>
          <h3>今天可以这样共读</h3><p>${escapeHTML(book.reading_tip)}</p>
          <div class="detail-actions">
            <button class="button button-primary" type="button" data-favorite-id="${escapeHTML(book.id)}" aria-pressed="${isFavorite}">${isFavorite ? "♥ 已收藏" : "♡ 收藏这本书"}</button>
            <button class="button button-quiet" type="button" data-share-id="${escapeHTML(book.id)}">复制分享链接</button>
          </div>
          ${sources.length ? `<p class="detail-source">书目来源：${sources.map((url, index) => `<a href="${escapeHTML(url)}" target="_blank" rel="noopener noreferrer">来源 ${index + 1}</a>`).join(" · ")}<br>推荐理由由小小书架编辑整理。</p>` : (book.source_note ? '<p class="detail-source">来源：' + escapeHTML(book.source_note) + '<br>推荐理由由小小书架编辑整理。</p>' : '<p class="detail-source">书目信息待补充来源；推荐理由由小小书架编辑整理。</p>')}
          ${contentSources.length ? `<p class="detail-source detail-content-source">内容参考：${contentSources.map((url, index) => `<a href="${escapeHTML(url)}" target="_blank" rel="noopener noreferrer">参考 ${index + 1}</a>`).join(" · ")}<br>用于核对情节，不作为书目依据。</p>` : ""}
        </div>
      </div>`;
    $("#book-dialog").showModal();
  }

  function setAge(age, scroll = true) {
    state.age = age;
    renderBooks();
    if (scroll) $("#library").scrollIntoView({ behavior: matchMedia("(prefers-reduced-motion: reduce)").matches ? "auto" : "smooth" });
  }

  function resetFilters() {
    Object.assign(state, { age: "all", category: "all", query: "", favoritesOnly: false });
    $("#search-input").value = "";
    renderBooks();
  }

  function surprisePick() {
    if (!books.length) return showToast("书架还是空的");
    const pool = state.age === "all" ? books : books.filter(book => matchesAge(book, state.age));
    const book = pool[Math.floor(Math.random() * pool.length)];
    openBook(book.id);
  }

  async function copyText(text) {
    try {
      await navigator.clipboard.writeText(text);
      showToast("链接已复制");
    } catch {
      const input = document.createElement("textarea");
      input.value = text;
      document.body.appendChild(input);
      input.select();
      const copied = document.execCommand("copy");
      input.remove();
      showToast(copied ? "链接已复制" : "复制失败，请从地址栏复制");
    }
  }

  function exportSubmissions() {
    const submissions = readJSON(STORAGE_KEYS.submissions, []);
    if (!submissions.length) return showToast("还没有待导出的推荐");
    const blob = new Blob([JSON.stringify({ schema_version: 1, exported_at: new Date().toISOString(), submissions }, null, 2)], { type: "application/json" });
    const url = URL.createObjectURL(blob);
    const anchor = document.createElement("a");
    anchor.href = url;
    anchor.download = `little-shelf-submissions-${new Date().toISOString().slice(0, 10)}.json`;
    anchor.click();
    setTimeout(() => URL.revokeObjectURL(url), 1000);
    showToast("已导出，发给维护者即可审核");
  }

  document.addEventListener("click", event => {
    const ageButton = event.target.closest("[data-age]");
    if (ageButton) return setAge(ageButton.dataset.age);
    const filterAge = event.target.closest("[data-filter-age]");
    if (filterAge) { state.age = filterAge.dataset.filterAge; return renderBooks(); }
    const category = event.target.closest("[data-category]");
    if (category) { state.category = category.dataset.category; return renderBooks(); }
    const favorite = event.target.closest("[data-favorite-id]");
    if (favorite) return toggleFavorite(favorite.dataset.favoriteId);
    const bookButton = event.target.closest("[data-book-id]");
    if (bookButton) return openBook(bookButton.dataset.bookId);
    const share = event.target.closest("[data-share-id]");
    if (share) {
      const url = new URL(location.href);
      url.hash = `book=${encodeURIComponent(share.dataset.shareId)}`;
      return copyText(url.href);
    }
    if (event.target.closest("[data-open-submit]")) return $("#submit-dialog").showModal();
    if (event.target.closest("[data-open-method]")) return $("#method-dialog").showModal();
    if (event.target.closest("[data-close-dialog]")) return event.target.closest("dialog").close();
  });

  $$("dialog").forEach(dialog => dialog.addEventListener("click", event => {
    if (event.target === dialog) {
      const rect = dialog.getBoundingClientRect();
      if (event.clientX < rect.left || event.clientX > rect.right || event.clientY < rect.top || event.clientY > rect.bottom) dialog.close();
    }
  }));

  $("#search-input").addEventListener("input", event => { state.query = event.target.value; renderBooks(); });
  $("#favorites-only").addEventListener("change", event => { state.favoritesOnly = event.target.checked; renderBooks(); });
  $("#reset-filters").addEventListener("click", resetFilters);
  $("#surprise-button").addEventListener("click", surprisePick);
  $("#export-submissions").addEventListener("click", exportSubmissions);

  $("#submit-form").addEventListener("submit", event => {
    event.preventDefault();
    const data = new FormData(event.currentTarget);
    const item = {
      id: `parent-${Date.now()}`,
      title: String(data.get("title")).trim(),
      author: String(data.get("author")).trim(),
      age: String(data.get("age")),
      source_url: String(data.get("source_url")).trim(),
      reason: String(data.get("reason")).trim(),
      submitted_at: new Date().toISOString(),
      review_status: "pending"
    };
    if (item.title.length < 1 || item.reason.length < 10) return;
    const submissions = readJSON(STORAGE_KEYS.submissions, []);
    submissions.push(item);
    if (!writeJSON(STORAGE_KEYS.submissions, submissions)) return;
    event.currentTarget.reset();
    $("#form-status").textContent = "已保存在这个浏览器里。点击“导出待审核 JSON”即可交给维护者。";
  });

  const hashBook = new URLSearchParams(location.hash.slice(1)).get("book");
  renderCategories();
  renderBooks();
  if (hashBook) openBook(hashBook);
})();
