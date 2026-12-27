"""Builds docs/chapters/*.html from docs/src/*.html.   python scripts/build_pages.py

In a source file:
  <!--title: ...-->                        first line
  {{code:path|start text|end text}}        copies those lines from the project, so the page matches the code
  {{map:prometheus}}                       the map of the system with one part highlighted
  {{fig:name|what you see}}                a screenshot from docs/shots
"""
import html
import re
import textwrap
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC, OUT = ROOT / "docs" / "src", ROOT / "docs" / "chapters"

PARTS = {"app": (10, 20, "Order service (Java)", "app"), "assistant": (10, 120, "Assistant (Python)", "app"),
         "prometheus": (300, 20, "Prometheus: numbers", "prom"), "tempo": (300, 120, "Tempo: traces", "tempo"),
         "grafana": (590, 70, "Grafana: screens", "graf")}


def code(match):
    path, start, end = match.group(1).split("|")
    lines = (ROOT / path).read_text(encoding="utf-8").splitlines()
    first = next(i for i, line in enumerate(lines) if start in line)
    last = next(i for i in range(first, len(lines)) if end in lines[i])
    body = textwrap.dedent("\n".join(lines[first:last + 1]))
    return f'<p class="from">From <code>{path}</code>, line {first + 1}</p><pre><code>{html.escape(body)}</code></pre>'


def system_map(match):
    here = match.group(1)
    boxes = "".join(
        f'<rect class="node" x="{x}" y="{y}" width="170" height="60" rx="10" style="stroke:var(--{colour});'
        f'{"stroke-width:6" if key == here or here == "all" else "opacity:.45"}"/>'
        f'<text x="{x + 85}" y="{y + 36}" text-anchor="middle">{label}</text>'
        for key, (x, y, label, colour) in PARTS.items())
    arrows = ('<path class="arrow" d="M298 45H184"/><text x="240" y="37" text-anchor="middle">reads</text>'
              '<path class="arrow" d="M298 60L184 130"/>'
              '<path class="arrow" d="M182 155H296"/><text x="240" y="172" text-anchor="middle">send traces</text>'
              '<path class="arrow" d="M182 70L296 135"/>'
              '<path class="arrow" d="M588 88L474 50"/><path class="arrow" d="M588 112L474 148"/>'
              '<text x="540" y="104" text-anchor="middle">asks</text>')
    tip = ('<defs><marker id="tip" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto">'
           '<path d="M0 0L10 5L0 10z" fill="currentColor"/></marker></defs>')
    return f'<svg viewBox="0 0 770 190" role="img" aria-label="Map of the system">{tip}{arrows}{boxes}</svg>'


def figure(match):
    name, caption = match.group(1).split("|")
    return f'<figure><img src="../shots/{name}.png" alt="{html.escape(caption)}"><figcaption>{caption}</figcaption></figure>'


def build():
    OUT.mkdir(exist_ok=True)
    for source in sorted(SRC.glob("*.html")):
        text = source.read_text(encoding="utf-8")
        title = re.match(r"<!--title: (.*?)-->", text).group(1)
        for pattern, function in ((r"\{\{code:(.*?)\}\}(?!\})", code), (r"\{\{map:(\w+)\}\}", system_map),
                                  (r"\{\{fig:(.*?)\}\}", figure)):
            text = re.sub(pattern, function, text)
        number = int(source.stem[:2])
        page = (f'<!doctype html>\n<html lang="en"><head><meta charset="utf-8">'
                f'<meta name="viewport" content="width=device-width,initial-scale=1">\n<title>{number}. {title}</title>\n'
                '<link rel="stylesheet" href="../assets/style.css"><script src="../assets/app.js"></script>'
                '<script src="../assets/play.js" defer></script></head>\n'
                f'<body data-chapter="{source.stem}"><main>\n<h1>{number}. {title}</h1>\n{text.split(chr(10), 1)[1]}\n</main></body></html>\n')
        (OUT / source.name).write_text(page, encoding="utf-8", newline="\n")
        print("built", source.name)


if __name__ == "__main__":
    build()
