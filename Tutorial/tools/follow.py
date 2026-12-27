"""Follows lessons 00 and 02 to 18 from an empty folder, the way a learner does.

  Code\\demo\\.venv\\Scripts\\python.exe -u Tutorial\\tools\\follow.py <empty-work-folder> [--have-tools] [--until NN]

For each lesson's README, in order: writes every "File:" block, types every ```bat block into Command Prompt,
starts and restarts the programs, and tests each hidden  <!-- check: URL or output | expected text -->.
Ports 3000, 3200, 4318, 8000, 8010, 8081 and 9090 must be free. Only programs started here are stopped.
"""
import base64
import filecmp
import os
import re
import socket
import subprocess
import sys
import time
import urllib.request
import winreg
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
root = Path(sys.argv[1]).resolve()
have_tools = "--have-tools" in sys.argv
until = int(sys.argv[sys.argv.index("--until") + 1]) if "--until" in sys.argv else 18
work, tools = root / "h", root / "tools"
root.mkdir(parents=True, exist_ok=True)

SERVERS = {  # name -> (text that identifies the start command, port to wait for)
    "order": ("java -jar order-service", 8081), "assistant": ("assistant\\app.py", 8000),
    "meter": ("practice\\meter.py", 8010), "prometheus": ("prometheus.exe --config", 9090),
    "tempo": ("tempo.exe -config", 3200), "grafana": ("grafana.exe server", 3000), "traffic": ("scripts\\traffic.py", None),
}
BAD = ("is not recognized", "cannot find", "BUILD FAILURE", "[ERROR]", "Unable to access", "curl: (", "error:")
env = {k: v for k, v in os.environ.items() if k not in ("NODEFAULTCURRENTDIRECTORYINEXEPATH", "JAVA_HOME")}
env["UV_CACHE_DIR"] = str(root / "uv-cache")


def windows_path():
    """The search path of a normal Command Prompt, not the one of the shell that runs this test."""
    parts = []
    for hive, key in ((winreg.HKEY_LOCAL_MACHINE, r"SYSTEM\CurrentControlSet\Control\Session Manager\Environment"),
                      (winreg.HKEY_CURRENT_USER, "Environment")):
        with winreg.OpenKey(hive, key) as opened:
            parts.append(os.path.expandvars(winreg.QueryValueEx(opened, "Path")[0]))
    return ";".join(parts)


env = {k: v for k, v in env.items() if k.upper() != "PATH"}
env["PATH"] = windows_path()
running, problems = {}, []


def local(text):
    return text.replace("C:\\obs-tools", str(tools)).replace("C:\\obs-handson", str(work)).replace("C:\\obs\\Code", str(REPO / "Code"))


def session(lines):
    first = f'call "{work}\\env.bat"' if (work / "env.bat").exists() else f'cd /d "{root}"'
    return "\n".join([first, *lines]) + "\n"


def cmd(lines):
    done = subprocess.run(["cmd", "/d", "/q", "/k"], input=session(lines) + "exit\n", capture_output=True,
                          encoding="utf-8", errors="replace", env=env, timeout=1200)
    output = done.stdout + done.stderr
    with open(root / "commands.log", "a", encoding="utf-8") as log:
        log.write(output)
    return output


def listening(port):
    with socket.socket() as s:
        s.settimeout(1)
        return s.connect_ex(("127.0.0.1", port)) == 0


def stop(name):
    process = running.pop(name, None)
    if process:
        subprocess.run(["taskkill", "/PID", str(process.pid), "/T", "/F"], capture_output=True)
        port = SERVERS[name][1]
        for _ in range(30):
            if not port or not listening(port):
                break
            time.sleep(1)


def start(name, lines):
    stop(name)
    port = SERVERS[name][1]
    if port and listening(port):
        problems.append(f"port {port} is used by another program")
        return
    log = open(root / f"{name}.log", "w")
    process = subprocess.Popen(["cmd", "/d", "/q", "/k"], stdin=subprocess.PIPE, stdout=log, stderr=log, env=env, text=True)
    process.stdin.write(session(lines))
    process.stdin.flush()
    running[name] = process
    if port:
        for _ in range(120):
            if listening(port):
                return
            time.sleep(1)
        problems.append(f"{name} did not start (see {root / (name + '.log')})")


def check(where, wanted, seen):
    if where == "output":
        if wanted not in seen:
            problems.append(f"output not seen: {wanted}")
        return
    request = urllib.request.Request(where)
    if ":3000/" in where:
        request.add_header("Authorization", "Basic " + base64.b64encode(b"admin:admin").decode())
    body = ""
    for _ in range(50):
        try:
            body = urllib.request.urlopen(request, timeout=10).read().decode(errors="replace")
        except OSError as error:
            body = str(error)
        if wanted in body and '"result":[]' not in body and '"traces":[]' not in body:
            return
        time.sleep(2)
    problems.append(f"{where} never showed {wanted!r}. Got: {body[:200]}")


STEP = re.compile(r"(?:^\*\*File:\*\* `(?P<file>.+?)`\n)?^```(?P<lang>\w*)\n(?P<body>.*?)\n^```"
                  r"|^<!-- (?P<mark>check|stop): (?P<arg>.*?) -->", re.S | re.M)

try:
    for number in [n for n in [0, *range(2, 19)] if n <= until]:
        readme = next((REPO / "Tutorial").glob(f"part*/{number:02d}-*/README.md"))
        started, seen, before = time.time(), "", len(problems)
        for step in STEP.finditer(readme.read_text(encoding="utf-8")):
            if step["mark"] == "stop":
                stop(step["arg"])
            elif step["mark"] == "check" and not (have_tools and number == 0):
                where, wanted = step["arg"].split(" | ", 1)
                check(where, wanted, seen)
            elif step["file"]:
                base = root / "h"
                target = base / step["file"]
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_text(local(step["body"]) + "\n", encoding="utf-8", newline="\r\n")
            elif step["lang"] == "bat":
                lines = [l for l in local(step["body"]).splitlines() if l and not l.startswith(("notepad", "@echo"))]
                if have_tools and number == 0:
                    lines = [l for l in lines if "env.bat" in l or l.startswith("mkdir " + str(work))]
                sets = [l for l in lines if l.startswith("set ")]
                server = {n: l for l in lines for n, (mark, _) in SERVERS.items() if mark in l}
                others = [l for l in lines if l not in server.values()]
                if [l for l in others if l not in sets]:
                    out = cmd(others)
                    seen += out
                    problems.extend(f"'{others[0][:60]}' printed: {bad}" for bad in BAD if bad in out)
                for name, line in server.items():
                    start(name, sets + [line])
        if number == 0 and not have_tools:
            for wanted in re.findall(r"`([0-9a-f]{60,64})`", readme.read_text(encoding="utf-8")):
                if wanted not in seen:
                    problems.append(f"checksum not seen: {wanted}")
        if number >= 2:
            ref = REPO / "Code" / "reference" / f"lesson-{number:02d}"
            for f in ref.rglob("*"):
                rel = f.relative_to(ref)
                if f.is_file() and not {"target", ".mvn"} & set(rel.parts) and rel.name not in ("mvnw", "mvnw.cmd"):
                    mine = work / rel
                    if not mine.exists():
                        problems.append(f"file never created: {rel}")
                    elif mine.read_bytes().replace(b"\r", b"").rstrip() != f.read_bytes().replace(b"\r", b"").rstrip():
                        problems.append(f"file differs from reference: {rel}")
        new = problems[before:]
        print(f"lesson {number:02d}: {'PASS' if not new else 'FAIL'} ({time.time() - started:.0f}s)", *new, sep="\n   ", flush=True)
        if new:
            break
finally:
    for name in list(running):
        stop(name)
print("RESULT:", "PASS" if not problems else "FAIL")
sys.exit(bool(problems))
