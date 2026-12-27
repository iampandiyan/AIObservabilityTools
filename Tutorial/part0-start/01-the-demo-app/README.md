# 01. The demo app: what runs, how it is set up, how it links to the tools

**Role hat: Course Architect.** In this lesson you run the finished app and look inside it. From lesson 02 you build it yourself.

**End state of this lesson:** six programs running, each started by you with a typed command, one metric seen in Prometheus, one trace seen in Grafana, and no `.bat` file that you do not understand.

## 1. Goal and time box

**60 minutes** (15 reading, 45 doing). After this lesson you can:

- Say what each program does, on which port, and who talks to whom.
- Start and stop every program without `start.bat`.
- Point to the exact lines that link the app to Prometheus, Tempo and Grafana.
- Explain what every `.bat` file does.

## 2. Why it matters

If you only double-click a file and see green words, you have learned nothing you can use at work. At work there is no `start.bat` for your project. You must know which programs exist and what each one needs.

## 3. Concepts explained

### The architecture

![Architecture of the demo app](images/architecture.png)

| Program | What it does | Port | Written in | Its settings |
|---|---|---|---|---|
| AI assistant | Answers questions; shows the shop page | 8000 | Python | `sample/assistant/` |
| Order service | Orders, stock, payment, review queue | 8081 | Java | `sample/order-service/src/main/resources/` |
| Practice meter | A tiny program that only gives out numbers | 8010 | Python | `practice/meter.py` |
| Prometheus | Visits the programs and keeps their numbers | 9090 | ready-made tool | `config/prometheus/` |
| Tempo | Receives and keeps traces | 4318 (in), 3200 (out) | ready-made tool | `config/tempo/tempo.yaml` |
| Grafana | Draws dashboards, searches traces | 3000 | ready-made tool | `config/grafana/` |

### Three words

- **Metric**: a number about a program, such as "questions answered".
- **Trace**: the journey of one request, step by step, with times.
- **Span**: one step of a trace.

Notice the direction. **Prometheus comes to your program** and reads a page. **Your program goes to Tempo** and sends.

### One question, five steps

![The journey of one question](images/journey.png)

Click each part to see its job:

*(Open index.html to try the playable diagram.)*

## 4. Setup steps

You need Windows 10 or 11, about 4 GB of free disk, and internet for the first run.

Open PowerShell in the folder `Code\demo`. **Every command in this lesson is typed there.** For example, if you put the project in `C:\obs`:

```powershell
cd C:\obs\Code\demo
```

**Change:** `C:\obs` to wherever you put the project.

## 5. Step by step

### Step 1. Look at the folders

```text
Code\demo
  config\      settings of Prometheus, Tempo, Grafana
  practice\    the practice meter
  sample\      the assistant (Python) and the order service (Java)
  scripts\     what the .bat files run
  tools\       appears in step 2: the downloaded programs
```

### Step 2. Get the tools and build the app

**Run:**

```powershell
.\setup.bat
```

This is the one `.bat` you run now, because downloading six tools by hand takes a long time (lesson 00 will show that way). Here is what is inside it, so it is not blind:

**File:** `setup.bat`
```bat
@echo off
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0scripts\setup.ps1"
pause
```

`@echo off` hides the commands. `%~dp0` means "the folder this file is in". `-ExecutionPolicy Bypass` lets Windows run the script this once. So the whole file says: run `scripts\setup.ps1`. That script does this:

| # | It does | By hand it would be |
|---|---|---|
| 1 | Downloads Prometheus, Grafana, Tempo, uv, Java, Maven into `tools\` | Six downloads in a browser |
| 2 | Compares each file's **checksum** with the list in `scripts/versions.ps1` | Checking that the download is not damaged or changed |
| 3 | Unzips each one | Right-click, Extract |
| 4 | Makes a Python environment in `.venv` | `uv venv` |
| 5 | Installs the Python packages | `uv pip install -r requirements.txt` |
| 6 | Builds the Java service | `mvn package` |

The three commands of rows 4 to 6 are these lines:

From `scripts/setup.ps1`, line 43:
```powershell
    & $uv venv --python 3.13.18 --managed-python (Join-Path $Root '.venv')
```
From `scripts/setup.ps1`, line 49:
```powershell
& $uv pip install --quiet --python (Join-Path $Root '.venv\Scripts\python.exe') -r (Join-Path $Root 'sample\assistant\requirements.txt')
```
From `scripts/setup.ps1`, line 56:
```powershell
& (Join-Path $ToolsDir 'maven\bin\mvn.cmd') -q -B "-Dmaven.repo.local=$ToolsDir\m2" -f (Join-Path $Root 'sample\order-service\pom.xml') package
```

**Check:** the last line is `Setup finished.` **Stuck?** *checksum differs* or *Download failed*: run it again.

### Step 3. Make two folders

Grafana and Tempo keep their files here and Grafana does not create its folder itself.

**Copy and run:**

```powershell
New-Item -ItemType Directory -Force data\grafana, data\tempo
```

### Step 4. Start the six programs, one terminal each

Open a new PowerShell window (or a new terminal tab) **for each command**, and `cd` to `Code\demo` in it. A program keeps its window busy. To stop it, press **Ctrl+C** in that window.

**4.1 Tempo** (start it first, so no trace is lost)

```powershell
.\tools\tempo\tempo.exe -config.file=config/tempo/tempo.yaml
```

**Check:** open <http://127.0.0.1:3200/ready>. You should see `ready`. It may take 20 seconds.
**Change for your project:** only the settings file.

**4.2 Prometheus**

```powershell
.\tools\prometheus\prometheus.exe --config.file=config/prometheus/prometheus.yml --storage.tsdb.path=data/prometheus --storage.tsdb.retention.time=7d --web.listen-address=127.0.0.1:9090 --web.enable-lifecycle
```

| Part | Meaning |
|---|---|
| `--config.file` | Which programs to visit |
| `--storage.tsdb.path` | Where to keep the numbers |
| `--storage.tsdb.retention.time` | Keep them 7 days |
| `--web.listen-address` | Only this laptop can open it |
| `--web.enable-lifecycle` | Allows reloading the settings without a restart |

**Check:** <http://127.0.0.1:9090/targets>. Some targets are **DOWN**: those programs are not started yet.

**4.3 Grafana**

```powershell
.\tools\grafana\bin\grafana.exe server --homepath tools/grafana --config config/grafana/grafana.ini
```

`--homepath` is where Grafana is installed. `--config` is our settings file.
**Check:** <http://127.0.0.1:3000>, sign in with `admin` / `admin`.

**4.4 Practice meter**

```powershell
.\.venv\Scripts\python.exe practice\meter.py
```

**Check:** <http://127.0.0.1:8010/metrics> shows lines of text with numbers.

**4.5 AI assistant**

```powershell
.\.venv\Scripts\python.exe sample\assistant\app.py
```

**Check:** <http://127.0.0.1:8000> shows the shop.

**4.6 Order service**

```powershell
.\tools\jdk\bin\java.exe -jar sample\order-service\target\order-service.jar
```

**Check:** <http://127.0.0.1:8081/actuator/health> shows `"status":"UP"`.

**If a window shows "port already in use"**, the program is already running, perhaps from `start.bat`. Run `.\stop.bat`.

### Step 5. Use the app

Open <http://127.0.0.1:8000> and press **Where is my order**, **Prompt injection** and **Model error**.

![The sample shop](images/00-shop.png)

### Step 6. See the numbers

**Link:** <http://127.0.0.1:9090/query>. Type `up` and press Execute.
**Check:** every line ends with `1`. A `0` names a program that does not answer.

Then type `assistant_questions_total`. **Check:** one line for each button you pressed.

![Prometheus targets](images/03-targets.png)

### Step 7. See one trace

In Grafana: **Explore**, choose **Tempo**, then **TraceQL**, type `{ name = "execute_tool get_order" }`, run, and click a trace ID. A new trace can take up to a minute to appear.

![One question as a trace](images/06-trace.png)

### Step 8. See a dashboard

In Grafana: **Dashboards > Sample shop > Support assistant**. For more lines on the graphs, open one more terminal and run:

```powershell
.\.venv\Scripts\python.exe scripts\traffic.py 180
```

![Support assistant dashboard](images/09-support.png)

## How each program is linked to the tools

This is the heart of the course. Five links. Lessons 05 to 14 make you type each of them.

### Link 1. The program gives out numbers

Java, two libraries:

From `sample/order-service/pom.xml`, line 19:
```xml
    <!-- Metrics: the /actuator/prometheus page -->
    <dependency><groupId>org.springframework.boot</groupId><artifactId>spring-boot-starter-actuator</artifactId></dependency>
    <dependency><groupId>io.micrometer</groupId><artifactId>micrometer-registry-prometheus</artifactId></dependency>
```

and the page is opened:

From `sample/order-service/src/main/resources/application.properties`, line 9:
```properties
management.endpoints.web.exposure.include=health,prometheus
```

Python, one address:

From `sample/assistant/app.py`, line 133:
```python
@app.get("/metrics")
def metrics_page():
    return Response(generate_latest(), media_type=CONTENT_TYPE_LATEST)
```

### Link 2. Prometheus is told where to go

From `config/prometheus/prometheus.yml`, line 22:
```yaml
  - job_name: order-service  # Java
    metrics_path: /actuator/prometheus
    static_configs:
      - targets: ["127.0.0.1:8081"]

  - job_name: assistant      # Python AI assistant
    static_configs:
      - targets: ["127.0.0.1:8000"]
```

**Change for your project:** the `job_name`, the host and port, and the path if it is not `/metrics`.

### Link 3. The program sends traces to Tempo

From `sample/order-service/src/main/resources/application.properties`, line 15:
```properties
management.tracing.sampling.probability=1.0
management.opentelemetry.tracing.export.otlp.endpoint=http://127.0.0.1:4318/v1/traces
# Tempo takes traces only, so do not push metrics there
management.otlp.metrics.export.enabled=false
```

From `sample/assistant/telemetry.py`, line 28:
```python
        resource=Resource.create({"service.name": "assistant"}),          # the name you see in Grafana
        sampler=ParentBased(TraceIdRatioBased(float(os.getenv("TRACING_SAMPLING", "1.0")))),
    )
    endpoint = os.getenv("OTLP_TRACES_ENDPOINT", "http://127.0.0.1:4318/v1/traces")
    provider.add_span_processor(BatchSpanProcessor(OTLPSpanExporter(endpoint=endpoint), schedule_delay_millis=1000))
    trace.set_tracer_provider(provider)
```

**Change for your project:** the service name, and the address if Tempo is on another machine.

### Link 4. Tempo listens

From `config/tempo/tempo.yaml`, line 7:
```yaml
distributor:
  receivers:
    otlp:
      protocols:
        http:
          endpoint: 127.0.0.1:4318  # apps send traces here
```

The number `4318` here and in link 3 must be the same.

### Link 5. Grafana asks both

From `config/grafana/provisioning/datasources/datasources.yml`, line 3:
```yaml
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

## The .bat files, explained

Now you have done by hand what they do. Each `.bat` only starts a PowerShell or Python script.

### start.bat

**File:** `start.bat`
```bat
@echo off
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0scripts\start.ps1" %*
if "%~1"=="" pause
```

`%*` passes on what you type after it, so `start.bat grafana` starts one program. `if "%~1"=="" pause` keeps the window open when you double-click.

The list of programs is in one file. `Exe` and `Args` are the commands you typed in step 4; `Ready` is the link you checked.

From `scripts/services.ps1`, line 2:
```powershell
$Services = @(
  @{ Name='tempo';      Exe='tools\tempo\tempo.exe';           Args='-config.file=config/tempo/tempo.yaml'; Ready='http://127.0.0.1:3200/ready' }
  @{ Name='prometheus'; Exe='tools\prometheus\prometheus.exe'; Args='--config.file=config/prometheus/prometheus.yml --storage.tsdb.path=data/prometheus --storage.tsdb.retention.time=7d --web.listen-address=127.0.0.1:9090 --web.enable-lifecycle'; Ready='http://127.0.0.1:9090/-/ready' }
  @{ Name='grafana';    Exe='tools\grafana\bin\grafana.exe';   Args='server --homepath tools/grafana --config config/grafana/grafana.ini'; Ready='http://127.0.0.1:3000/api/health' }
  @{ Name='practice';   Exe='.venv\Scripts\python.exe';       Args='practice/meter.py'; Ready='http://127.0.0.1:8010/metrics' }
  @{ Name='assistant';     Exe='.venv\Scripts\python.exe'; Args='sample/assistant/app.py'; Ready='http://127.0.0.1:8000/health' }
  @{ Name='order-service'; Exe='tools\jdk\bin\java.exe';   Args='-jar sample/order-service/target/order-service.jar'; Ready='http://127.0.0.1:8081/actuator/health' }
)
```

The script starts each one without a window, saves its process number, and waits for the `Ready` link:

From `scripts/start.ps1`, line 13:
```powershell
    $p = Start-Process $exe -ArgumentList $s.Args -WorkingDirectory $Root -WindowStyle Hidden -PassThru `
        -RedirectStandardOutput "$LogDir\$name.out.log" -RedirectStandardError "$LogDir\$name.log"
    Set-Content (Join-Path $RunDir "$name.pid") $p.Id

    $limit = (Get-Date).AddSeconds(90)
    while (-not (Test-Url $s.Ready) -and -not $p.HasExited -and (Get-Date) -lt $limit) { Start-Sleep -Seconds 1 }
    if (Test-Url $s.Ready) { Write-Host "STARTED  $name" }
    else { Write-Host "NOT OK   $name did not answer. Read logs\$name.log" }
```

So the output of each program goes to the folder `logs\`, not to a window.

### stop.bat

It runs `scripts/stop.ps1`, which reads the saved process numbers and ends only those processes:

From `scripts/stop.ps1`, line 4:
```powershell
foreach ($s in Select-Services $args) {
    $p = Get-OurProcess $s.Name
    if ($p) {
        & taskkill.exe /PID $p.Id /T /F | Out-Null
        Write-Host "STOPPED  $($s.Name)"
    } else { Write-Host "-        $($s.Name) was not running" }
    Remove-Item (Join-Path $RunDir "$($s.Name).pid") -ErrorAction SilentlyContinue
```

### check.bat

It opens each `Ready` link and prints OK or NOT OK:

From `scripts/check.ps1`, line 3:
```powershell
foreach ($s in $Services) {
    if (Test-Url $s.Ready) { Write-Host "OK       $($s.Name)" -ForegroundColor Green }
    else { Write-Host "NOT OK   $($s.Name): run start.bat, then read logs\$($s.Name).log" -ForegroundColor Red }
```

### traffic.bat

**File:** `traffic.bat`
```bat
@echo off
"%~dp0.venv\Scripts\python.exe" "%~dp0scripts\traffic.py" %*
```

It is the command of step 8.

## 6. Common mistakes

| Mistake | Symptom |
|---|---|
| Typing commands in the wrong folder | `is not recognized` or `file not found` |
| Closing the window of a program | It stops; its target shows DOWN |
| Running `start.bat` while programs run by hand | "another program already uses its port" |
| Skipping step 3 | Grafana stops with "failed to create SQLite database file" |
| Looking for a trace at once | Nothing found; wait up to a minute |

## 7. Production issues and design notes

- These settings listen on `127.0.0.1`, so only your laptop can open them. On a server, never open these ports to the internet.
- `admin` / `admin` is for a laptop only.
- A real system starts these with a service manager, Docker or Kubernetes, not with terminal windows. The settings stay much the same.

## 8. Architect lens

The app does not depend on the tools to work. Stop Tempo and the shop still answers; you only lose traces. Keep it that way: monitoring must never break the product.

## 9. Self-check quiz

1. Which port receives traces?
2. Who starts the conversation for metrics?
3. Where does Grafana keep the measurements?
4. A target shows DOWN. Name two things to check.

<details><summary>Answers</summary>

1. 4318.
2. Prometheus: it visits the program.
3. Nowhere. It asks Prometheus and Tempo.
4. Is the program running; are the port and path in `prometheus.yml` right.

</details>

## 10. Interview Q&A

- **"Why three tools?"** Metrics say what and how often, traces say where the time went, and Grafana shows both in one place.
- **"Pull or push?"** Prometheus pulls metrics; the apps push traces to Tempo.
- **"What happens if monitoring is down?"** The application keeps working; data for that time is missing.

## 11. Recap

Six programs, five links, and no mystery files. Stop everything with **Ctrl+C** in each window.

**Next:** lesson 02. You start from an empty folder and write the order service yourself, with no monitoring yet.
