"""A tiny program that gives out numbers, so Prometheus has something to read.

Open http://127.0.0.1:8010/metrics to see the numbers.
Open http://127.0.0.1:8010/ask to add one question yourself.
"""
import random
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

questions = {"order": 0, "policy": 0}   # a counter for each topic: it only goes up
waiting = 0                             # a gauge: it goes up and down
lock = threading.Lock()


def ask(topic):
    with lock:
        questions[topic] += 1


def pretend_customers():
    global waiting
    while True:
        ask(random.choice(["order", "order", "policy"]))
        waiting = random.randint(0, 5)
        time.sleep(1)


def metrics_text():
    lines = ["# HELP practice_questions_total Questions asked since the program started.",
             "# TYPE practice_questions_total counter"]
    for topic, count in questions.items():
        lines.append(f'practice_questions_total{{topic="{topic}"}} {count}')
    lines += ["# HELP practice_waiting_customers Customers waiting now.",
              "# TYPE practice_waiting_customers gauge",
              f"practice_waiting_customers {waiting}"]
    return "\n".join(lines) + "\n"


class Page(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path == "/metrics":
            body = metrics_text()
        elif self.path == "/ask":
            ask("order")
            body = "One more question counted.\n"
        else:
            body = "Try /metrics or /ask\n"
        data = body.encode()
        self.send_response(200)
        self.send_header("Content-Type", "text/plain; version=0.0.4; charset=utf-8")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def log_message(self, *args):  # keep the window quiet
        pass


if __name__ == "__main__":
    threading.Thread(target=pretend_customers, daemon=True).start()
    ThreadingHTTPServer(("127.0.0.1", 8010), Page).serve_forever()
