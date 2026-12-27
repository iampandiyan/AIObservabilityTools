# 08. Query metrics with PromQL

**Objective:** write queries for rate, share of errors, slow answers and cost.

## Prerequisites

| Item | Requirement |
|---|---|
| Lesson 07 | Prometheus, order service and assistant running |

## Steps

### Step 1. Create traffic

```bat
mkdir scripts
notepad scripts\traffic.py
```

{{file:lesson-08:scripts/traffic.py}}

In a new project window (the **traffic window**):

```bat
.venv\Scripts\python.exe scripts\traffic.py 600
```

**Expected result:** `Making traffic for 600 seconds.`

### Step 2. Count and rate

Run each query in <http://127.0.0.1:9090/query>.

```text
sum(assistant_questions_total)
```

```text
sum by (topic) (rate(assistant_questions_total[1m]))
```

```text
sum(increase(shop_checkouts_total{result="success"}[5m]))
```

| Function | Meaning |
|---|---|
| `sum` | Add the lines together |
| `by (topic)` | One line for each topic |
| `rate(...[1m])` | Increase per second, over the last minute |
| `increase(...[5m])` | Increase over 5 minutes |
| `{result="success"}` | Keep lines with this label |

<!-- check: http://127.0.0.1:9090/api/v1/query?query=sum%20by%20(topic)%20(rate(assistant_questions_total%5B1m%5D)) | topic -->

### Step 3. Share of errors

```text
sum(rate(assistant_model_calls_total{outcome="error"}[5m])) / sum(rate(assistant_model_calls_total[5m]))
```

**Expected result:** a number between 0 and 1. `0.02` means 2 of 100 calls fail.

### Step 4. Slow answers

```text
histogram_quantile(0.95, sum by (le) (rate(assistant_answer_seconds_bucket[5m])))
```

**Expected result:** a time in seconds. 95 of 100 answers are faster.

![p95 answer time](images/05-p95.png)

### Step 5. Cost

```text
sum(rate(assistant_cost_usd_total[5m])) * 3600
```

**Expected result:** the cost per hour at the current speed.
<!-- check: http://127.0.0.1:9090/api/v1/query?query=sum(rate(assistant_cost_usd_total%5B5m%5D))*3600 | value -->

## Verify

- ☐ All queries show a value
- ☐ You can show payment time with `shop_payment_seconds_bucket`, using the step 4 pattern

## Adapt to your project

| Question | Pattern |
|---|---|
| How many per second? | `sum(rate(COUNTER[5m]))` |
| What share fails? | `rate` of failures / `rate` of all |
| How slow? | `histogram_quantile(0.95, sum by (le) (rate(NAME_bucket[5m])))` |

{{next}}
