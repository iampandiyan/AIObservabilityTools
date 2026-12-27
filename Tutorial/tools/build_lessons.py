"""Builds every lesson: README.md, index.html and images, from tools/src/*.src.md.

Run from the Tutorial folder:
  ..\\Code\\demo\\tools\\uv\\uv.exe run --with markdown --with playwright tools\\build_lessons.py

In a source file:
  {{file:lesson-02:order-service/pom.xml}}   the whole file from Code/reference/lesson-02 ("demo" = Code/demo)
  {{lines:demo:path|start text|end text}}    only those lines
  ![text](images/name.png)                   a screenshot from assets/shots, or a diagram from diagrams.py
"""
import html
import re
import shutil
from pathlib import Path

import markdown
from playwright.sync_api import sync_playwright

from diagrams import DIAGRAMS

TUTORIAL = Path(__file__).resolve().parent.parent
CODE = TUTORIAL.parent / "Code"
SRC = TUTORIAL / "tools" / "src"

# source name -> (folder, menu title)
LESSONS = {
    "00-roadmap": (".", "Start here"),
    "01-demo-app": ("part0-start/01-the-demo-app", "01. Run the demo application"),
    "02-order-service": ("part1-build-the-app/02-order-service", "02. Build the order service"),
    "A-scripts": ("appendix/a-scripts", "A. Scripts"),
}
# Chat-style or persuasive wording that must not appear in a lesson (code blocks are not checked)
BANNED = ["why it matters", "learned nothing", "not blind", "no mystery", "heart of the course", "now you have",
          "you do not understand", "role hat", "architect lens", "interview", "here is what is inside",
          "as we discussed", "you asked", "let's", "simply", " just "]
COMING = ["00. Manual installation", "03. AI assistant", "04. Queue and worker", "05-08. Metrics", "09-13. Traces",
          "14-18. Operate"]
LANG = {".java": "java", ".xml": "xml", ".properties": "properties", ".sql": "sql", ".ps1": "powershell",
        ".bat": "bat", ".yml": "yaml", ".yaml": "yaml", ".ini": "ini", ".py": "python"}


def base(name):
    return CODE / "demo" if name == "demo" else CODE / "reference" / name


def fence(path, text):
    return f"```{LANG.get(path.suffix, 'text')}\n{text.rstrip()}\n```"


def whole_file(match):
    where, rel = match.group(1), match.group(2)
    path = base(where) / rel
    return f"**File:** `{rel}`\n{fence(path, path.read_text(encoding='utf-8'))}"


def some_lines(match):
    where, rest = match.group(1), match.group(2)
    rel, start, end = rest.split("|")
    path = base(where) / rel
    lines = path.read_text(encoding="utf-8").splitlines()
    first = next(i for i, line in enumerate(lines) if start in line)
    last = next(i for i in range(first, len(lines)) if end in lines[i])
    return f"From `{rel}`, line {first + 1}:\n{fence(path, chr(10).join(lines[first:last + 1]))}"


def menu(current):
    here = TUTORIAL / LESSONS[current][0]
    links = []
    for key, (folder, title) in LESSONS.items():
        target = "00-README-setup-and-roadmap.html" if folder == "." else f"{folder}/index.html"
        href = Path(__import__("os").path.relpath(TUTORIAL / target, here)).as_posix()
        links.append(f'<a href="{href}" class="{"here" if key == current else ""}">{title}</a>')
    links += [f'<a class="soon">{t} (coming)</a>' for t in COMING]
    return "<nav><b>AI Observability</b>" + "".join(links) + "</nav>"


def pictures(text, folder, page):
    for name in set(re.findall(r"\]\(images/([\w-]+)\.png\)", text)):
        images = folder / "images"
        images.mkdir(exist_ok=True)
        if name in DIAGRAMS:
            (images / f"{name}.svg").write_text(DIAGRAMS[name], encoding="utf-8", newline="\n")
            page.set_content(f'<body style="margin:0;background:#fff">{DIAGRAMS[name]}</body>')
            page.locator("svg").screenshot(path=images / f"{name}.png")
        else:
            shutil.copy(TUTORIAL / "assets" / "shots" / f"{name}.png", images / f"{name}.png")


def build(page):
    for key, (folder_name, title) in LESSONS.items():
        text = (SRC / f"{key}.src.md").read_text(encoding="utf-8")
        text = re.sub(r"\{\{file:([\w-]+):(.+?)\}\}", whole_file, text)
        text = re.sub(r"\{\{lines:([\w-]+):(.+?)\}\}", some_lines, text)
        prose = re.sub(r"```.*?```", "", text, flags=re.S).lower()
        found = [word for word in BANNED if word in prose]
        # Learners type in Command Prompt, not PowerShell
        found += [w for w in ("```powershell", "$env:", "curl.exe", "new-item", "get-childitem", "select-string") if w in text.lower()]
        if found:
            raise SystemExit(f"{key}: remove this wording: {found}")
        folder = TUTORIAL / folder_name
        folder.mkdir(parents=True, exist_ok=True)
        pictures(text, folder, page)
        readme = "00-README-setup-and-roadmap" if folder_name == "." else "README"
        # Playable diagrams work in the web page only
        plain = re.sub(r'<div class="play"[^>]*></div>', "*(Open index.html to try the playable diagram.)*", text)
        (folder / f"{readme}.md").write_text(plain, encoding="utf-8", newline="\n")

        body = markdown.markdown(text, extensions=["tables", "fenced_code", "md_in_html", "sane_lists"])
        up = "../" * (0 if folder_name == "." else len(Path(folder_name).parts))
        out = f"{readme}.html" if folder_name == "." else "index.html"
        (folder / out).write_text(
            f'<!doctype html>\n<html lang="en"><head><meta charset="utf-8">'
            f'<meta name="viewport" content="width=device-width,initial-scale=1">\n<title>{html.escape(title)}</title>\n'
            f'<link rel="stylesheet" href="{up}assets/style.css"><script src="{up}assets/app.js" defer></script>'
            f'<script src="{up}assets/play.js" defer></script></head>\n<body>{menu(key)}<main>\n{body}\n</main></body></html>\n',
            encoding="utf-8", newline="\n")
        print("built", folder_name, key)


if __name__ == "__main__":
    with sync_playwright() as p:
        browser = p.chromium.launch(channel="msedge")
        build(browser.new_page(viewport={"width": 1000, "height": 700}))
        browser.close()
