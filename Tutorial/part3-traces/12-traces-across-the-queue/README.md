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

New or changed lines:

```text
import io.micrometer.tracing.Span;
import io.micrometer.tracing.Tracer;
import io.micrometer.tracing.propagation.Propagator;
 * The important part: the trace ID travels inside the message headers.
    private final Tracer tracer;
    private final Propagator propagator;
    ReviewQueue(Tracer tracer, Propagator propagator, ShopMetrics metrics, MeterRegistry registry,
        this.tracer = tracer;
        this.propagator = propagator;
        Span span = tracer.nextSpan().name("publish review").start();
        try (Tracer.SpanInScope scope = tracer.withSpan(span)) {
            // Write the trace ID into the message (a header called "traceparent")
            propagator.inject(span.context(), headers, Map::put);
            queue.add(new Message(text, headers));
        } finally {
            span.end();
        }
        // Read the trace ID back, so this work joins the same trace
        Span span = propagator.extract(message.headers(), Map::get).name("check review").start();
        try (Tracer.SpanInScope scope = tracer.withSpan(span)) {
            span.error(e);
        } finally {
            span.end();
```

Replace the whole content of the file:

**File:** `order-service/src/main/java/demo/shop/ReviewQueue.java`
```java
package demo.shop;

import java.util.HashMap;
import java.util.Map;
import java.util.concurrent.BlockingQueue;
import java.util.concurrent.LinkedBlockingQueue;

import io.micrometer.core.instrument.Gauge;
import io.micrometer.core.instrument.MeterRegistry;
import io.micrometer.tracing.Span;
import io.micrometer.tracing.Tracer;
import io.micrometer.tracing.propagation.Propagator;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.stereotype.Component;
import org.springframework.web.client.RestClient;

/**
 * A small queue in memory, in place of RabbitMQ or Kafka.
 * The important part: the trace ID travels inside the message headers.
 */
@Component
public class ReviewQueue {

    record Message(String text, Map<String, String> headers) {}

    private static final Logger log = LoggerFactory.getLogger(ReviewQueue.class);

    private final BlockingQueue<Message> queue = new LinkedBlockingQueue<>();
    private final Tracer tracer;
    private final Propagator propagator;
    private final ShopMetrics metrics;
    private final RestClient assistant;

    ReviewQueue(Tracer tracer, Propagator propagator, ShopMetrics metrics, MeterRegistry registry,
                RestClient.Builder http, @Value("${assistant.url:http://127.0.0.1:8000}") String assistantUrl) {
        this.tracer = tracer;
        this.propagator = propagator;
        this.metrics = metrics;
        this.assistant = http.baseUrl(assistantUrl).build(); // this builder also passes the trace on
        Gauge.builder("shop.queue.size", queue, BlockingQueue::size).register(registry);
        Thread.ofPlatform().daemon().name("review-worker").start(this::work);
    }

    void publish(String text) {
        Map<String, String> headers = new HashMap<>();
        Span span = tracer.nextSpan().name("publish review").start();
        try (Tracer.SpanInScope scope = tracer.withSpan(span)) {
            // Write the trace ID into the message (a header called "traceparent")
            propagator.inject(span.context(), headers, Map::put);
            queue.add(new Message(text, headers));
        } finally {
            span.end();
        }
    }

    private void work() {
        while (true) {
            try {
                handle(queue.take());
                Thread.sleep(700); // a slow worker, so you can see the queue grow
            } catch (InterruptedException e) {
                return;
            }
        }
    }

    private void handle(Message message) {
        // Read the trace ID back, so this work joins the same trace
        Span span = propagator.extract(message.headers(), Map::get).name("check review").start();
        try (Tracer.SpanInScope scope = tracer.withSpan(span)) {
            assistant.post().uri("/ai/review-check").body(Map.of("text", message.text())).retrieve().toBodilessEntity();
            metrics.message("checked");
            log.info("Review checked");
        } catch (RuntimeException e) {
            span.error(e);
            metrics.message("failed");
            log.warn("Review check failed: {}", e.getMessage());
        } finally {
            span.end();
        }
    }
}
```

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

**Next:** [13. Search traces with TraceQL](../13-traceql/index.html)
