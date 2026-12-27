# 13. Search traces with TraceQL

**Objective:** find failed, slow and specific requests.

![Searching for errors](images/08-error.png)

## Prerequisites

| Item | Requirement |
|---|---|
| Lesson 12 | All programs running |

## Steps

### Step 1. Create traffic

In the traffic window:

<!-- stop: traffic -->
```bat
.venv\Scripts\python.exe scripts\traffic.py 600
```

### Step 2. Run the searches

In Grafana, **Explore > Tempo > TraceQL**.

| To find | Query |
|---|---|
| Failed requests | `{ status = error }` |
| Requests slower than 3 seconds | `{ duration > 3s }` |
| One tool | `{ span.gen_ai.tool.name = "refund_order" }` |
| Blocked questions | `{ span.guardrail.blocked = true }` |
| Large model calls | `{ span.gen_ai.usage.input_tokens > 250 }` |
| Slow steps of one service | `{ resource.service.name = "order-service" && duration > 200ms }` |

| Part | Meaning |
|---|---|
| `resource.` | A property of the program |
| `span.` | A property of one step |
| `&&` | Both conditions |

**Expected result:** each query returns a list. Open one trace from each.
<!-- check: http://127.0.0.1:3200/api/search?q=%7Bstatus%3Derror%7D | traceID -->
<!-- check: http://127.0.0.1:3200/api/search?q=%7Bspan.guardrail.blocked%3Dtrue%7D | traceID -->

### Step 3. Record question and answer text

Text can contain private data. Use this only with test data.

In the assistant window, press **Ctrl+C**, then:

<!-- stop: assistant -->
```bat
set "CAPTURE_TEXT=true"
.venv\Scripts\python.exe assistant\app.py
```

<!-- check: http://127.0.0.1:8000/health | up -->

In a third project window:

```bat
curl -s -X POST http://127.0.0.1:8000/chat -H "Content-Type: application/json" -d "{\"topic\":\"policy\"}"
```

```text
{ span.assistant.answer != "" }
```

**Expected result:** the `chat demo-mini` span shows `assistant.prompt` and `assistant.answer`.
<!-- check: http://127.0.0.1:3200/api/search?q=%7Bspan.assistant.answer!%3D%22%22%7D | traceID -->

### Step 4. Turn text recording off

In the assistant window, press **Ctrl+C**, then:

<!-- stop: assistant -->
```bat
set "CAPTURE_TEXT="
.venv\Scripts\python.exe assistant\app.py
```

<!-- check: http://127.0.0.1:8000/health | up -->

## Verify

- ☐ You found one failed, one slow and one blocked request
- ☐ `CAPTURE_TEXT` is off again

## Adapt to your project

| Value | Change to |
|---|---|
| Names in queries | The span names and properties of your programs |

**Next:** [14. Build dashboards](../../part4-operate/14-dashboards/index.html)
