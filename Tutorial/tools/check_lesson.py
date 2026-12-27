"""Beginner tester: rebuilds a lesson from its README alone, then builds and runs it.

  Code\\demo\\.venv\\Scripts\\python.exe Tutorial\\tools\\check_lesson.py 02
Needs Java 21 (JAVA_HOME) and nothing on port 8081.
"""
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
import urllib.error
import urllib.request
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
number = sys.argv[1]
lesson = next((REPO / "Tutorial").glob(f"part*/{number}-*/README.md"))
ref = REPO / "Code" / "reference" / f"lesson-{number}"
work = Path(tempfile.mkdtemp(prefix=f"lesson{number}-"))

# "copy" items, as step 1 of the lesson says
for name in ("mvnw.cmd", "mvnw", ".gitignore"):
    shutil.copy(ref / name, work / name)
shutil.copytree(ref / ".mvn", work / ".mvn")

files = re.findall(r"^\*\*File:\*\* `(.+?)`\n```\w*\n(.*?)\n```", lesson.read_text(encoding="utf-8"), re.S | re.M)
for rel, body in files:
    target = work / rel
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(body + "\n", encoding="utf-8")

# every file of the reference must come out of the README, with the same text
wanted = {p.relative_to(ref).as_posix() for p in (ref / "order-service").rglob("*") if p.is_file() and "target" not in p.parts}
got = {rel for rel, _ in files}
problems = [f"missing from README: {f}" for f in wanted - got]
problems += [f"differs: {f}" for f in wanted & got
             if (ref / f).read_text(encoding="utf-8").split() != (work / f).read_text(encoding="utf-8").split()]

subprocess.run(["cmd", "/c", str(work / "mvnw.cmd"), "-q", "-f", "order-service\\pom.xml", "-DskipTests", "package"],
               cwd=work, check=True)
java = Path(os.environ["JAVA_HOME"]) / "bin" / "java.exe"
log = open(work / "run.log", "w")
service = subprocess.Popen([str(java), "-jar", "order-service/target/order-service.jar"], cwd=work, stdout=log, stderr=log)


def status(path, method="GET"):
    try:
        return urllib.request.urlopen(urllib.request.Request("http://127.0.0.1:8081" + path, method=method), timeout=5).status
    except urllib.error.HTTPError as e:
        return e.code
    except OSError:
        return 0


try:
    for _ in range(60):
        if status("/wallet") == 200:
            break
        time.sleep(1)
    for path, method, want in [("/orders/1", "GET", 200), ("/products?q=key", "GET", 200), ("/wallet", "GET", 200),
                               ("/checkout?item=keyboard", "POST", 200), ("/orders/99", "GET", 404),
                               ("/checkout?item=webcam", "POST", 409), ("/checkout?item=mouse&fail=true", "POST", 402)]:
        have = status(path, method)
        if have != want:
            problems.append(f"{method} {path}: expected {want}, got {have}")
finally:
    service.terminate()
    service.wait()
    log.close()

shutil.rmtree(work, ignore_errors=True)
print(f"lesson {number}: {len(files)} files from the README, " + ("PASS" if not problems else "FAIL " + "; ".join(problems)))
sys.exit(bool(problems))
