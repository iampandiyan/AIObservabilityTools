# 09. Set up Tempo and Grafana

**Objective:** run Tempo to store traces and Grafana to view traces and metrics. Prove it with a test trace.

![Grafana data sources](images/02-datasources.png)

## Prerequisites

| Item | Requirement |
|---|---|
| Lesson 05 | Prometheus running |
| Ports | 3000, 3200 and 4318 not in use |

## Files

| Step | File | Action |
|---|---|---|
| 1 | `config\tempo.yaml` | Create |
| 3 | `scripts\send_test_trace.py` | Create |
| 4 | `config\grafana\grafana.ini`, `datasources.yml` | Create |
| 6 | `config\prometheus.yml` | Change |

## Steps

### Step 1. Configure Tempo

```bat
mkdir data\tempo
notepad config\tempo.yaml
```

**File:** `config/tempo.yaml`
```yaml
# Tempo keeps traces. One process, files on your own disk.
server:
  http_listen_address: 127.0.0.1
  http_listen_port: 3200            # Grafana reads traces here
  grpc_listen_address: 127.0.0.1

distributor:
  receivers:
    otlp:
      protocols:
        http:
          endpoint: 127.0.0.1:4318  # apps send traces here

storage:
  trace:
    backend: local
    wal:
      path: ./data/tempo/wal
    local:
      path: ./data/tempo/blocks

usage_report:
  reporting_enabled: false

# Keep traces for 24 hours, then delete them (Tempo's default is 14 days)
backend_scheduler:
  provider:
    compaction:
      compaction:
        block_retention: 24h
backend_worker:
  compaction:
    block_retention: 24h
```

| Setting | Meaning |
|---|---|
| Port `4318` | Programs send traces here (OTLP, the OpenTelemetry format) |
| Port `3200` | Grafana reads traces here |
| `block_retention` | How long traces are kept |

### Step 2. Start Tempo

In a new project window (the **Tempo window**):

```bat
%TOOLS%\tempo\tempo.exe -config.file=config/tempo.yaml
```

**Expected result:** <http://127.0.0.1:3200/ready> shows `ready` within 30 seconds.
<!-- check: http://127.0.0.1:3200/ready | ready -->

### Step 3. Send a test trace

```bat
notepad scripts\send_test_trace.py
```

**File:** `scripts/send_test_trace.py`
```python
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
```

```bat
.venv\Scripts\python.exe scripts\send_test_trace.py
```

**Expected result:** `Sent. Trace ID:` followed by 32 characters.
<!-- check: output | Sent. Trace ID -->

### Step 4. Configure Grafana

```bat
mkdir data\grafana config\grafana\provisioning\datasources config\grafana\provisioning\dashboards
notepad config\grafana\grafana.ini
```

**File:** `config/grafana/grafana.ini`
```ini
# Grafana settings for a laptop only.
# Do not copy them to a server: the password is the well-known default.
# The data and provisioning folders are given by environment variables (see lesson 09).

[server]
http_addr = 127.0.0.1
http_port = 3000

[security]
admin_user = admin
admin_password = admin

[analytics]
reporting_enabled = false
check_for_updates = false
check_for_plugin_updates = false

[plugins]
preinstall_disabled = true

[news]
news_feed_enabled = false
```

```bat
notepad config\grafana\provisioning\datasources\datasources.yml
```

**File:** `config/grafana/provisioning/datasources/datasources.yml`
```yaml
# Tells Grafana where to ask for data.
apiVersion: 1
datasources:
  - name: Prometheus
    uid: prometheus
    type: prometheus
    access: proxy
    url: http://127.0.0.1:9090
    isDefault: true
    jsonData:
      timeInterval: 5s
  - name: Tempo
    uid: tempo
    type: tempo
    access: proxy
    url: http://127.0.0.1:3200
```

A **data source** is a place Grafana reads from. Grafana stores no metrics or traces itself.

### Step 5. Start Grafana

In a new project window (the **Grafana window**):

```bat
set "GF_PATHS_DATA=%CD%\data\grafana"
set "GF_PATHS_LOGS=%CD%\data\grafana\logs"
set "GF_PATHS_PROVISIONING=%CD%\config\grafana\provisioning"
%TOOLS%\grafana\bin\grafana.exe server --homepath %TOOLS%\grafana --config config\grafana\grafana.ini
```

The three `set` lines keep Grafana's files inside your project.

**Expected result:** <http://127.0.0.1:3000> opens. Sign in with `admin` / `admin`. **Connections > Data sources** shows Prometheus and Tempo.
<!-- check: http://127.0.0.1:3000/api/datasources | "Tempo" -->

### Step 6. Collect Tempo's own metrics

```bat
notepad config\prometheus.yml
```

New or changed lines:

```text
  - job_name: tempo
    static_configs:
      - targets: ["127.0.0.1:3200"]
```

Replace the whole content of the file:

**File:** `config/prometheus.yml`
```yaml
# Prometheus keeps numbers over time. It visits each address below and reads the numbers.
global:
  scrape_interval: 5s        # how often to visit. 15s to 60s is usual in real projects

scrape_configs:
  - job_name: prometheus     # Prometheus reads its own numbers too
    static_configs:
      - targets: ["127.0.0.1:9090"]

  - job_name: practice       # the tiny program from lesson 05
    static_configs:
      - targets: ["127.0.0.1:8010"]

  - job_name: order-service  # Java
    metrics_path: /actuator/prometheus
    static_configs:
      - targets: ["127.0.0.1:8081"]

  - job_name: assistant      # Python AI assistant
    static_configs:
      - targets: ["127.0.0.1:8000"]

  - job_name: tempo
    static_configs:
      - targets: ["127.0.0.1:3200"]
```

```bat
curl -X POST http://127.0.0.1:9090/-/reload
```

### Step 7. Find the test trace

In Grafana: **Explore**, choose **Tempo**, query type **TraceQL**:

```text
{ resource.service.name = "setup-test" }
```

**Expected result:** one trace named `hello-tempo`.
**If it fails:** wait one minute and run the query again.
<!-- check: http://127.0.0.1:3200/api/search?q=%7Bresource.service.name%3D%22setup-test%22%7D | hello-tempo -->

## Verify

- ☐ Both data sources are listed
- ☐ The test trace is found
- ☐ In **Explore > Prometheus**, `up` shows your programs

## Adapt to your project

| Value | Where |
|---|---|
| Tempo address | `datasources.yml` and your programs |
| Retention | `tempo.yaml` |
| Grafana password | Change it before others can reach Grafana |

**Next:** [10. Add traces to Java](../10-java-traces/index.html)
