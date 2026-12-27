// Shared by every chapter: side menu, progress ticks, copy buttons, zoom, quiz, light and dark.
const CHAPTERS = [
  ["00-setup", "Set up"],
  ["01-three-signals", "Metrics, traces, logs"],
  ["02-install-by-hand", "Install the tools by hand"],
  ["03-prometheus-collects", "How Prometheus collects"],
  ["04-metrics-in-code", "Metrics in your code"],
  ["05-promql", "Asking questions: PromQL"],
  ["06-traces-and-tempo", "Traces and Tempo"],
  ["07-tracing-in-code", "Tracing in your code"],
  ["08-traceql", "Finding traces: TraceQL"],
  ["09-dashboards", "Dashboards"],
  ["10-alerts", "Alerts"],
  ["11-break-and-fix", "Break it and fix it"],
  ["12-production", "Privacy, sampling, production"],
  ["13-your-project", "Add it to your project"],
];
const store = {
  get(k) { try { return localStorage.getItem(k); } catch { return null; } },
  set(k, v) { try { localStorage.setItem(k, v); } catch { /* private window */ } },
};
document.documentElement.dataset.theme = store.get("theme") ||
  (matchMedia("(prefers-color-scheme: dark)").matches ? "dark" : "light");

document.addEventListener("DOMContentLoaded", () => {
  const here = document.body.dataset.chapter || "";
  const base = here ? "" : "chapters/";
  const nav = document.createElement("nav");
  nav.innerHTML = `<b>AI Observability</b><a href="${here ? "../index.html" : "index.html"}">Home</a>` +
    CHAPTERS.map(([id, title], i) =>
      `<a href="${base}${id}.html" class="${id === here ? "here" : ""} ${store.get("done:" + id) ? "done" : ""}">${i}. ${title}</a>`).join("");
  document.body.prepend(nav);

  const main = document.querySelector("main");
  const at = CHAPTERS.findIndex(c => c[0] === here);
  if (at >= 0) {
    const link = (i, text) => CHAPTERS[i] ? `<a href="${CHAPTERS[i][0]}.html">${text}: ${CHAPTERS[i][1]}</a>` : "<span></span>";
    const done = document.createElement("p");
    done.innerHTML = "<button>I finished this chapter</button>";
    done.firstChild.onclick = () => { store.set("done:" + here, "1"); nav.querySelector(".here").classList.add("done"); };
    const pager = document.createElement("div");
    pager.className = "pager";
    pager.innerHTML = link(at - 1, "Back") + link(at + 1, "Next");
    main.append(done, pager);
  }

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
  document.querySelectorAll("figure img").forEach(img => img.onclick = () => {
    zoom.innerHTML = `<img src="${img.src}" alt="">`;
    zoom.style.display = "block";
  });

  // <div class="quiz" data-answer="1" data-why="..."> holds one button per choice.
  document.querySelectorAll(".quiz").forEach(q => {
    const why = document.createElement("p");
    why.className = "why";
    q.append(why);
    q.querySelectorAll("button").forEach((b, i) => b.onclick = () => {
      q.querySelectorAll("button").forEach(x => x.classList.remove("right", "wrong"));
      const ok = i === Number(q.dataset.answer);
      b.classList.add(ok ? "right" : "wrong");
      why.textContent = ok ? "Right. " + q.dataset.why : "Not yet. Try another.";
    });
  });
});
