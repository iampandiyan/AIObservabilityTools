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

{{file:lesson-15:config/alerts.yml}}

```bat
notepad config\prometheus.yml
```

{{change:15:config/prometheus.yml}}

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

{{next}}
