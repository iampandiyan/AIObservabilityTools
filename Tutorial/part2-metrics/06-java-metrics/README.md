# 06. Add metrics to Java

**Objective:** the order service publishes web, memory and database metrics, and your own counters for orders and payments.

## Prerequisites

| Item | Requirement |
|---|---|
| Lesson 05 | Prometheus running |

## Files

| Step | File | Action |
|---|---|---|
| 1 | `pom.xml`, `application.properties` | Change |
| 2 | `ShopMetrics.java` | Create |
| 3 | `ShopController.java`, `ReviewQueue.java` | Change |
| 4 | `prometheus.yml` | Change |

## Steps

### Step 1. Add the libraries and settings

Press **Ctrl+C** in the order window.

<!-- stop: order -->
```bat
notepad order-service\pom.xml
```

New or changed lines:

```text
    <!-- Metrics: the /actuator/prometheus page -->
    <dependency><groupId>org.springframework.boot</groupId><artifactId>spring-boot-starter-actuator</artifactId></dependency>
    <dependency><groupId>io.micrometer</groupId><artifactId>micrometer-registry-prometheus</artifactId></dependency>
```

Replace the whole content of the file:

**File:** `order-service/pom.xml`
```xml
<?xml version="1.0" encoding="UTF-8"?>
<project xmlns="http://maven.apache.org/POM/4.0.0">
  <modelVersion>4.0.0</modelVersion>
  <parent>
    <groupId>org.springframework.boot</groupId>
    <artifactId>spring-boot-starter-parent</artifactId>
    <version>4.1.2</version>
  </parent>
  <groupId>demo</groupId>
  <artifactId>order-service</artifactId>
  <version>1.0.0</version>
  <properties><java.version>21</java.version></properties>
  <dependencies>
    <dependency><groupId>org.springframework.boot</groupId><artifactId>spring-boot-starter-webmvc</artifactId></dependency>
    <dependency><groupId>org.springframework.boot</groupId><artifactId>spring-boot-starter-restclient</artifactId></dependency>
    <dependency><groupId>org.springframework.boot</groupId><artifactId>spring-boot-starter-jdbc</artifactId></dependency>
    <dependency><groupId>com.h2database</groupId><artifactId>h2</artifactId><scope>runtime</scope></dependency>

    <!-- Metrics: the /actuator/prometheus page -->
    <dependency><groupId>org.springframework.boot</groupId><artifactId>spring-boot-starter-actuator</artifactId></dependency>
    <dependency><groupId>io.micrometer</groupId><artifactId>micrometer-registry-prometheus</artifactId></dependency>
  </dependencies>
  <build>
    <finalName>order-service</finalName>
    <plugins>
      <plugin><groupId>org.springframework.boot</groupId><artifactId>spring-boot-maven-plugin</artifactId></plugin>
    </plugins>
  </build>
</project>
```

| Library | Purpose |
|---|---|
| `actuator` | Adds management addresses such as `/actuator/health` |
| `micrometer-registry-prometheus` | Writes metrics in the Prometheus format |

```bat
notepad order-service\src\main\resources\application.properties
```

New or changed lines:

```text
# Metrics: open the Prometheus page
management.endpoints.web.exposure.include=health,prometheus
management.metrics.tags.application=order-service
# Also count request times in buckets, so Prometheus can work out "p95"
management.metrics.distribution.percentiles-histogram.http.server.requests=true
```

Replace the whole content of the file:

**File:** `order-service/src/main/resources/application.properties`
```properties
spring.application.name=order-service
server.port=8081
server.address=127.0.0.1

# Database inside the program. It starts empty each time.
spring.datasource.url=jdbc:h2:mem:shop

# Metrics: open the Prometheus page
management.endpoints.web.exposure.include=health,prometheus
management.metrics.tags.application=order-service
# Also count request times in buckets, so Prometheus can work out "p95"
management.metrics.distribution.percentiles-histogram.http.server.requests=true
```

### Step 2. Define your own metrics

```bat
notepad order-service\src\main\java\demo\shop\ShopMetrics.java
```

**File:** `order-service/src/main/java/demo/shop/ShopMetrics.java`
```java
package demo.shop;

import io.micrometer.core.instrument.MeterRegistry;
import io.micrometer.core.instrument.Timer;
import org.springframework.stereotype.Component;

/** Our own numbers. Spring already counts web requests, memory and database connections. */
@Component
public class ShopMetrics {

    private final MeterRegistry registry;

    ShopMetrics(MeterRegistry registry) {
        this.registry = registry;
    }

    /** Shows as shop_checkouts_total{result="..."} */
    void checkout(String result) {
        registry.counter("shop.checkouts", "result", result).increment();
    }

    void refund() {
        registry.counter("shop.refunds").increment();
    }

    /** Shows as shop_payment_seconds_count, _sum and _bucket */
    Timer paymentTimer() {
        return Timer.builder("shop.payment").publishPercentileHistogram().register(registry);
    }

    /** Shows as shop_messages_total{outcome="..."} */
    void message(String outcome) {
        registry.counter("shop.messages", "outcome", outcome).increment();
    }
}
```

A label must have few possible values, such as `success` or `failed`. Never use an order number or a customer name.

### Step 3. Record the metrics

```bat
notepad order-service\src\main\java\demo\shop\ShopController.java
```

New or changed lines:

```text
    private final ShopMetrics metrics;
    ShopController(JdbcTemplate db, ShopMetrics metrics, ReviewQueue reviews) {
        this.metrics = metrics;
        metrics.refund();
            metrics.checkout("out_of_stock");
        metrics.paymentTimer().record(() -> pay(fail));
        metrics.checkout("success");
            metrics.checkout("payment_failed");
```

Replace the whole content of the file:

**File:** `order-service/src/main/java/demo/shop/ShopController.java`
```java
package demo.shop;

import java.util.List;
import java.util.Map;
import java.util.concurrent.ThreadLocalRandom;

import org.springframework.http.HttpStatus;
import org.springframework.jdbc.core.JdbcTemplate;
import org.springframework.web.bind.annotation.CrossOrigin;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PathVariable;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestParam;
import org.springframework.web.bind.annotation.RestController;
import org.springframework.web.server.ResponseStatusException;

/** The shop's addresses. All data is dummy data. */
@RestController
@CrossOrigin(origins = "http://127.0.0.1:8000")
public class ShopController {

    private final JdbcTemplate db;
    private final ShopMetrics metrics;
    private final ReviewQueue reviews;

    ShopController(JdbcTemplate db, ShopMetrics metrics, ReviewQueue reviews) {
        this.db = db;
        this.metrics = metrics;
        this.reviews = reviews;
    }

    @GetMapping("/orders/{id}")
    Map<String, Object> order(@PathVariable int id) {
        List<Map<String, Object>> rows = db.queryForList("select id, item, status from orders where id = ?", id);
        if (rows.isEmpty()) {
            throw new ResponseStatusException(HttpStatus.NOT_FOUND, "No such order");
        }
        return rows.getFirst();
    }

    @GetMapping("/products")
    List<Map<String, Object>> products(@RequestParam(defaultValue = "") String q) {
        return db.queryForList("select name, price, stock from product where name like ?", "%" + q + "%");
    }

    @GetMapping("/wallet")
    Map<String, Object> wallet() {
        return Map.of("balance", 2400);
    }

    @PostMapping("/refunds")
    Map<String, Object> refund(@RequestParam int orderId) {
        db.update("update orders set status = 'REFUNDED' where id = ?", orderId);
        metrics.refund();
        return Map.of("orderId", orderId, "status", "REFUNDED");
    }

    /** item=webcam is out of stock. fail=true makes the pretend bank say no. */
    @PostMapping("/checkout")
    Map<String, Object> checkout(@RequestParam String item, @RequestParam(defaultValue = "false") boolean fail) {
        Integer stock = db.queryForObject("select stock from product where name = ?", Integer.class, item);
        if (stock == null || stock == 0) {
            metrics.checkout("out_of_stock");
            throw new ResponseStatusException(HttpStatus.CONFLICT, "Out of stock");
        }
        metrics.paymentTimer().record(() -> pay(fail));
        db.update("update product set stock = stock - 1 where name = ?", item);
        db.update("insert into orders(item, status) values (?, 'PLACED')", item);
        metrics.checkout("success");
        return Map.of("item", item, "status", "PLACED");
    }

    private void pay(boolean fail) {
        try {
            Thread.sleep(ThreadLocalRandom.current().nextInt(80, 300));
        } catch (InterruptedException e) {
            Thread.currentThread().interrupt();
        }
        if (fail) {
            metrics.checkout("payment_failed");
            throw new ResponseStatusException(HttpStatus.PAYMENT_REQUIRED, "Payment failed");
        }
    }

    /** Puts a review on the queue. A worker checks it later. */
    @PostMapping("/reviews")
    Map<String, Object> review(@RequestParam String text) {
        reviews.publish(text);
        return Map.of("status", "queued");
    }
}
```

```bat
notepad order-service\src\main\java\demo\shop\ReviewQueue.java
```

New or changed lines:

```text
import io.micrometer.core.instrument.Gauge;
import io.micrometer.core.instrument.MeterRegistry;
    private final ShopMetrics metrics;
    ReviewQueue(ShopMetrics metrics, MeterRegistry registry,
                RestClient.Builder http, @Value("${assistant.url:http://127.0.0.1:8000}") String assistantUrl) {
        this.metrics = metrics;
        Gauge.builder("shop.queue.size", queue, BlockingQueue::size).register(registry);
            metrics.message("checked");
            metrics.message("failed");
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
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.stereotype.Component;
import org.springframework.web.client.RestClient;

/**
 * A small queue in memory, in place of RabbitMQ or Kafka.
 */
@Component
public class ReviewQueue {

    record Message(String text, Map<String, String> headers) {}

    private static final Logger log = LoggerFactory.getLogger(ReviewQueue.class);

    private final BlockingQueue<Message> queue = new LinkedBlockingQueue<>();
    private final ShopMetrics metrics;
    private final RestClient assistant;

    ReviewQueue(ShopMetrics metrics, MeterRegistry registry,
                RestClient.Builder http, @Value("${assistant.url:http://127.0.0.1:8000}") String assistantUrl) {
        this.metrics = metrics;
        this.assistant = http.baseUrl(assistantUrl).build(); // this builder also passes the trace on
        Gauge.builder("shop.queue.size", queue, BlockingQueue::size).register(registry);
        Thread.ofPlatform().daemon().name("review-worker").start(this::work);
    }

    void publish(String text) {
        Map<String, String> headers = new HashMap<>();
        queue.add(new Message(text, headers));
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
        try {
            assistant.post().uri("/ai/review-check").body(Map.of("text", message.text())).retrieve().toBodilessEntity();
            metrics.message("checked");
            log.info("Review checked");
        } catch (RuntimeException e) {
            metrics.message("failed");
            log.warn("Review check failed: {}", e.getMessage());
        }
    }
}
```

### Step 4. Add the target

```bat
notepad config\prometheus.yml
```

New or changed lines:

```text
  - job_name: order-service  # Java
    metrics_path: /actuator/prometheus
    static_configs:
      - targets: ["127.0.0.1:8081"]
```

Replace the whole content of the file:

**File:** `config/prometheus.yml`
```yaml
# Prometheus keeps numbers over time. It visits each address below and reads the numbers.
global:
  scrape_interval: 5s        # how often to visit. 15s to 60s is usual in real projects

scrape_configs:
  - job_name: prometheus     # Prometheus reads its own numbers too
    static_configs:
      - targets: ["127.0.0.1:9090"]

  - job_name: practice       # the tiny program from lesson 05
    static_configs:
      - targets: ["127.0.0.1:8010"]

  - job_name: order-service  # Java
    metrics_path: /actuator/prometheus
    static_configs:
      - targets: ["127.0.0.1:8081"]
```

### Step 5. Build, start and reload

In the order window:

```bat
mvnw.cmd -q -f order-service\pom.xml -DskipTests package
java -jar order-service\target\order-service.jar
```

<!-- check: http://127.0.0.1:8081/actuator/prometheus | jvm_memory_used_bytes -->

In a third project window:

```bat
curl -X POST http://127.0.0.1:9090/-/reload
curl -s -X POST "http://127.0.0.1:8081/checkout?item=keyboard"
curl -s http://127.0.0.1:8081/actuator/prometheus | findstr shop_checkouts
```

**Expected result:** `shop_checkouts_total{application="order-service",result="success"} 1.0`
<!-- check: output | shop_checkouts_total -->
<!-- check: http://127.0.0.1:9090/api/v1/query?query=shop_checkouts_total | success -->

In <http://127.0.0.1:9090/query>, wait 10 seconds and run:

| Query | Shows |
|---|---|
| `shop_checkouts_total` | Orders by result |
| `http_server_requests_seconds_count` | Requests by address and status |
| `jvm_memory_used_bytes` | Java memory |
| `hikaricp_connections_active` | Database connections in use |

## Verify

- ☐ Target `order-service` is **UP**
- ☐ Ordering the webcam adds `result="out_of_stock"`

## Adapt to your project

| Value | Change to |
|---|---|
| `management.metrics.tags.application` | Your service name |
| `ShopMetrics` | Counters and timers for your business events |

**Next:** [07. Add metrics to Python](../07-python-metrics/index.html)
