const API = "/api/resources";
const $ = (sel) => document.querySelector(sel);

const listEl = $("#list");
const emptyEl = $("#empty");
const formEl = $("#add-form");
const msgEl = $("#form-msg");
const searchEl = $("#search");
const filterEl = $("#filter");
const healthEl = $("#health");
const datalistEl = $("#categories");

function showMsg(text, isError = false) {
  msgEl.textContent = text;
  msgEl.className = "msg" + (isError ? " error" : "");
}

async function checkHealth() {
  try {
    const res = await fetch("/health");
    healthEl.textContent = res.ok ? "DB: connected" : "DB: lỗi kết nối";
    healthEl.className = "badge " + (res.ok ? "ok" : "bad");
  } catch {
    healthEl.textContent = "API: không phản hồi";
    healthEl.className = "badge bad";
  }
}

async function loadCategories() {
  const res = await fetch("/api/categories");
  if (!res.ok) return;
  const cats = await res.json();
  const current = filterEl.value;

  filterEl.replaceChildren(new Option("Tất cả danh mục", ""));
  cats.forEach((c) => filterEl.append(new Option(c, c)));
  filterEl.value = cats.includes(current) ? current : "";

  datalistEl.replaceChildren(...cats.map((c) => new Option(c, c)));
}

async function loadResources() {
  const params = new URLSearchParams();
  if (searchEl.value.trim()) params.set("q", searchEl.value.trim());
  if (filterEl.value) params.set("category", filterEl.value);

  const res = await fetch(`${API}?${params}`);
  if (!res.ok) return showMsg("Không tải được danh sách", true);
  render(await res.json());
}

function render(items) {
  listEl.replaceChildren();
  emptyEl.hidden = items.length > 0;

  for (const it of items) {
    const li = document.createElement("li");

    const head = document.createElement("div");
    head.className = "item-head";

    const a = document.createElement("a");
    a.href = it.url;
    a.textContent = it.title;
    a.target = "_blank";
    a.rel = "noopener noreferrer";

    const tag = document.createElement("span");
    tag.className = "tag";
    tag.textContent = it.category;

    const del = document.createElement("button");
    del.className = "del";
    del.textContent = "Xoá";
    del.addEventListener("click", () => removeResource(it));

    head.append(a, tag, del);
    li.append(head);

    if (it.description) {
      const p = document.createElement("p");
      p.textContent = it.description;
      li.append(p);
    }

    const small = document.createElement("small");
    small.textContent = `${it.url} · ${new Date(it.created_at).toLocaleString("vi-VN")}`;
    li.append(small);

    listEl.append(li);
  }
}

async function removeResource(it) {
  if (!confirm(`Xoá "${it.title}"?`)) return;
  const res = await fetch(`${API}/${it.id}`, { method: "DELETE" });
  if (res.ok || res.status === 404) await refresh();
  else showMsg("Xoá thất bại", true);
}

formEl.addEventListener("submit", async (e) => {
  e.preventDefault();
  const data = Object.fromEntries(new FormData(formEl));
  if (!data.category.trim()) delete data.category;
  if (!data.description.trim()) delete data.description;

  const res = await fetch(API, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(data),
  });

  if (res.ok) {
    formEl.reset();
    showMsg("Đã thêm ✔");
    await refresh();
  } else if (res.status === 422) {
    showMsg("Dữ liệu không hợp lệ (URL phải bắt đầu bằng http:// hoặc https://)", true);
  } else {
    showMsg("Lỗi server, thử lại sau", true);
  }
});

let timer;
searchEl.addEventListener("input", () => {
  clearTimeout(timer);
  timer = setTimeout(loadResources, 250);
});
filterEl.addEventListener("change", loadResources);

async function refresh() {
  await loadCategories();
  await loadResources();
}

checkHealth();
setInterval(checkHealth, 15000);
refresh();