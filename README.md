# AI Observability for Beginners

Learn Prometheus, Grafana and Tempo with a small shop that has an AI assistant, on your own Windows laptop.
No Docker, no paid AI key, no administrator rights. The data is dummy; the measurements are real.

1. Put this folder on a short path, such as `C:\ai-observability`.
2. Double-click `setup.bat` (the first time needs internet and downloads the tools).
3. Double-click `start.bat`.
4. Open `docs\index.html` and follow the chapters.

| File | Does |
|---|---|
| `start.bat`, `stop.bat`, `check.bat` | Start, stop, and show OK or NOT OK. Add a name for one program: `stop.bat grafana` |
| `traffic.bat` | Presses the shop's buttons for you |

| Address | What |
|---|---|
| http://127.0.0.1:8000 | The sample shop |
| http://127.0.0.1:3000 | Grafana (`admin` / `admin`) |
| http://127.0.0.1:9090 | Prometheus |

The settings are for a laptop only. Read chapter 12 before using them anywhere else.

## For maintainers
Chapter sources are in `docs/src`; run `python scripts/build_pages.py` after editing (chapter 3 is edited directly).
Dashboards come from `scripts/make_dashboards.py`; screenshots from `scripts/shots.py`.
