// Copy buttons, click a picture to zoom, light and dark.
const store = {
  get(k) { try { return localStorage.getItem(k); } catch { return null; } },
  set(k, v) { try { localStorage.setItem(k, v); } catch { /* private window */ } },
};
document.documentElement.dataset.theme = store.get("theme") ||
  (matchMedia("(prefers-color-scheme: dark)").matches ? "dark" : "light");

const theme = document.createElement("button");
theme.id = "theme";
theme.textContent = "Light / dark";
theme.onclick = () => {
  const next = document.documentElement.dataset.theme === "dark" ? "light" : "dark";
  document.documentElement.dataset.theme = next;
  store.set("theme", next);
};
document.body.append(theme);

document.querySelectorAll("pre").forEach(pre => {
  const text = pre.innerText;
  const b = document.createElement("button");
  b.textContent = "Copy";
  b.onclick = () => navigator.clipboard.writeText(text).then(() => b.textContent = "Copied");
  pre.append(b);
});

const zoom = document.createElement("div");
zoom.id = "zoom";
zoom.onclick = () => zoom.style.display = "none";
document.body.append(zoom);
document.querySelectorAll("main img").forEach(img => img.onclick = () => {
  zoom.innerHTML = `<img src="${img.src}" alt="">`;
  zoom.style.display = "block";
});
