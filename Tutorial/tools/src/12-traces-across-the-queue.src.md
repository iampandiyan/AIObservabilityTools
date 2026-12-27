# 12. Trace across the queue

**Objective:** the review request and the later background check appear in one trace.

![One review as a trace](images/06-review.png)

## Prerequisites

| Item | Requirement |
|---|---|
| Lesson 11 | Completed |

A web call carries the trace ID in a header automatically. A queue message does not. Your code writes it into the message and reads it back.

## Steps

### Step 1. Carry the trace ID in the message

Press **Ctrl+C** in the order window.

<!-- stop: order -->
```bat
notepad order-service\src\main\java\demo\shop\ReviewQueue.java
```

{{change:12:order-service/src/main/java/demo/shop/ReviewQueue.java}}

| Code | Purpose |
|---|---|
| `propagator.inject` | Writes the trace ID into the message headers |
| `propagator.extract` | Reads it and continues the trace |

### Step 2. Build, start and send a review

In the order window:

```bat
mvnw.cmd -q -f order-service\pom.xml -DskipTests package
java -jar order-service\target\order-service.jar
```

<!-- check: http://127.0.0.1:8081/wallet | 2400 -->

In a third project window:

```bat
curl -s -X POST "http://127.0.0.1:8081/reviews?text=Nice"
```

### Step 3. View the trace

```text
{ name = "check review" }
```

**Expected result:** one trace with `publish review`, `check review` and `POST /ai/review-check`.
<!-- check: http://127.0.0.1:3200/api/search?q=%7Bname%3D%22check%20review%22%7D | order-service -->

## Verify

- ☐ The trace contains spans from both programs

## Adapt to your project

| This lesson | Your project |
|---|---|
| `message.headers()` | Kafka record headers or RabbitMQ message headers |

Many libraries for Kafka and RabbitMQ do this for you. Check the trace before writing code.

{{next}}
