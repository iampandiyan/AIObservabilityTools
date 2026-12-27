"""Beginner tester: follows a lesson's README in a real Command Prompt, in a temporary folder.

  Code\\demo\\.venv\\Scripts\\python.exe Tutorial\\tools\\check_lesson.py 02
Needs nothing running on port 8081. Files are written from the README, and its commands are run in order.
"""
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
import urllib.request
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
number = sys.argv[1]
text = next((REPO / "Tutorial").glob(f"part*/{number}-*/README.md")).read_text(encoding="utf-8")
ref = REPO / "Code" / "reference" / f"lesson-{number}"
work = Path(tempfile.mkdtemp(prefix=f"lesson{number}-")).resolve()

env = dict(os.environ, COURSE=str(REPO / "Code"))
env.pop("NODEFAULTCURRENTDIRECTORYINEXEPATH", None)          # a normal Command Prompt does not set this
env["JAVA_HOME"] = str(REPO / "Code" / "demo" / "tools" / "jdk")
env["PATH"] = env["JAVA_HOME"] + "\\bin;" + env["PATH"]


def cmd(commands):
    """Type the lines into Command Prompt, as a learner would."""
    typed = f'cd /d "{work}"\n{commands}\nexit\n'.replace("C:\\obs-handson", str(work))
    done = subprocess.run(["cmd", "/d", "/q", "/k"], input=typed, capture_output=True, text=True, cwd=work, env=env)
    return done.stdout + done.stderr


def answers(path):
    try:
        urllib.request.urlopen("http://127.0.0.1:8081" + path, timeout=3)
        return True
    except OSError:
        return False


items = re.findall(r"^(?:\*\*File:\*\* `(.+?)`\n)?```(\w*)\n(.*?)\n```", text, re.S | re.M)
service, problems, seen, written = None, [], "", []
try:
    for rel, language, body in items:
        if rel:
            target = work / rel
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text(body + "\n", encoding="utf-8")
            written.append(rel)
        elif language == "bat" and body.startswith("java -jar"):
            service = subprocess.Popen(["cmd", "/d", "/c", body], cwd=work, env=env,
                                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            for _ in range(60):
                if answers("/wallet"):
                    break
                time.sleep(1)
        elif language == "bat" and not body.startswith("notepad"):
            out = cmd(body)
            seen += out
            for bad in ("is not recognized", "cannot find", "BUILD FAILURE", "[ERROR]", "Invalid number"):
                if bad in out:
                    problems.append(f"'{body.splitlines()[0][:50]}' printed: {bad}")
finally:
    if service:
        subprocess.run(["taskkill", "/PID", str(service.pid), "/T", "/F"], capture_output=True)

for expected in ("Apache Maven 3.9.16", "server.port=8081", "schema.sql", '"balance":2400', '"status":"PLACED"',
                 "404", "409", "402", "no differences encountered"):
    if expected not in seen:
        problems.append(f"expected output not seen: {expected}")
wanted = {p.relative_to(ref).as_posix() for p in (ref / "order-service").rglob("*") if p.is_file() and "target" not in p.parts}
problems += [f"missing from README: {f}" for f in wanted - set(written)]

shutil.rmtree(work, ignore_errors=True)
print(f"lesson {number}: {len(written)} files, commands run in cmd: " + ("PASS" if not problems else "FAIL\n " + "\n ".join(problems)))
sys.exit(bool(problems))
