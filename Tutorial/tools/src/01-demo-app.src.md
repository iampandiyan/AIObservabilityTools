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

<div class="play" data-play="map"></div>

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

{{file:demo:setup.bat}}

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

{{lines:demo:scripts/setup.ps1|& $uv venv|& $uv venv}}
{{lines:demo:scripts/setup.ps1|& $uv pip install|& $uv pip install}}
{{lines:demo:scripts/setup.ps1|'maven\bin\mvn.cmd'|'maven\bin\mvn.cmd'}}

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

{{lines:demo:sample/order-service/pom.xml|<!-- Metrics|micrometer-registry-prometheus}}

and the page is opened:

{{lines:demo:sample/order-service/src/main/resources/application.properties|management.endpoints.web.exposure|management.endpoints.web.exposure}}

Python, one address:

{{lines:demo:sample/assistant/app.py|@app.get("/metrics")|return Response(generate_latest()}}

### Link 2. Prometheus is told where to go

{{lines:demo:config/prometheus/prometheus.yml|- job_name: order-service|127.0.0.1:8000}}

**Change for your project:** the `job_name`, the host and port, and the path if it is not `/metrics`.

### Link 3. The program sends traces to Tempo

{{lines:demo:sample/order-service/src/main/resources/application.properties|management.tracing.sampling|management.otlp.metrics.export}}

{{lines:demo:sample/assistant/telemetry.py|resource=Resource.create|trace.set_tracer_provider(provider)}}

**Change for your project:** the service name, and the address if Tempo is on another machine.

### Link 4. Tempo listens

{{lines:demo:config/tempo/tempo.yaml|distributor:|endpoint: 127.0.0.1:4318}}

The number `4318` here and in link 3 must be the same.

### Link 5. Grafana asks both

{{lines:demo:config/grafana/provisioning/datasources/datasources.yml|datasources:|url: http://127.0.0.1:3200}}

## The .bat files, explained

Now you have done by hand what they do. Each `.bat` only starts a PowerShell or Python script.

### start.bat

{{file:demo:start.bat}}

`%*` passes on what you type after it, so `start.bat grafana` starts one program. `if "%~1"=="" pause` keeps the window open when you double-click.

The list of programs is in one file. `Exe` and `Args` are the commands you typed in step 4; `Ready` is the link you checked.

{{lines:demo:scripts/services.ps1|$Services = @(|)}}

The script starts each one without a window, saves its process number, and waits for the `Ready` link:

{{lines:demo:scripts/start.ps1|$p = Start-Process|else { Write-Host "NOT OK}}

So the output of each program goes to the folder `logs\`, not to a window.

### stop.bat

It runs `scripts/stop.ps1`, which reads the saved process numbers and ends only those processes:

{{lines:demo:scripts/stop.ps1|foreach ($s in Select-Services|Remove-Item}}

### check.bat

It opens each `Ready` link and prints OK or NOT OK:

{{lines:demo:scripts/check.ps1|foreach ($s in $Services)|Write-Host "NOT OK}}

### traffic.bat

{{file:demo:traffic.bat}}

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
