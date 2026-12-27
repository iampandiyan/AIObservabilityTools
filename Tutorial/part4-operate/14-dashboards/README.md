# 14. Build dashboards

**Objective:** create one panel by hand, then load six complete dashboards from files.

![Support assistant dashboard](images/09-support.png)

## Prerequisites

| Item | Requirement |
|---|---|
| Lesson 13 | All programs and traffic running |

## Steps

### Step 1. Create a panel

In Grafana: **Dashboards > New > New dashboard > Add visualization > Prometheus**. Switch the query to **Code** and enter:

```text
sum by (topic) (rate(assistant_questions_total[1m]))
```

Set the title to `Questions per second`, then **Save dashboard** with the name `My first dashboard`.

**Expected result:** one line for each topic.

![Editing a panel](images/09-edit.png)

### Step 2. Load dashboards from files

```bat
mkdir config\grafana\dashboards
copy "%COURSE%\reference\lesson-14\config\grafana\dashboards\*.json" config\grafana\dashboards\
notepad config\grafana\provisioning\dashboards\dashboards.yml
```

**File:** `config/grafana/provisioning/dashboards/dashboards.yml`
```yaml
# Loads every dashboard file from config/grafana/dashboards.
apiVersion: 1
providers:
  - name: sample
    folder: Sample shop
    type: file
    allowUiUpdates: true
    options:
      path: config/grafana/dashboards
```

**Expected result:** `6 file(s) copied.`

### Step 3. Restart Grafana

In the Grafana window, press **Ctrl+C**, then:

<!-- stop: grafana -->
```bat
set "GF_PATHS_DATA=%CD%\data\grafana"
set "GF_PATHS_LOGS=%CD%\data\grafana\logs"
set "GF_PATHS_PROVISIONING=%CD%\config\grafana\provisioning"
%TOOLS%\grafana\bin\grafana.exe server --homepath %TOOLS%\grafana --config config\grafana\grafana.ini
```

**Expected result:** **Dashboards > Sample shop** lists six dashboards.
<!-- check: http://127.0.0.1:3000/api/search?type=dash-db | Support assistant -->
<!-- check: http://127.0.0.1:3000/api/search?type=dash-db | Database and queue -->

| Dashboard | Shows |
|---|---|
| Support assistant | Questions, errors, answer time, tools |
| AI calls and cost | Model calls, tokens, cost |
| AI pipeline: review checks | Queue worker |
| Checkout and events | Orders, payment failures, refunds |
| Services | Programs up, memory, requests |
| Database and queue | Connections, queue size |

To see the query of a panel: open its menu, then **Edit**.

## Verify

- ☐ Each dashboard shows data
- ☐ You opened one panel and read its query

## Adapt to your project

| Value | Change to |
|---|---|
| Panel queries | Your metric names |
| First row | The 3 or 4 numbers your team checks first |

**Next:** [15. Create alerts](../15-alerts/index.html)
