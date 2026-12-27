"""Sends one hand-made trace to Tempo, to prove that Tempo receives traces."""
import json
import time
import urllib.request
import uuid

trace_id = uuid.uuid4().hex
now = time.time_ns()
span = {"traceId": trace_id, "spanId": trace_id[:16], "name": "hello-tempo", "kind": 1,
        "startTimeUnixNano": str(now - 1_000_000_000), "endTimeUnixNano": str(now)}
body = {"resourceSpans": [{"resource": {"attributes": [{"key": "service.name", "value": {"stringValue": "setup-test"}}]},
                           "scopeSpans": [{"spans": [span]}]}]}
request = urllib.request.Request("http://127.0.0.1:4318/v1/traces", json.dumps(body).encode(),
                                 {"Content-Type": "application/json"})
urllib.request.urlopen(request, timeout=10)
print("Sent. Trace ID:", trace_id)
