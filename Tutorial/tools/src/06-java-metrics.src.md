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

{{change:06:order-service/pom.xml}}

| Library | Purpose |
|---|---|
| `actuator` | Adds management addresses such as `/actuator/health` |
| `micrometer-registry-prometheus` | Writes metrics in the Prometheus format |

```bat
notepad order-service\src\main\resources\application.properties
```

{{change:06:order-service/src/main/resources/application.properties}}

### Step 2. Define your own metrics

```bat
notepad order-service\src\main\java\demo\shop\ShopMetrics.java
```

{{file:lesson-06:order-service/src/main/java/demo/shop/ShopMetrics.java}}

A label must have few possible values, such as `success` or `failed`. Never use an order number or a customer name.

### Step 3. Record the metrics

```bat
notepad order-service\src\main\java\demo\shop\ShopController.java
```

{{change:06:order-service/src/main/java/demo/shop/ShopController.java}}

```bat
notepad order-service\src\main\java\demo\shop\ReviewQueue.java
```

{{change:06:order-service/src/main/java/demo/shop/ReviewQueue.java}}

### Step 4. Add the target

```bat
notepad config\prometheus.yml
```

{{change:06:config/prometheus.yml}}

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

{{next}}
