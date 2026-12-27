# 04. Add a queue and a worker

**Objective:** a customer review is put on a queue, and a background worker sends it to the assistant for checking.

```text
Shop page -> POST /reviews -> queue -> worker -> POST /ai/review-check
```

## Prerequisites

| Item | Requirement |
|---|---|
| Lesson 03 | Completed |

A real project uses a queue server such as RabbitMQ or Kafka. This lesson keeps the queue inside the Java program.

## Files

| Step | File | Action |
|---|---|---|
| 1 | `ReviewQueue.java` | Create |
| 2 | `ShopController.java` | Change |
| 3 | `app.py` | Change |

## Steps

### Step 1. Create the queue and worker

Press **Ctrl+C** in the order window. In a project window:

<!-- stop: order -->
<!-- stop: assistant -->
```bat
notepad order-service\src\main\java\demo\shop\ReviewQueue.java
```

{{file:lesson-04:order-service/src/main/java/demo/shop/ReviewQueue.java}}

| Code | Purpose |
|---|---|
| `BlockingQueue` | The queue |
| `publish` | Adds a message. Returns at once |
| `work`, `handle` | One thread takes messages one by one |
| `Thread.sleep(700)` | Makes the worker slow, so the queue can grow |

### Step 2. Add the review address

```bat
notepad order-service\src\main\java\demo\shop\ShopController.java
```

{{change:04:order-service/src/main/java/demo/shop/ShopController.java}}

### Step 3. Add the review check

```bat
notepad assistant\app.py
```

{{change:04:assistant/app.py}}

### Step 4. Build and start

In the order window:

```bat
mvnw.cmd -q -f order-service\pom.xml -DskipTests package
java -jar order-service\target\order-service.jar
```

**Expected result:** `Started OrderServiceApplication`.
**If it fails:** `Unable to rename` during the build: the service is still running. Press **Ctrl+C** and build again.

In the assistant window, press **Ctrl+C**, then:

```bat
.venv\Scripts\python.exe assistant\app.py
```

<!-- check: http://127.0.0.1:8081/wallet | 2400 -->
<!-- check: http://127.0.0.1:8000/health | up -->

### Step 5. Send a review

In a third project window:

```bat
curl -s -X POST "http://127.0.0.1:8081/reviews?text=Nice"
```

**Expected result:** `{"status":"queued"}`, and `Review checked` in the order window within 2 seconds.
<!-- check: output | queued -->

## Verify

- ☐ The review returns `queued`
- ☐ The order window shows `Review checked`
- ☐ With the assistant stopped, the order window shows `Review check failed`

## Adapt to your project

| This lesson | Your project |
|---|---|
| `BlockingQueue` | RabbitMQ, Kafka or a database table |
| `handle` | Your background work |

{{next}}
