# 01. Run the demo application

**Objective:** start all six programs by command, and see one metric, one trace and one dashboard.

![The demo application](images/00-shop.png)

## Prerequisites

| Item | Requirement |
|---|---|
| Project folder | Copied to your laptop, on a short path such as `C:\obs` |
| Terminal | Windows PowerShell |
| Ports | 3000, 3200, 4318, 8000, 8010, 8081 and 9090 not in use |
| Internet | Needed for step 2 |

## Architecture

![Architecture](images/architecture.png)

| Program | Purpose | Port | Settings |
|---|---|---|---|
| AI assistant (Python) | Answers questions, serves the shop page | 8000 | `sample\assistant\` |
| Order service (Java) | Orders, stock, payment, review queue | 8081 | `sample\order-service\src\main\resources\` |
| Practice meter (Python) | Publishes sample metrics | 8010 | `practice\meter.py` |
| Prometheus | Collects and stores metrics | 9090 | `config\prometheus\` |
| Tempo | Receives and stores traces | 4318 in, 3200 out | `config\tempo\tempo.yaml` |
| Grafana | Dashboards and trace search | 3000 | `config\grafana\` |

Request flow for one question:

![Request flow](images/journey.png)

| Term | Meaning |
|---|---|
| Metric | A number about a program, recorded over time |
| Trace | The path of one request, with the time of each step |
| Span | One step in a trace |

## Steps

### Step 1. Set the project location

Run once. Replace `C:\obs` with your project folder.

```powershell
setx COURSE "C:\obs\Code"
```

Close all PowerShell windows and open a new one.

```powershell
cd $env:COURSE\demo
```

**Expected result:** the prompt ends with `Code\demo>`.
**If it fails:** `Cannot find path` means the folder in `setx` is wrong. Run `setx` again and reopen PowerShell.

### Step 2. Download the tools and build the application

```powershell
.\setup.bat
```

**Expected result:** `Setup finished.` The first run takes about 10 minutes.
**If it fails:** `Download failed` or `checksum differs`: run the command again.
Script details: [Appendix A](../../appendix/a-scripts/index.html).

### Step 3. Create the data folders

```powershell
New-Item -ItemType Directory -Force data\grafana, data\tempo
```

**Expected result:** two folders are listed.

### Step 4. Start Tempo

Open a new terminal for each of steps 4 to 9, and run `cd $env:COURSE\demo` first. Keep each terminal open.

```powershell
.\tools\tempo\tempo.exe -config.file=config/tempo/tempo.yaml
```

**Expected result:** <http://127.0.0.1:3200/ready> shows `ready` within 30 seconds.

### Step 5. Start Prometheus

```powershell
.\tools\prometheus\prometheus.exe --config.file=config/prometheus/prometheus.yml --storage.tsdb.path=data/prometheus --storage.tsdb.retention.time=7d --web.listen-address=127.0.0.1:9090 --web.enable-lifecycle
```

| Option | Purpose |
|---|---|
| `--config.file` | Programs to collect from |
| `--storage.tsdb.path` | Folder for the data |
| `--storage.tsdb.retention.time` | Keep data for 7 days |
| `--web.listen-address` | Accept connections from this laptop only |
| `--web.enable-lifecycle` | Allow reloading the settings without a restart |

**Expected result:** <http://127.0.0.1:9090/targets> opens. Programs not yet started show **DOWN**.

### Step 6. Start Grafana

```powershell
.\tools\grafana\bin\grafana.exe server --homepath tools/grafana --config config/grafana/grafana.ini
```

**Expected result:** <http://127.0.0.1:3000> opens. Sign in with `admin` / `admin`.
**If it fails:** `failed to create SQLite database file`: do step 3.

### Step 7. Start the practice meter

```powershell
.\.venv\Scripts\python.exe practice\meter.py
```

**Expected result:** <http://127.0.0.1:8010/metrics> shows lines of names and numbers.

### Step 8. Start the AI assistant

```powershell
.\.venv\Scripts\python.exe sample\assistant\app.py
```

**Expected result:** <http://127.0.0.1:8000> shows the shop.

### Step 9. Start the order service

```powershell
.\tools\jdk\bin\java.exe -jar sample\order-service\target\order-service.jar
```

**Expected result:** <http://127.0.0.1:8081/actuator/health> shows `"status":"UP"`.
**If it fails** (steps 4 to 9): `port already in use` means the program is already running. Press **Ctrl+C** in its terminal, or run `.\stop.bat` if you started it with `start.bat`.

### Step 10. Use the application

On <http://127.0.0.1:8000>, click **Where is my order**, **Prompt injection** and **Model error**.

**Expected result:** three lines under **What happened**, marked `answered`, `blocked` and `error`.

### Step 11. Check the metrics

Open <http://127.0.0.1:9090/query>. Run each query with **Execute**.

| Query | Expected result |
|---|---|
| `up` | One line for each program, value `1` |
| `assistant_questions_total` | One line for each button you clicked |

![Prometheus targets](images/03-targets.png)

**If it fails:** a value of `0` names a program that is not running.

### Step 12. Check a trace

In Grafana: **Explore > Tempo > TraceQL**. Run this query, then click a trace ID.

```text
{ name = "execute_tool get_order" }
```

**Expected result:** a list of spans with their durations.
**If it fails:** wait one minute and run the query again.

![One question as a trace](images/06-trace.png)

### Step 13. Check a dashboard

Create sample traffic in a new terminal:

```powershell
.\.venv\Scripts\python.exe scripts\traffic.py 180
```

In Grafana: **Dashboards > Sample shop > Support assistant**.

**Expected result:** the graphs show data.

![Support assistant dashboard](images/09-support.png)

### Step 14. Stop

Press **Ctrl+C** in each terminal.

**Expected result:** <http://127.0.0.1:9090> no longer opens.

## Connections between the application and the tools

| # | Connection | Configured in |
|---|---|---|
| 1 | The program publishes metrics | Java libraries and settings; a Python address |
| 2 | Prometheus collects them | `prometheus.yml` |
| 3 | The program sends traces | `application.properties`, `telemetry.py` |
| 4 | Tempo receives traces | `tempo.yaml` |
| 5 | Grafana reads both | `datasources.yml` |

### 1. Publish metrics

Java:

{{lines:demo:sample/order-service/pom.xml|<!-- Metrics|micrometer-registry-prometheus}}

{{lines:demo:sample/order-service/src/main/resources/application.properties|management.endpoints.web.exposure|management.endpoints.web.exposure}}

Python:

{{lines:demo:sample/assistant/app.py|@app.get("/metrics")|return Response(generate_latest()}}

### 2. Collect metrics

{{lines:demo:config/prometheus/prometheus.yml|- job_name: order-service|127.0.0.1:8000}}

### 3. Send traces

{{lines:demo:sample/order-service/src/main/resources/application.properties|management.tracing.sampling|management.otlp.metrics.export}}

{{lines:demo:sample/assistant/telemetry.py|resource=Resource.create|trace.set_tracer_provider(provider)}}

### 4. Receive traces

{{lines:demo:config/tempo/tempo.yaml|distributor:|endpoint: 127.0.0.1:4318}}

### 5. Read in Grafana

{{lines:demo:config/grafana/provisioning/datasources/datasources.yml|datasources:|url: http://127.0.0.1:3200}}

## Verify

- [ ] All six programs started from your own commands
- [ ] `up` shows `1` for every program
- [ ] One trace opened in Grafana
- [ ] One dashboard showing data

## Adapt to your project

| Value | Where | Change to |
|---|---|---|
| `job_name`, host and port | `prometheus.yml` | Your program |
| `metrics_path` | `prometheus.yml` | Needed only if the address is not `/metrics` |
| Service name | `application.properties`, `telemetry.py` | Your program's name |
| `4318` address | The same two files and `tempo.yaml` | Where your Tempo runs. All must match |

**Next:** [02. Build the order service](../../part1-build-the-app/02-order-service/index.html)
