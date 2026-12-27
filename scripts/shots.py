"""Takes the tutorial's screenshots from the running sample, using Microsoft Edge.

Run from the project folder, with everything started:
  tools\\uv\\uv.exe run --with playwright scripts\\shots.py 03
"""
import subprocess
import sys
import time
from pathlib import Path
from urllib.parse import quote

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent.parent
SHOTS = ROOT / "docs" / "shots"
PROM = "http://127.0.0.1:9090"


def script(name, *args):
    subprocess.run(["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File",
                    str(ROOT / "scripts" / f"{name}.ps1"), *args], check=True, cwd=ROOT)


def shot(page, name, url=None, wait=2.5, height=720, **kw):
    page.set_viewport_size({"width": 1200, "height": height})
    if url:
        page.goto(url)
    time.sleep(wait)
    page.screenshot(path=SHOTS / f"{name}.png", **kw)
    print("shot", name)


def graph(expr, span="2m"):
    return f"{PROM}/query?g0.expr={quote(expr)}&g0.tab=graph&g0.range_input={span}"


def chapter03(page):
    shot(page, "03-metrics", "http://127.0.0.1:8010/metrics", height=260)
    shot(page, "03-targets", f"{PROM}/targets", height=1220)
    shot(page, "03-graph", graph("practice_questions_total"), wait=4, height=860)
    script("stop", "practice")
    shot(page, "03-down", f"{PROM}/targets?pool=practice", wait=14, height=420)
    time.sleep(10)
    page.reload()
    shot(page, "03-down", wait=3, height=420)
    script("start", "practice")
    time.sleep(20)
    shot(page, "03-up", graph('up{job="practice"}'), wait=4, height=860)


if __name__ == "__main__":
    SHOTS.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as p:
        browser = p.chromium.launch(channel="msedge")
        page = browser.new_page(color_scheme="light")
        for number in sys.argv[1:]:
            globals()[f"chapter{number}"](page)
        browser.close()
