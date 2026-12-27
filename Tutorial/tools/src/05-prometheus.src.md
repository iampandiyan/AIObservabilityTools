# 05. Collect metrics with Prometheus

**Objective:** publish numbers from a small program, collect them with Prometheus and view them.

![Prometheus targets](images/03-targets.png)

## Prerequisites

| Item | Requirement |
|---|---|
| Lesson 00 | Tools installed |
| Ports | 8010 and 9090 not in use |

| Term | Meaning |
|---|---|
| Counter | A number that only goes up, such as questions asked |
| Gauge | A number that goes up and down, such as customers waiting |
| Scrape | Prometheus reading a program's metrics page |
| Target | A program that Prometheus scrapes |

## Files

| Step | File | Action |
|---|---|---|
| 1 | `practice\meter.py` | Create |
| 3 | `config\prometheus.yml` | Create |

## Steps

### Step 1. Create a program that publishes metrics

```bat
mkdir practice config data
notepad practice\meter.py
```

{{file:lesson-05:practice/meter.py}}

### Step 2. Start it

In a new project window (the **meter window**). Lesson 03 created `.venv`.

```bat
.venv\Scripts\python.exe practice\meter.py
```

**Expected result:** <http://127.0.0.1:8010/metrics> shows:

```text
# TYPE practice_questions_total counter
practice_questions_total{topic="order"} 12
```

| Part | Meaning |
|---|---|
| `practice_questions_total` | Metric name |
| `topic="order"` | Label: splits one metric into groups |
| `12` | Current value |

<!-- check: http://127.0.0.1:8010/metrics | practice_questions_total -->

### Step 3. Configure Prometheus

```bat
notepad config\prometheus.yml
```

{{file:lesson-05:config/prometheus.yml}}

| Setting | Meaning |
|---|---|
| `scrape_interval` | How often to read |
| `job_name` | Name of the program in Prometheus |
| `targets` | Host and port. Prometheus reads `/metrics` there |

YAML uses spaces for structure. Do not use tabs.

### Step 4. Start Prometheus

In a new project window (the **Prometheus window**):

```bat
%TOOLS%\prometheus\prometheus.exe --config.file=config/prometheus.yml --storage.tsdb.path=data/prometheus --storage.tsdb.retention.time=7d --web.listen-address=127.0.0.1:9090 --web.enable-lifecycle
```

**Expected result:** `Server is ready to receive web requests.` <http://127.0.0.1:9090/targets> shows `practice` and `prometheus` as **UP**.
**If it fails:** `error loading config file`: check the indentation in `prometheus.yml`.
<!-- check: http://127.0.0.1:9090/api/v1/query?query=up%7Bjob%3D%22practice%22%7D | "1" -->

### Step 5. Query the metric

Open <http://127.0.0.1:9090/query>. Enter each query and click **Execute**. Then open the **Graph** tab.

```text
practice_questions_total
```

```text
practice_waiting_customers
```

```text
rate(practice_questions_total[1m])
```

**Expected result:** the first line climbs, the second goes up and down, the third shows questions per second.

![A counter as a graph](images/03-graph.png)

## Verify

- ☐ Target `practice` is **UP**
- ☐ Stop the meter: the target becomes **DOWN**. Start it again: **UP**

## Adapt to your project

| Value | Change to |
|---|---|
| `job_name` | Your program's name |
| `targets` | Your program's host and port |
| `scrape_interval` | 15s to 60s is usual |

{{next}}
