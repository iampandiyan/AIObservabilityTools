# 16. Find faults

**Objective:** use metrics and traces to find the cause of three faults.

## Prerequisites

| Item | Requirement |
|---|---|
| Lesson 15 | All programs running |

Work in this order: **alert or dashboard** (what is wrong) > **trace** (where) > **program window** (why).

## Steps

### Step 1. Fault: questions about orders fail

Press **Ctrl+C** in the order window, then ask:

<!-- stop: order -->
```bat
curl -s -X POST http://127.0.0.1:8000/chat -H "Content-Type: application/json" -d "{\"topic\":\"order\"}"
```

**Expected result:** `The shop did not answer. Is order-service running?`
<!-- check: output | did not answer -->

| Look at | Finding |
|---|---|
| Prometheus: `up` | `order-service` is `0` |
| Tempo: `{ status = error }` | The `execute_tool get_order` span failed |

**Fix:** start the service in the order window.

```bat
java -jar order-service\target\order-service.jar
```

<!-- check: http://127.0.0.1:8081/wallet | 2400 -->

### Step 2. Fault: reviews are processed late

```bat
for /l %i in (1,1,60) do @curl -s -o NUL -X POST "http://127.0.0.1:8081/reviews?text=Nice"
```

| Look at | Finding |
|---|---|
| Prometheus: `shop_queue_size` | Rises, then falls slowly |
| Dashboard **Database and queue** | The same as a graph |

<!-- check: http://127.0.0.1:9090/api/v1/query?query=max_over_time(shop_queue_size%5B1m%5D) | value -->

**Cause:** reviews arrive faster than one worker can check them.

### Step 3. Fault: some answers are slow

```bat
curl -s -X POST http://127.0.0.1:8000/chat -H "Content-Type: application/json" -d "{\"topic\":\"slow\"}"
```

| Look at | Finding |
|---|---|
| Tempo: `{ duration > 3s }` | The second `chat demo-mini` span takes about 4 seconds |

**Cause:** the model call, not the database or the order service.
<!-- check: http://127.0.0.1:3200/api/search?q=%7Bduration%3E3s%7D | assistant -->

## Verify

- ☐ For each fault you named the cause before reading it here
- ☐ All programs are running again

## Adapt to your project

Write this table for your own system:

| Alert | First query | Likely causes |
|---|---|---|
| | | |

**Next:** [17. Privacy and production settings](../17-privacy-and-production/index.html)
