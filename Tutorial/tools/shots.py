"""Takes the tutorial's screenshots from the running sample, using Microsoft Edge.

Run from the project folder, with everything started:
  Code\\demo\\tools\\uv\\uv.exe run --with playwright Tutorial\\tools\\shots.py 03
"""
import subprocess
import sys
import time
from pathlib import Path
from urllib.parse import quote
import json
import re
import urllib.request

from playwright.sync_api import sync_playwright

REPO = Path(__file__).resolve().parents[2]
ROOT = REPO / "Code" / "demo"
SHOTS = REPO / "Tutorial" / "assets" / "shots"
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

GRAF = "http://127.0.0.1:3000"


def explore(query, datasource="tempo", kind="traceql"):
    pane = {"a": {"datasource": datasource, "range": {"from": "now-15m", "to": "now"},
                  "queries": [{"refId": "A", "queryType": kind, "query": query, "limit": 20,
                               "datasource": {"type": datasource, "uid": datasource}}]}}
    return f"{GRAF}/explore?schemaVersion=1&orgId=1&panes={quote(json.dumps(pane))}"


def post(url, body=None):
    request = urllib.request.Request(url, data=json.dumps(body).encode() if body else b"",
                                     headers={"Content-Type": "application/json"}, method="POST")
    try:
        urllib.request.urlopen(request, timeout=15).read()
    except OSError:
        pass  # some calls fail on purpose


def trace_id(page, query):
    now = int(time.time())  # only traces from the last 90 seconds
    found = page.request.get(f"{GRAF}/api/datasources/proxy/uid/tempo/api/search"
                             f"?q={quote(query)}&start={now - 180}&end={now + 1}").json()
    return found["traces"][0]["traceID"]


def fresh_traces(page):
    """One good trace and one failed trace, made just now."""
    page.request.post(f"{GRAF}/login", data={"user": "admin", "password": "admin"})
    post("http://127.0.0.1:8000/chat", {"topic": "order"})
    time.sleep(35)
    good = trace_id(page, '{name="execute_tool get_order" && status!=error} && {name="http get /orders/{id}"}')
    page.set_viewport_size({"width": 1200, "height": 1300})
    shot(page, "06-trace", explore(good), wait=8, height=820 + 480)
    post("http://127.0.0.1:8000/chat", {"topic": "error"})
    time.sleep(35)
    page.goto(explore(trace_id(page, '{status=error && span.assistant.purpose="answer"}')))
    time.sleep(7)
    page.get_by_text("chat demo-mini").last.click()
    time.sleep(1)
    page.get_by_role("switch", name=re.compile("Span attributes")).or_(
        page.get_by_role("button", name=re.compile("Span attributes"))).first.click()
    shot(page, "11-span", wait=2, height=1300)


def everything(page):
    """Pictures for all other chapters. Start the services and traffic.bat first."""
    page.request.post(f"{GRAF}/login", data={"user": "admin", "password": "admin"})
    for topic in ["order", "policy", "injection", "slow", "error"]:
        post("http://127.0.0.1:8000/chat", {"topic": topic})
    post("http://127.0.0.1:8081/reviews?text=Nice")
    page.set_viewport_size({"width": 1000, "height": 820})
    page.goto("http://127.0.0.1:8000/")
    for name in ["Where is my order", "Prompt injection", "Ask for a refund", "Model error", "Payment fails"]:
        page.get_by_role("button", name=name, exact=True).click()
        time.sleep(1.5)
    shot(page, "00-shop", height=820, wait=1)
    shot(page, "02-datasources", f"{GRAF}/connections/datasources", wait=5, height=520)
    shot(page, "04-shop", f"{PROM}/query?g0.expr={quote('{__name__=~\"shop_.*_total\"}')}&g0.tab=table", wait=4, height=560)
    shot(page, "04-assistant", f"{PROM}/query?g0.expr=assistant_questions_total&g0.tab=table", wait=4, height=700)
    shot(page, "05-counter", graph('assistant_questions_total{outcome="answered"}', "5m"), wait=4, height=900)
    shot(page, "05-rate", graph("sum by (topic) (rate(assistant_questions_total[1m]))", "5m"), wait=4, height=900)
    shot(page, "05-p95", graph("histogram_quantile(0.95, sum by (le, purpose) (rate(assistant_model_seconds_bucket[1m])))", "5m"), wait=4, height=860)
    fresh_traces(page)
    shot(page, "06-review", explore(trace_id(page, '{name="publish review"}')), wait=8, height=1300)
    shot(page, "08-search", explore('{ resource.service.name = "assistant" && duration > 3s }'), wait=8, height=820)
    shot(page, "08-error", explore("{ status = error }"), wait=8, height=820)
    for uid in ["support", "ai-calls", "pipeline", "checkout", "services", "database-queue"]:
        shot(page, f"09-{uid}", f"{GRAF}/d/{uid}?kiosk&from=now-5m&to=now", wait=7, height=940)
    shot(page, "09-edit", f"{GRAF}/d/support?editPanel=5&from=now-5m&to=now", wait=8, height=820)
    script("stop", "order-service")
    time.sleep(50)
    shot(page, "10-alerts", f"{PROM}/alerts", wait=4, height=620)
    script("start", "order-service")


if __name__ == "__main__":
    SHOTS.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as p:
        browser = p.chromium.launch(channel="msedge")
        page = browser.new_page(color_scheme="light")
        for number in sys.argv[1:]:
            globals().get(number, globals().get(f"chapter{number}"))(page)
        browser.close()
