(() => {
  "use strict";
  const KEY = ["little", "shelf", "submissions", "v1"].join(":");
  const list = document.querySelector("#submission-list");
  const status = document.querySelector("#admin-status");
  const escapeHTML = value => String(value ?? "").replace(/[&<>'"]/g, char => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", "'": "&#39;", '"': "&quot;" }[char]));
  function read() { try { return JSON.parse(localStorage.getItem(KEY)) || []; } catch { return []; } }
  function render() {
    const items = read();
    list.innerHTML = items.length ? items.map(item => `
      <article class="submission-item">
        <h3>《${escapeHTML(item.title)}》 · ${escapeHTML(item.age)}</h3>
        <p>作者：${escapeHTML(item.author || "未填写")}</p>
        <p>${escapeHTML(item.reason)}</p>
        ${item.source_url ? `<p><a href="${escapeHTML(item.source_url)}" target="_blank" rel="noopener noreferrer">查看来源链接</a></p>` : ""}
        <small>提交于 ${escapeHTML(new Date(item.submitted_at).toLocaleString("zh-CN"))} · 待审核</small>
      </article>`).join("") : '<div class="empty-state"><h3>暂无待审核推荐</h3><p>在首页提交一本书后，会出现在这里。</p></div>';
  }
  document.querySelector("#export-button").addEventListener("click", () => {
    const items = read();
    if (!items.length) { status.textContent = "没有可导出的内容。"; return; }
    const blob = new Blob([JSON.stringify({ schema_version: 1, exported_at: new Date().toISOString(), submissions: items }, null, 2)], { type: "application/json" });
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url; a.download = `little-shelf-submissions-${new Date().toISOString().slice(0, 10)}.json`; a.click();
    setTimeout(() => URL.revokeObjectURL(url), 1000);
    status.textContent = "已导出。";
  });
  document.querySelector("#clear-button").addEventListener("click", () => {
    if (!itemsLength()) { status.textContent = "队列已经是空的。"; return; }
    if (!confirm("确定清空当前浏览器里的全部推荐吗？此操作不可撤销，建议先导出。")) return;
    localStorage.removeItem(KEY); render(); status.textContent = "本地队列已清空。";
  });
  function itemsLength() { return read().length; }
  render();
})();
