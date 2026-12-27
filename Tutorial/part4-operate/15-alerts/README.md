# 15. Create alerts

**Objective:** Prometheus reports a stopped program, failing model calls and slow answers.

![Alerts in Prometheus](images/10-alerts.png)

## Prerequisites

| Item | Requirement |
|---|---|
| Lesson 14 | All programs running |

| State | Meaning |
|---|---|
| Inactive | The condition is false |
| Pending | True, but not yet for the time in `for` |
| Firing | True for long enough |

## Steps

### Step 1. Write the rules

```bat
notepad config\alerts.yml
```

**File:** `config/alerts.yml`
```yaml
# Alert rules. "expr" is the question. "for" is how long the answer must stay true before it fires.
groups:
  - name: sample-shop
    rules:
      - alert: ProgramDown
        expr: up == 0
        for: 30s
        labels: { severity: critical }
        annotations:
          summary: "{{ $labels.job }} does not answer"
          what_to_do: "Check that the program is running, then read its messages."

      - alert: ModelErrors
        expr: sum(rate(assistant_model_calls_total{outcome="error"}[1m])) / sum(rate(assistant_model_calls_total[1m])) > 0.05
        for: 30s
        labels: { severity: warning }
        annotations:
          summary: "More than 5 of every 100 model calls fail"
          what_to_do: "Open the AI calls dashboard, then search traces with status=error."

      - alert: SlowAnswers
        expr: histogram_quantile(0.95, sum by (le) (rate(assistant_answer_seconds_bucket[1m]))) > 3
        for: 30s
        labels: { severity: warning }
        annotations:
          summary: "The slowest 5 of 100 answers take more than 3 seconds"
          what_to_do: "Search traces longer than 3 seconds and see which step is long."
```

```bat
notepad config\prometheus.yml
```

New or changed lines:

```text
  evaluation_interval: 5s    # how often to check alert rules
rule_files:
  - alerts.yml
```

Replace the whole content of the file:

**File:** `config/prometheus.yml`
```yaml
# Prometheus keeps numbers over time. It visits each address below and reads the numbers.
global:
  scrape_interval: 5s        # how often to visit. 15s to 60s is usual in real projects
  evaluation_interval: 5s    # how often to check alert rules

rule_files:
  - alerts.yml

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

Stop the traffic window with **Ctrl+C**, then reload:

<!-- stop: traffic -->
```bat
curl -X POST http://127.0.0.1:9090/-/reload
```

**Expected result:** <http://127.0.0.1:9090/alerts> lists three rules.
<!-- check: http://127.0.0.1:9090/api/v1/rules | SlowAnswers -->

### Step 2. Test ProgramDown

Press **Ctrl+C** in the order window.

<!-- stop: order -->
**Expected result:** after about 40 seconds, `ProgramDown` is **Firing**.
<!-- check: http://127.0.0.1:9090/api/v1/alerts | "state":"firing" -->

Start it again in the order window:

```bat
java -jar order-service\target\order-service.jar
```

<!-- check: http://127.0.0.1:8081/wallet | 2400 -->

### Step 3. Test ModelErrors

This sends 60 questions that fail. It takes about 1 minute.

```bat
for /l %i in (1,1,60) do @curl -s -o NUL -X POST http://127.0.0.1:8000/chat -H "Content-Type: application/json" -d "{\"topic\":\"error\"}"
```

**Expected result:** `ModelErrors` is **Pending**, then **Firing**.
<!-- check: http://127.0.0.1:9090/api/v1/alerts | ModelErrors -->

### Step 4. Test SlowAnswers

This sends 25 slow questions. It takes about 2 minutes.

```bat
for /l %i in (1,1,25) do @curl -s -o NUL -X POST http://127.0.0.1:8000/chat -H "Content-Type: application/json" -d "{\"topic\":\"slow\"}"
```

**Expected result:** `SlowAnswers` is **Pending**, then **Firing**.
<!-- check: http://127.0.0.1:9090/api/v1/alerts | SlowAnswers -->

Prometheus only shows the alert. To send email or chat messages, add Alertmanager or use Grafana alerting.

## Verify

- ☐ Each of the three rules fired once
- ☐ The alerts return to **Inactive** afterwards

## Adapt to your project

| Value | Change to |
|---|---|
| Limits `0.05` and `3` | Limits that need action in your project |
| `for` | Longer, to avoid alerts for short peaks |
| `what_to_do` | The first action for the person on duty |

**Next:** [16. Find faults](../16-find-faults/index.html)
