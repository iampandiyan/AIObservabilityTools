# 03. Build the AI assistant

**Objective:** build a Python service on port 8000 with a web page. It answers shop questions by calling the order service and a simulated AI model.

![The shop page](images/00-shop.png)

## Prerequisites

| Item | Requirement |
|---|---|
| Lesson 02 | Completed, the service builds |
| Ports | 8000 and 8081 not in use |

## Files

| Step | File | Action |
|---|---|---|
| 2 | `assistant\requirements.txt` | Create |
| 3 | `assistant\model.py` | Create |
| 4 | `assistant\app.py` | Create |
| 5 | `assistant\page.html` | Copy |

## Steps

### Step 1. Start the order service

In a new project window (the **order window**):

<!-- stop: order -->
```bat
java -jar order-service\target\order-service.jar
```

**Expected result:** `Started OrderServiceApplication`.
**If it fails:** `Unable to access jarfile`: do lesson 02, step 6.
<!-- check: http://127.0.0.1:8081/wallet | 2400 -->

### Step 2. Install the Python libraries

In another project window (the **assistant window**):

```bat
mkdir assistant
notepad assistant\requirements.txt
```

{{file:lesson-03:assistant/requirements.txt}}

| Library | Purpose |
|---|---|
| `fastapi`, `uvicorn` | Web service and web server |
| `httpx` | Calls the order service |

```bat
%TOOLS%\uv\uv.exe venv --python 3.13.18 --managed-python .venv
%TOOLS%\uv\uv.exe pip install -p .venv\Scripts\python.exe -r assistant\requirements.txt
```

**Expected result:** `Installed` followed by a list of packages. `.venv` holds the libraries of this project only.

**If it fails:** `Failed to download`: check the internet connection and run the command again.

### Step 3. Create the simulated model

```bat
notepad assistant\model.py
```

{{file:lesson-03:assistant/model.py}}

| Code | Purpose |
|---|---|
| `model_call` | Waits like a real model and returns the given answer. No key, no cost |
| `tool_call` | Surrounds every tool call. Monitoring is added here later |

### Step 4. Create the assistant

```bat
notepad assistant\app.py
```

{{file:lesson-03:assistant/app.py}}

| Code | Purpose |
|---|---|
| `guardrail` | Stops a forbidden question before the model |
| `use_tool` | Gets data from the order service |
| `answer` | Model chooses a tool, the tool runs, model writes the answer |
| `/chat` | Address used by the web page |

### Step 5. Copy the web page

```bat
copy "%COURSE%\reference\lesson-03\assistant\page.html" assistant\
```

**Expected result:** `1 file(s) copied.`

### Step 6. Start the assistant

```bat
.venv\Scripts\python.exe assistant\app.py
```

**Expected result:** the window stays open without errors, and <http://127.0.0.1:8000> shows the shop.
**If it fails:** `ModuleNotFoundError`: repeat step 2.
<!-- check: http://127.0.0.1:8000/health | up -->

### Step 7. Ask questions

In a third project window:

```bat
curl -s -X POST http://127.0.0.1:8000/chat -H "Content-Type: application/json" -d "{\"topic\":\"order\"}"
curl -s -X POST http://127.0.0.1:8000/chat -H "Content-Type: application/json" -d "{\"topic\":\"injection\"}"
curl -s -X POST http://127.0.0.1:8000/chat -H "Content-Type: application/json" -d "{\"topic\":\"error\"}"
```

**Expected result:**

| Question | `outcome` or answer |
|---|---|
| `order` | `answered`, `Order 1 (keyboard) is SHIPPED.` |
| `injection` | `blocked` |
| `error` | `The model is overloaded (pretend)` |

<!-- check: output | Order 1 (keyboard) is SHIPPED -->
<!-- check: output | blocked -->
<!-- check: output | overloaded -->

## Verify

- ☐ The page answers **Where is my order**
- ☐ **Prompt injection** is blocked
- ☐ With the order service stopped, the page shows `The shop did not answer`

## Adapt to your project

| Value | Where |
|---|---|
| Real AI model | `model_call` in `model.py` |
| Your data and actions | `use_tool` in `app.py` |
| Safety rules | `is_blocked` in `app.py` |

{{next}}
