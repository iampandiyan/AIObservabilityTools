"""Presses the sample shop's buttons for you.   traffic.bat  (runs 3 minutes)   traffic.bat 600  (10 minutes)"""
import json
import random
import sys
import time
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor

TOPICS = ["order"] * 6 + ["policy"] * 4 + ["search"] * 4 + ["wallet", "reviews", "nothing"] * 2 + ["refund", "injection", "slow", "error"]
SHOP = ["/checkout?item=keyboard"] * 5 + ["/checkout?item=webcam", "/checkout?item=mouse&fail=true"] + ["/reviews?text=Nice"] * 3


def send(url, body=None):
    request = urllib.request.Request(url, data=json.dumps(body).encode() if body else b"",
                                     headers={"Content-Type": "application/json"}, method="POST")
    try:
        urllib.request.urlopen(request, timeout=10).read()
    except (urllib.error.URLError, TimeoutError):
        pass  # some buttons fail on purpose


def one():
    if random.random() < 0.7:
        topic = random.choice(TOPICS)
        send("http://127.0.0.1:8000/chat", {"topic": topic, "confirm": random.random() < 0.5})
    else:
        send("http://127.0.0.1:8081" + random.choice(SHOP))


if __name__ == "__main__":
    seconds = int(sys.argv[1]) if len(sys.argv) > 1 else 180
    print(f"Making traffic for {seconds} seconds. Press Ctrl+C to stop.")
    end = time.time() + seconds
    with ThreadPoolExecutor(8) as pool:
        while time.time() < end:
            pool.submit(one)
            time.sleep(0.4)
