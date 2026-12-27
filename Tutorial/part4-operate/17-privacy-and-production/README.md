# 17. Privacy and production settings

**Objective:** know what to change before using this on a real system.

## Prerequisites

| Item | Requirement |
|---|---|
| Lesson 16 | Completed |

## Steps

### Step 1. Check for private data

| Place | Rule |
|---|---|
| Metric labels | No names, emails, order numbers or question text |
| Span properties | No passwords, keys or personal data |
| AI text | Keep `CAPTURE_TEXT` off unless you have permission |
| Addresses | Avoid personal data in the URL |

### Step 2. Keep only part of the traces

Press **Ctrl+C** in the order window, then start with 10 percent sampling:

<!-- stop: order -->
```bat
java -jar order-service\target\order-service.jar --management.tracing.sampling.probability=0.1
```

<!-- check: http://127.0.0.1:8081/wallet | 2400 -->

In the assistant window, press **Ctrl+C**, then:

<!-- stop: assistant -->
```bat
set "TRACING_SAMPLING=0.1"
.venv\Scripts\python.exe assistant\app.py
```

<!-- check: http://127.0.0.1:8000/health | up -->

**Expected result:** about 1 of 10 new requests appears in Tempo. Metrics still count every request.

### Step 3. Set how long data is kept

| Data | Setting | This course |
|---|---|---|
| Metrics | `--storage.tsdb.retention.time` | 7 days |
| Traces | `block_retention` in `tempo.yaml` | 24 hours |

### Step 4. Protect the tools

| Item | Laptop (this course) | Server |
|---|---|---|
| Listen address | `127.0.0.1` | Private network only |
| Grafana password | `admin` | Change it: **Profile > Change password** |
| Prometheus `--web.enable-lifecycle` | On | Off, unless protected |
| Transport | HTTP | HTTPS |
| Management addresses | Open | Not reachable from the internet |

## Verify

- ☐ You checked your spans for private data
- ☐ You can say how long each kind of data is kept

## Adapt to your project

| Question | Answer for your project |
|---|---|
| Who may see traces? | |
| How long must data be kept? | |
| What sampling is affordable? | |

**Next:** [18. Apply to your project](../18-your-project/index.html)
