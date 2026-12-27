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

{{file:lesson-09:config/tempo.yaml}}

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

{{file:lesson-09:scripts/send_test_trace.py}}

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

{{file:lesson-09:config/grafana/grafana.ini}}

```bat
notepad config\grafana\provisioning\datasources\datasources.yml
```

{{file:lesson-09:config/grafana/provisioning/datasources/datasources.yml}}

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

{{change:09:config/prometheus.yml}}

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

{{next}}
