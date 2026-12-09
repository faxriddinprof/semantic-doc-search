// Kichik progressive-enhancement skriptlari (framework'siz). HTMX alohida ulanadi.

// Yorug'/qorong'i rejim — tanlov localStorage'da saqlanadi
document.addEventListener("click", (event) => {
  if (!event.target.closest("[data-theme-toggle]")) return;
  const root = document.documentElement;
  root.dataset.theme = root.dataset.theme === "dark" ? "light" : "dark";
  localStorage.setItem("theme", root.dataset.theme);
});

// "/" — qidiruv maydoniga fokus
document.addEventListener("keydown", (event) => {
  const tag = document.activeElement?.tagName;
  if (event.key !== "/" || tag === "INPUT" || tag === "TEXTAREA") return;
  const input = document.querySelector('input[type="search"]');
  if (input) {
    event.preventDefault();
    input.focus();
    input.select();
  }
});

// Natija matnini bosganda to'liq ochish/yopish
document.addEventListener("click", (event) => {
  const text = event.target.closest("[data-clamp]");
  if (text && !window.getSelection()?.toString()) text.classList.toggle("is-open");
});

// Yuklash zonasi: drag-and-drop, fayl tanlanganda avtomatik yuborish, progress
function initUploadZone(zone) {
  if (zone.dataset.ready) return;
  zone.dataset.ready = "1";
  const input = zone.querySelector('input[type="file"]');
  const box = zone.querySelector(".upload-zone__progress");
  const bar = zone.querySelector("[data-upload-bar]");
  const text = zone.querySelector("[data-upload-text]");
  const submit = () => window.htmx ? htmx.trigger(zone, "submit") : zone.requestSubmit();

  ["dragenter", "dragover"].forEach((name) => zone.addEventListener(name, (e) => {
    e.preventDefault();
    zone.classList.add("is-dragover");
  }));
  ["dragleave", "drop"].forEach((name) => zone.addEventListener(name, (e) => {
    e.preventDefault();
    zone.classList.remove("is-dragover");
  }));
  zone.addEventListener("drop", (e) => {
    const files = [...e.dataTransfer.files].filter((f) => f.name.toLowerCase().endsWith(".pdf"));
    if (!files.length) return;
    const transfer = new DataTransfer();
    files.forEach((f) => transfer.items.add(f));
    input.files = transfer.files;
    submit();
  });
  input.addEventListener("change", () => input.files.length && submit());

  zone.addEventListener("htmx:beforeRequest", () => {
    box.hidden = false;
    bar.style.width = "0";
    text.textContent = `${input.files.length} ta fayl yuklanmoqda…`;
  });
  zone.addEventListener("htmx:xhr:progress", (e) => {
    if (!e.detail.lengthComputable) return;
    const pct = Math.round((100 * e.detail.loaded) / e.detail.total);
    bar.style.width = `${pct}%`;
    text.textContent = pct < 100 ? `Yuklanmoqda… ${pct}%` : "Tekshirilmoqda…";
  });
  zone.addEventListener("htmx:afterRequest", () => {
    box.hidden = true;
    zone.reset();
  });
}

document.addEventListener("DOMContentLoaded", () => {
  document.querySelectorAll("[data-upload-zone]").forEach(initUploadZone);
});
