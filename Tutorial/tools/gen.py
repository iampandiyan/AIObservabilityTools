"""Writes Code/reference/lesson-NN and the demo's program code from tools/master.

A line in a master file may end with a tag:  ⟦06⟧ from lesson 06,  ⟦-06⟧ before lesson 06,  ⟦06-10⟧ lessons 06 to 09.
"""
import re
import shutil
from pathlib import Path

TOOLS = Path(__file__).resolve().parent
MASTER = TOOLS / "master"
CODE = TOOLS.parents[1] / "Code"
REF = CODE / "reference"
TAG = re.compile(r"⟦(-?\d+(?:-\d+)?)⟧$")

J = "order-service/src/main/java/demo/shop/"
R = "order-service/src/main/resources/"
FIRST = {  # file -> the lesson that creates it
    "order-service/pom.xml": 2, R + "application.properties": 2, R + "schema.sql": 2, R + "data.sql": 2,
    J + "OrderServiceApplication.java": 2, J + "ShopController.java": 2,
    "assistant/requirements.txt": 3, "assistant/model.py": 3, "assistant/app.py": 3, "assistant/page.html": 3,
    J + "ReviewQueue.java": 4,
    "practice/meter.py": 5, "config/prometheus.yml": 5,
    J + "ShopMetrics.java": 6, "assistant/metrics.py": 7, "scripts/traffic.py": 8,
    "config/tempo.yaml": 9, "scripts/send_test_trace.py": 9, "config/grafana/grafana.ini": 9,
    "config/grafana/provisioning/datasources/datasources.yml": 9,
    J + "TracingFilter.java": 10, "assistant/telemetry.py": 11,
    "config/grafana/provisioning/dashboards/dashboards.yml": 14,
    **{f"config/grafana/dashboards/{n}.json": 14 for n in ("support", "ai-calls", "pipeline", "checkout", "services", "database-queue")},
    "config/alerts.yml": 15,
}
LAST = 18


def render(path, lesson):
    out = []
    for line in (MASTER / path).read_text(encoding="utf-8").splitlines():
        found = TAG.search(line)
        if found:
            spec = found.group(1)
            if spec.startswith("-"):
                keep = lesson < int(spec[1:])
            elif "-" in spec:
                low, high = map(int, spec.split("-"))
                keep = low <= lesson < high
            else:
                keep = lesson >= int(spec)
            if not keep:
                continue
            line = line[:found.start()]
        if "⟦" in line:
            raise SystemExit(f"{path}: a tag must be at the end of its line: {line}")
        out.append(line)
    text = "\n".join(out).rstrip() + "\n"
    return re.sub(r"\n{4,}", "\n\n\n", text) if path.endswith(".py") else re.sub(r"\n{3,}", "\n\n", text)


def write(target, text, newline):
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(text, encoding="utf-8", newline=newline)


wrapper = REF / "lesson-02"
for lesson in range(2, LAST + 1):
    folder = REF / f"lesson-{lesson:02d}"
    for name in ("mvnw", "mvnw.cmd", ".mvn/wrapper/maven-wrapper.properties"):
        if folder != wrapper:
            (folder / name).parent.mkdir(parents=True, exist_ok=True)
            shutil.copy(wrapper / name, folder / name)
    write(folder / ".gitignore", "target/\n.venv/\n__pycache__/\ndata/\n*.log\n", "\r\n")
    for path, first in FIRST.items():
        if lesson >= first:
            write(folder / path, render(path, lesson), "\r\n")

# The finished demo uses the same program code as the last lesson
demo = CODE / "demo"
for path in FIRST:
    if path.startswith("order-service/"):
        write(demo / "sample" / path, render(path, LAST), "\n")
    elif path.startswith("assistant/") and path != "assistant/requirements.txt":
        write(demo / "sample" / path, render(path, LAST), "\n")
print("generated lessons 02 to", LAST)
