# 10. Add traces to Java

**Objective:** each request to the order service appears in Tempo, with a separate step for payment.

## Prerequisites

| Item | Requirement |
|---|---|
| Lesson 09 | Tempo and Grafana running |

## Files

| Step | File | Action |
|---|---|---|
| 1 | `pom.xml`, `application.properties` | Change |
| 2 | `TracingFilter.java` | Create |
| 3 | `ShopController.java` | Change |

## Steps

### Step 1. Add the library and settings

Press **Ctrl+C** in the order window.

<!-- stop: order -->
```bat
notepad order-service\pom.xml
```

New or changed lines:

```text
    <!-- Traces: create spans and send them with OpenTelemetry -->
    <dependency><groupId>org.springframework.boot</groupId><artifactId>spring-boot-starter-opentelemetry</artifactId></dependency>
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

    <!-- Traces: create spans and send them with OpenTelemetry -->
    <dependency><groupId>org.springframework.boot</groupId><artifactId>spring-boot-starter-opentelemetry</artifactId></dependency>
  </dependencies>
  <build>
    <finalName>order-service</finalName>
    <plugins>
      <plugin><groupId>org.springframework.boot</groupId><artifactId>spring-boot-maven-plugin</artifactId></plugin>
    </plugins>
  </build>
</project>
```

This one library adds spans for web requests and sends them to Tempo.

```bat
notepad order-service\src\main\resources\application.properties
```

New or changed lines:

```text
# Traces: send to Tempo. 1.0 means keep every trace (fine on a laptop)
management.tracing.sampling.probability=1.0
management.opentelemetry.tracing.export.otlp.endpoint=http://127.0.0.1:4318/v1/traces
# Tempo takes traces only, so do not push metrics there
management.otlp.metrics.export.enabled=false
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

# Traces: send to Tempo. 1.0 means keep every trace (fine on a laptop)
management.tracing.sampling.probability=1.0
management.opentelemetry.tracing.export.otlp.endpoint=http://127.0.0.1:4318/v1/traces
# Tempo takes traces only, so do not push metrics there
management.otlp.metrics.export.enabled=false
```

### Step 2. Remove noise

```bat
notepad order-service\src\main\java\demo\shop\TracingFilter.java
```

**File:** `order-service/src/main/java/demo/shop/TracingFilter.java`
```java
package demo.shop;

import io.micrometer.observation.ObservationPredicate;
import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Configuration;
import org.springframework.http.server.observation.ServerRequestObservationContext;

/** Leaves out the noise: Prometheus and health checks would fill Tempo with useless traces. */
@Configuration
class TracingFilter {

    @Bean
    ObservationPredicate noActuatorTraces() {
        return (name, context) -> !(context instanceof ServerRequestObservationContext web
                && web.getCarrier().getRequestURI().startsWith("/actuator"));
    }
}
```

Without this file, every Prometheus scrape creates a trace.

### Step 3. Add your own span

```bat
notepad order-service\src\main\java\demo\shop\ShopController.java
```

New or changed lines:

```text
import io.micrometer.observation.Observation;
import io.micrometer.observation.ObservationRegistry;
    private final ObservationRegistry observations;
    ShopController(JdbcTemplate db, ShopMetrics metrics, ReviewQueue reviews, ObservationRegistry observations) {
        this.observations = observations;
        // Our own span: "payment" shows up as one bar in the trace
        Observation.createNotStarted("payment", observations)
                .lowCardinalityKeyValue("method", "pretend-bank")
                .observe(() -> metrics.paymentTimer().record(() -> pay(fail)));
```

Replace the whole content of the file:

**File:** `order-service/src/main/java/demo/shop/ShopController.java`
```java
package demo.shop;

import java.util.List;
import java.util.Map;
import java.util.concurrent.ThreadLocalRandom;

import io.micrometer.observation.Observation;
import io.micrometer.observation.ObservationRegistry;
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
    private final ObservationRegistry observations;

    ShopController(JdbcTemplate db, ShopMetrics metrics, ReviewQueue reviews, ObservationRegistry observations) {
        this.db = db;
        this.metrics = metrics;
        this.reviews = reviews;
        this.observations = observations;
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
        // Our own span: "payment" shows up as one bar in the trace
        Observation.createNotStarted("payment", observations)
                .lowCardinalityKeyValue("method", "pretend-bank")
                .observe(() -> metrics.paymentTimer().record(() -> pay(fail)));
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

### Step 4. Build, start and order

In the order window:

```bat
mvnw.cmd -q -f order-service\pom.xml -DskipTests package
java -jar order-service\target\order-service.jar
```

<!-- check: http://127.0.0.1:8081/wallet | 2400 -->

In a third project window:

```bat
curl -s -X POST "http://127.0.0.1:8081/checkout?item=keyboard"
```

### Step 5. View the trace

In Grafana, **Explore > Tempo > TraceQL**:

```text
{ resource.service.name = "order-service" }
```

Click the trace ID.

**Expected result:** a `http post /checkout` span with a `payment` span inside it.
<!-- check: http://127.0.0.1:3200/api/search?q=%7Bname%3D%22payment%22%7D | order-service -->

## Verify

- ☐ The `payment` span takes most of the time
- ☐ No traces for `/actuator/prometheus`

## Adapt to your project

| Value | Change to |
|---|---|
| `payment` span | A slow or important step in your code |
| `sampling.probability` | Lower than 1.0 when traffic is high |

**Next:** [11. Add traces to Python](../11-python-traces/index.html)
