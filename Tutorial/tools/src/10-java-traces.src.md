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

{{change:10:order-service/pom.xml}}

This one library adds spans for web requests and sends them to Tempo.

```bat
notepad order-service\src\main\resources\application.properties
```

{{change:10:order-service/src/main/resources/application.properties}}

### Step 2. Remove noise

```bat
notepad order-service\src\main\java\demo\shop\TracingFilter.java
```

{{file:lesson-10:order-service/src/main/java/demo/shop/TracingFilter.java}}

Without this file, every Prometheus scrape creates a trace.

### Step 3. Add your own span

```bat
notepad order-service\src\main\java\demo\shop\ShopController.java
```

{{change:10:order-service/src/main/java/demo/shop/ShopController.java}}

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

{{next}}
