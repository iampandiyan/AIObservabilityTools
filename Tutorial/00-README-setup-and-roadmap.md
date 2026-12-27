# AI Observability: Prometheus, Tempo and Grafana

Build a small shop application with an AI assistant, then connect it to Prometheus (metrics), Tempo (traces) and Grafana (dashboards).

## Requirements

- Windows 10 or 11, 64-bit
- Windows Command Prompt
- About 4 GB of free disk space
- Internet connection
- Basic reading of Java and Python code

The AI model is simulated and the data is sample data. No Docker and no API key are needed.

## Folders

| Folder | Content |
|---|---|
| `Code\demo` | The completed application |
| `Code\reference\lesson-NN` | The expected project at the end of lesson NN |
| `Tutorial` | The lessons |
| `C:\obs-handson` | Your project. You create it in lesson 00 |

## Lessons

| Part | Lesson | Result |
|---|---|---|
| Start | [00 Manual installation](part0-start/00-manual-installation/index.html) | Tools installed |
| | [01 Run the demo application](part0-start/01-the-demo-app/index.html) | See the finished result |
| Build | [02 Order service](part1-build-the-app/02-order-service/index.html) | Java service |
| | [03 AI assistant](part1-build-the-app/03-ai-assistant/index.html) | Python service and web page |
| | [04 Queue and worker](part1-build-the-app/04-queue-and-worker/index.html) | Background work |
| Metrics | [05 Prometheus](part2-metrics/05-prometheus/index.html) | First metrics |
| | [06 Java metrics](part2-metrics/06-java-metrics/index.html) | Order service measured |
| | [07 Python metrics](part2-metrics/07-python-metrics/index.html) | Assistant measured |
| | [08 PromQL](part2-metrics/08-promql/index.html) | Queries |
| Traces | [09 Tempo and Grafana](part3-traces/09-tempo-and-grafana/index.html) | Trace storage and viewer |
| | [10 Java traces](part3-traces/10-java-traces/index.html) | Java spans |
| | [11 Python traces](part3-traces/11-python-traces/index.html) | One trace across programs |
| | [12 Across the queue](part3-traces/12-traces-across-the-queue/index.html) | Background work in the trace |
| | [13 TraceQL](part3-traces/13-traceql/index.html) | Trace searches |
| Operate | [14 Dashboards](part4-operate/14-dashboards/index.html) | Six dashboards |
| | [15 Alerts](part4-operate/15-alerts/index.html) | Three alerts |
| | [16 Find faults](part4-operate/16-find-faults/index.html) | Fault finding |
| | [17 Privacy and production](part4-operate/17-privacy-and-production/index.html) | Safe settings |
| | [18 Your project](part4-operate/18-your-project/index.html) | Plan for your project |
| Appendix | [A. Scripts](appendix/a-scripts/index.html) | What each script does |

Lesson 01 is optional. Lessons 00 and 02 to 18 build your own project.
