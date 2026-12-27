// The playable diagrams. A chapter holds <div class="play" data-play="name"></div>.
// Every one is pretend: it teaches the idea, and the real tool follows.
(() => {
  const el = (box, html) => { box.innerHTML = '<p class="pretend">Pretend version. It runs in this page only.</p>' + html; return q => box.querySelector(q); };
  const buttons = (list) => '<div class="row">' + list.map(([id, t]) => `<button data-id="${id}">${t}</button>`).join("") + "</div>";
  const on = (box, fn) => box.querySelectorAll("button[data-id]").forEach(b => b.onclick = () => fn(b.dataset.id, b));
  const bar = (label, from, width, colour, note = "") =>
    `<div style="display:flex;gap:8px;align-items:center;margin:3px 0"><span style="width:210px;font-size:14px">${label}</span><span style="flex:1;position:relative;height:16px"><span style="position:absolute;left:${from}%;width:${width}%;height:16px;border-radius:4px;background:var(--${colour})"></span></span><span style="width:70px;font-size:13px">${note}</span></div>`;

  const PLAYS = {
    setup(box) {
      const items = ["Prometheus", "Grafana", "Tempo", "uv and Python", "Java (JDK)", "Maven"];
      let n = 0;
      const draw = () => {
        const $ = el(box, buttons([["run", "Run setup.bat"], ["reset", "Reset"]]) + "<ul>" + items.map((x, i) => `<li>${i < n ? "✅" : "⬜"} ${x} → <code>tools\\</code></li>`).join("") + "</ul>");
        on(box, id => { if (id === "reset") { n = 0; draw(); return; } const t = setInterval(() => { if (n >= items.length) return clearInterval(t); n++; draw(); }, 500); });
      };
      draw();
    },
    signals(box) {
      let asked = 0, lines = [];
      const draw = (ms) => {
        el(box, buttons([["ask", "Send a question"]]) +
          `<p><b>Metric</b> (how many): <code>questions_total ${asked}</code></p>` +
          `<p><b>Trace</b> (where the time went):</p>` + (ms ? bar("answer", 0, 100, "accent", ms + " ms") + bar("model call", 5, 60, "tempo") + bar("tool call", 66, 30, "app") : "<p class='why'>none yet</p>") +
          `<p><b>Log</b> (what happened, in words):</p><pre><code>${lines.join("\n") || "none yet"}</code></pre>`);
        on(box, () => { asked++; const t = 300 + Math.floor(Math.random() * 600); lines = [`question ${asked} answered in ${t} ms`, ...lines].slice(0, 4); draw(t); });
      };
      draw();
    },
    map(box) {
      const jobs = { "Order service": "The shop's Java program. Port 8081.", "Assistant": "The Python AI assistant and the web page of buttons. Port 8000.",
        "Prometheus": "Visits the programs and keeps their numbers. Port 9090.", "Tempo": "Receives traces (port 4318) and lets Grafana read them (port 3200).",
        "Grafana": "Draws dashboards and searches traces. Port 3000. Keeps no measurements itself." };
      const $ = el(box, buttons(Object.keys(jobs).map(k => [k, k])) + "<p id='job'>Click a part.</p>");
      on(box, id => $("#job").textContent = id + ": " + jobs[id]);
    },
    types(box) {
      let count = 0, waiting = 0, buckets = [0, 0, 0];
      const draw = () => {
        el(box, buttons([["ask", "Ask a question"], ["slow", "Ask a slow one"], ["done", "Finish one"]]) +
          `<table><tr><th>Type</th><th>Value now</th></tr><tr><td>Counter: questions</td><td>${count}</td></tr><tr><td>Gauge: waiting now</td><td>${waiting}</td></tr>` +
          `<tr><td>Histogram: answered within 0.5 s / 2 s / any time</td><td>${buckets.join(" / ")}</td></tr></table>`);
        on(box, id => { if (id === "done") waiting = Math.max(0, waiting - 1); else { count++; waiting++; buckets = buckets.map((b, i) => b + (id === "ask" || i === 2 ? 1 : 0)); } draw(); });
      };
      draw();
    },
    rate(box) {
      const $ = el(box, "<div class='row'><label>Questions each second <input id='r' type='range' min='0' max='10' value='2'></label></div><p id='out'></p>" +
        "<div class='row'><label>Answers slower than 2 s, out of 100 <input id='s' type='range' min='0' max='30' value='2'></label></div><p id='p'></p>");
      const draw = () => {
        const r = +$("#r").value, s = +$("#s").value;
        $("#out").innerHTML = `Counter a minute ago: <b>1000</b>. Counter now: <b>${1000 + r * 60}</b>. <code>rate(...[1m])</code> = (${1000 + r * 60} − 1000) / 60 = <b>${r}</b> per second.`;
        $("#p").innerHTML = `p95 = the time that 95 of 100 answers stay under. Now: <b>${s > 5 ? "more than 2 s" : "2 s or less"}</b>.`;
      };
      $("#r").oninput = $("#s").oninput = draw; draw();
    },
    waterfall(box) {
      let open = false;
      const draw = () => {
        el(box, buttons([["t", open ? "Close the spans" : "Open the spans"]]) + bar("POST /chat", 0, 100, "accent", "900 ms") +
          (open ? bar("– guardrail", 0, 1, "app", "0.03 ms") + bar("– chat model (choose tool)", 1, 17, "tempo", "150 ms") +
            bar("– execute_tool get_order", 18, 5, "app", "40 ms") + bar("–– order-service GET", 19, 3, "prom", "3 ms") +
            bar("– chat model (answer)", 23, 76, "tempo", "690 ms") : "<p class='why'>One bar says it took 900 ms. It does not say why.</p>"));
        on(box, () => { open = !open; draw(); });
      };
      draw();
    },
    context(box) {
      let pass = true;
      const draw = () => {
        el(box, buttons([["t", pass ? "Switch passing OFF" : "Switch passing ON"]]) +
          `<p>Message header: <code>${pass ? "traceparent: 00-4bf9…4736-00f0…02b7-01" : "(nothing)"}</code></p>` +
          (pass ? "<p><b>Trace 4bf9…</b></p>" + bar("order-service: publish", 0, 10, "prom") + bar("order-service: check review", 12, 85, "prom") + bar("assistant: model call", 20, 70, "tempo")
                : "<p><b>Trace 4bf9…</b></p>" + bar("order-service: publish", 0, 10, "prom") + "<p><b>Trace 91ac… (a stranger)</b></p>" + bar("assistant: model call", 0, 70, "tempo")));
        on(box, () => { pass = !pass; draw(); });
      };
      draw();
    },
    query(box) {
      const traces = [["assistant", "POST /chat", 0.4, "ok"], ["assistant", "POST /chat", 4.6, "ok"], ["assistant", "POST /chat", 0.5, "error"], ["order-service", "POST /checkout", 0.2, "error"], ["order-service", "GET /wallet", 0.01, "ok"]];
      const f = { a: false, s: false, e: false };
      const draw = () => {
        const parts = [f.a && 'resource.service.name = "assistant"', f.s && "duration > 3s", f.e && "status = error"].filter(Boolean);
        const found = traces.filter(t => (!f.a || t[0] === "assistant") && (!f.s || t[2] > 3) && (!f.e || t[3] === "error"));
        el(box, buttons([["a", "only assistant"], ["s", "slow"], ["e", "failed"]]) + `<pre><code>{ ${parts.join(" && ")} }</code></pre><table><tr><th>Service</th><th>Name</th><th>Seconds</th><th>Status</th></tr>` +
          found.map(t => "<tr><td>" + t.join("</td><td>") + "</td></tr>").join("") + "</table>");
        on(box, id => { f[id] = !f[id]; draw(); });
      };
      draw();
    },
    panel(box) {
      const data = [3, 5, 4, 8, 12, 9, 7];
      let q = "rate", kind = "line";
      const draw = () => {
        const v = q === "rate" ? data : data.reduce((a, x) => [...a, (a.at(-1) || 0) + x], []);
        const max = Math.max(...v);
        const shape = kind === "number" ? `<text x="200" y="80" text-anchor="middle" style="font-size:54px">${v.at(-1)}</text>`
          : kind === "line" ? `<polyline fill="none" stroke="var(--prom)" stroke-width="3" points="${v.map((x, i) => `${20 + i * 60},${130 - x / max * 110}`).join(" ")}"/>`
          : v.map((x, i) => `<rect x="${10 + i * 60}" y="${130 - x / max * 110}" width="36" height="${x / max * 110}" fill="var(--graf)"/>`).join("");
        el(box, buttons([["rate", "Query: per minute"], ["total", "Query: total so far"]]) + buttons([["line", "Line"], ["bars", "Bars"], ["number", "One number"]]) + `<svg viewBox="0 0 440 140">${shape}</svg>`);
        on(box, id => { if (id === "rate" || id === "total") q = id; else kind = id; draw(); });
      };
      draw();
    },
    alert(box) {
      let errors = 1, held = 0, timer;
      const $ = el(box, "<div class='row'><label>Failed calls out of 100 <input id='e' type='range' min='0' max='30' value='1'> <b id='n'>1</b></label></div><p>Rule: more than 5, for 30 seconds.</p><h3 id='st'></h3>");
      timer = setInterval(() => {
        errors = +$("#e").value; held = errors > 5 ? held + 1 : 0; $("#n").textContent = errors;
        $("#st").textContent = errors <= 5 ? "🟢 inactive" : held < 30 ? `🟡 pending (${held} s)` : "🔴 firing";
      }, 1000);
      $("#st").textContent = "🟢 inactive";
    },
    failure(box) {
      const cases = [["Errors up. Model call time normal. Traces: the error is on 'chat demo-mini'.", "model"],
        ["Answer time up. Traces: one long 'execute_tool' bar.", "tool"],
        ["'Programs up' shows 1 instead of 2. The assistant answers: the shop did not answer.", "down"]];
      let i = 0;
      const draw = (msg = "") => {
        const $ = el(box, `<p><b>Symptom:</b> ${cases[i][0]}</p>` + buttons([["model", "The model is failing"], ["tool", "A tool is slow"], ["down", "A program stopped"]]) + `<p>${msg}</p>` + buttons([["next", "Next symptom"]]));
        on(box, id => { if (id === "next") { i = (i + 1) % cases.length; draw(); } else draw(id === cases[i][1] ? "✅ Right." : "Not this one. Read the symptom again."); });
      };
      draw();
    },
    sampling(box) {
      const $ = el(box, "<div class='row'><label>Keep <input id='k' type='range' min='0' max='100' value='100' step='5'> <b id='n'></b> of every 100 traces</label></div><div id='d' style='line-height:1;font-size:14px'></div><p id='o'></p>");
      const draw = () => {
        const k = +$("#k").value; $("#n").textContent = k;
        let dots = ""; for (let i = 0; i < 100; i++) dots += i * 37 % 100 < k ? "🟣" : "⚪"; $("#d").textContent = dots;
        $("#o").textContent = `About ${k} traces stored, ${100 - k} dropped. Metrics still count all 100.`;
      };
      $("#k").oninput = draw; draw();
    },
    checklist(box) {
      const items = ["My program gives out /metrics", "Prometheus has it as a target and shows UP", "I added counters for my important actions", "Traces reach Tempo with my service name", "The trace ID travels between my programs", "I built one dashboard", "I added one alert", "No private data in labels or spans"];
      el(box, items.map((x, i) => `<label style="display:block"><input type="checkbox" data-i="${i}"> ${x}</label>`).join(""));
      box.querySelectorAll("input").forEach(c => { c.checked = !!store.get("check" + c.dataset.i); c.onchange = () => store.set("check" + c.dataset.i, c.checked ? "1" : ""); });
    },
  };
  document.querySelectorAll("[data-play]").forEach(box => PLAYS[box.dataset.play](box));
})();
