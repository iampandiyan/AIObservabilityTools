# 18. Apply to your project

**Objective:** add monitoring to your own program, one step at a time.

## Prerequisites

| Item | Requirement |
|---|---|
| Lessons 05 to 17 | Completed |
| Permission | From the owner of the system you change |

## Steps

### Step 1. Choose what to measure

| Question | Your answer |
|---|---|
| What do users do most? | |
| What costs money? | |
| What fails or is slow? | |

### Step 2. Add metrics

| Program | Action | Lesson |
|---|---|---|
| Java (Spring Boot) | `actuator` and `micrometer-registry-prometheus` | 06 |
| Python | `prometheus_client` and a `/metrics` address | 07 |
| Database or server software | Use its Prometheus exporter | |

### Step 3. Collect

Add one `job_name` per program to `prometheus.yml`. Check `up`.

### Step 4. Add traces

| Program | Action | Lesson |
|---|---|---|
| Java | `spring-boot-starter-opentelemetry` | 10 |
| Python | OpenTelemetry instrumentation | 11 |
| Queues | Pass the trace ID in message headers | 12 |

### Step 5. Show and alert

1. One dashboard with requests, errors and response time.
2. One alert for "program down".
3. One alert for errors.

## Verify

- ☐ `up` is `1` for your program
- ☐ One real request is visible as a trace
- ☐ One alert has been tested by causing the fault

## Adapt to your project

| Start with | Add later |
|---|---|
| Metrics of one program | Traces, business counters, more programs |

**Next:** [A. Scripts](../../appendix/a-scripts/index.html)
