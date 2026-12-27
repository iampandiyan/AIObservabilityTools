# 11. Add traces to Python

**Objective:** one question appears as one trace, across Python and Java, with each model call and tool.

![One question as a trace](images/06-trace.png)

## Prerequisites

| Item | Requirement |
|---|---|
| Lesson 10 | Tempo, Grafana and order service running |

## Files

| Step | File | Action |
|---|---|---|
| 1 | `requirements.txt` | Change |
| 2 | `telemetry.py` | Create |
| 3 | `model.py`, `app.py` | Change |

## Steps

### Step 1. Add the libraries

Press **Ctrl+C** in the assistant window.

<!-- stop: assistant -->
```bat
notepad assistant\requirements.txt
```

{{change:11:assistant/requirements.txt}}

```bat
%TOOLS%\uv\uv.exe pip install -p .venv\Scripts\python.exe -r assistant\requirements.txt
```

**Expected result:** `Installed` followed by the new packages.

**If it fails:** `Failed to download`: check the internet connection and run the command again.

### Step 2. Configure tracing

```bat
notepad assistant\telemetry.py
```

{{file:lesson-11:assistant/telemetry.py}}

The `httpx` instrumentation adds a `traceparent` header to each call. Java reads it and continues the same trace.

### Step 3. Add spans for model and tools

```bat
notepad assistant\model.py
```

{{change:11:assistant/model.py}}

The `gen_ai.*` names follow the OpenTelemetry naming for AI calls. Question and answer text is left out unless `CAPTURE_TEXT` is `true`.

```bat
notepad assistant\app.py
```

{{change:11:assistant/app.py}}

### Step 4. Start and ask

In the assistant window:

```bat
.venv\Scripts\python.exe assistant\app.py
```

<!-- check: http://127.0.0.1:8000/health | up -->

In a third project window:

```bat
curl -s -X POST http://127.0.0.1:8000/chat -H "Content-Type: application/json" -d "{\"topic\":\"order\"}"
```

### Step 5. View the trace

```text
{ name = "execute_tool get_order" }
```

**Expected result:** one trace with `POST /chat`, `guardrail`, two `chat demo-mini`, `execute_tool get_order` and the Java request.
<!-- check: http://127.0.0.1:3200/api/search?q=%7Bname%3D%22execute_tool%20get_order%22%7D | assistant -->

## Verify

- ☐ Both `assistant` and `order-service` appear in one trace
- ☐ A `chat demo-mini` span shows token counts

## Adapt to your project

| Value | Change to |
|---|---|
| `service.name` | Your service name |
| `model_call` | Put the same span around your real model call |

{{next}}
