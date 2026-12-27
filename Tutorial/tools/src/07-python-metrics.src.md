# 07. Add metrics to Python

**Objective:** the assistant publishes metrics for questions, model calls, tokens, cost and tools.

## Prerequisites

| Item | Requirement |
|---|---|
| Lesson 06 | Prometheus and the order service running |

| Term | Meaning |
|---|---|
| Histogram | Counts times in ranges. Used to calculate "95 of 100 answers are faster than X" |
| Token | The unit of text that AI models charge for |

## Files

| Step | File | Action |
|---|---|---|
| 1 | `requirements.txt` | Change |
| 2 | `metrics.py` | Create |
| 3 | `model.py`, `app.py` | Change |
| 4 | `prometheus.yml` | Change |

## Steps

### Step 1. Add the library

Press **Ctrl+C** in the assistant window.

<!-- stop: assistant -->
```bat
notepad assistant\requirements.txt
```

{{change:07:assistant/requirements.txt}}

```bat
%TOOLS%\uv\uv.exe pip install -p .venv\Scripts\python.exe -r assistant\requirements.txt
```

**Expected result:** `Installed` followed by the new packages.

**If it fails:** `Failed to download`: check the internet connection and run the command again.

### Step 2. Define the metrics

```bat
notepad assistant\metrics.py
```

{{file:lesson-07:assistant/metrics.py}}

### Step 3. Record the metrics

```bat
notepad assistant\model.py
```

{{change:07:assistant/model.py}}

Token counts and prices are made-up values for the simulated model.

```bat
notepad assistant\app.py
```

{{change:07:assistant/app.py}}

### Step 4. Add the target

```bat
notepad config\prometheus.yml
```

{{change:07:config/prometheus.yml}}

### Step 5. Start, reload and ask

In the assistant window:

```bat
.venv\Scripts\python.exe assistant\app.py
```

<!-- check: http://127.0.0.1:8000/health | up -->

In a third project window:

```bat
curl -X POST http://127.0.0.1:9090/-/reload
curl -s -X POST http://127.0.0.1:8000/chat -H "Content-Type: application/json" -d "{\"topic\":\"order\"}"
curl -s http://127.0.0.1:8000/metrics | findstr assistant_questions_total
```

**Expected result:** `assistant_questions_total{outcome="answered",topic="order"} 1.0`
<!-- check: output | assistant_questions_total{ -->
<!-- check: http://127.0.0.1:9090/api/v1/query?query=assistant_tokens_total | direction -->

## Verify

- ☐ Target `assistant` is **UP**
- ☐ `assistant_tokens_total` has `input` and `output` lines

## Adapt to your project

| Value | Change to |
|---|---|
| Token counts | The counts returned by your AI provider |
| `PRICE_PER_1000` | Your provider's prices |

{{next}}
