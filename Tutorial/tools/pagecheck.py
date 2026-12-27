"""Opens every tutorial page in Edge. Reports script errors, missing pictures and broken links."""
import sys
from pathlib import Path

from playwright.sync_api import sync_playwright

TUTORIAL = Path(__file__).resolve().parent.parent
OUT = sys.argv[1] if len(sys.argv) > 1 else None
pages = sorted(TUTORIAL.glob("*.html")) + sorted(TUTORIAL.glob("part*/*/index.html")) + sorted(TUTORIAL.glob("appendix/*/index.html"))

with sync_playwright() as p:
    browser = p.chromium.launch(channel="msedge")
    for path in pages:
        page = browser.new_page(viewport={"width": 1280, "height": 900})
        errors = []
        page.on("pageerror", lambda e: errors.append(str(e)))
        page.goto(path.as_uri())
        for b in page.locator(".play button").all():
            if b.is_visible() and b.is_enabled():
                b.click()
        page.wait_for_timeout(800)
        bad = page.eval_on_selector_all("img", "a => a.filter(i => !i.naturalWidth).map(i => i.getAttribute('src'))")
        links = page.eval_on_selector_all("main a[href]", "a => a.map(x => x.getAttribute('href'))")
        missing = [h for h in links if not h.startswith(("http", "#")) and not (path.parent / h.split("#")[0]).exists()]
        name = path.relative_to(TUTORIAL).as_posix()
        print(name, "OK" if not (errors or bad or missing) else f"errors={errors} pictures={bad} links={missing}")
        if OUT:
            page.screenshot(path=str(Path(OUT) / (name.replace("/", "_") + ".png")), full_page=True)
        page.close()
    browser.close()
