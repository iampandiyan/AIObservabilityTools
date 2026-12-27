# AI Observability: a code-first course for beginners

You build a small shop with an AI assistant, then connect it to **Prometheus** (numbers), **Tempo** (traces) and **Grafana** (screens). You type the code and run it yourself.

## 1. Rules of this course

- **You do it.** The lesson gives instructions; you create the files and run the commands.
- **No Docker, no paid key.** The AI model is pretend. The data is dummy. The measurements are real.
- **Windows only.**
- **No mystery files.** Every script is explained.

## 2. Folders

```text
Code\demo\               the finished app (lesson 01 runs it)
Code\reference\lesson-NN working code at the END of lesson NN
Tutorial\                the lessons: README.md, index.html, images
C:\obs-handson           YOUR folder. You create it in lesson 02.
```

## 3. Roles used in the lessons

| Role | Owns |
|---|---|
| Course Architect | The whole picture |
| Java Engineer | The order service |
| Python AI Engineer | The assistant |
| Observability Engineer | Prometheus, Tempo, Grafana and the code that links them |
| DevOps | Running, stopping and scripts |

## 4. Roadmap

| Part | Lesson | You end with | Status |
|---|---|---|---|
| 0 Start | 00 Set up by hand | Tools installed | coming |
| | [01 The demo app](part0-start/01-the-demo-app/index.html) | You understand the whole | ready |
| 1 Build | [02 Order service (Java)](part1-build-the-app/02-order-service/index.html) | It answers on 8081 | ready |
| | 03 AI assistant (Python), 04 Queue and worker | The app without monitoring | coming |
| 2 Metrics | 05 Prometheus, 06 Java, 07 Python, 08 PromQL | Your own numbers | coming |
| 3 Traces | 09 Tempo, 10 Java, 11 Python, 12 Queue, 13 TraceQL | Your own traces | coming |
| 4 Use it | 14 Dashboards, 15 Alerts, 16 Fault finding, 17 Production, 18 Your project | It works on your project | coming |

## 5. How a lesson works

1. Read sections 1 to 3: what and why, with diagrams.
2. Section 4 prepares your folder and lists the files: **copy**, **new** or **change**.
3. Section 5: each step says **Do**, shows the **whole file**, then **Why**, **Run**, **Check** and **Stuck?**
4. If something does not match, compare your file with the reference:

```powershell
fc.exe order-service\pom.xml "$REF\order-service\pom.xml"
```

`FC: no differences encountered` means they are the same.
