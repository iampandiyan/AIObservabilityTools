# Appendix A. Scripts

The scripts run the same commands as lesson 01. All are in `Code\demo`.

| File | Runs | Purpose |
|---|---|---|
| `setup.bat` | `scripts\setup.ps1` | Downloads the tools and builds the application |
| `start.bat` | `scripts\start.ps1` | Starts the programs |
| `stop.bat` | `scripts\stop.ps1` | Stops the programs |
| `check.bat` | `scripts\check.ps1` | Shows the state of each program |
| `traffic.bat` | `scripts\traffic.py` | Sends sample requests |

## Batch file syntax

**File:** `start.bat`
```bat
@echo off
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0scripts\start.ps1" %*
if "%~1"=="" pause
```

| Part | Meaning |
|---|---|
| `@echo off` | Do not print the commands |
| `-ExecutionPolicy Bypass` | Allow this script to run, this time only |
| `%~dp0` | The folder that contains the `.bat` file |
| `%*` | Pass on the words typed after the file name |
| `if "%~1"=="" pause` | Keep the window open after a double-click |

## setup.bat

**File:** `setup.bat`
```bat
@echo off
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0scripts\setup.ps1"
pause
```

`setup.ps1` does the following. The commands are the same actions typed in Command Prompt from `Code\demo`.

| # | Action |
|---|---|
| 1 | Downloads each tool listed in `scripts\versions.ps1` |
| 2 | Compares the checksum of each download |
| 3 | Unzips it into `tools\` |
| 4 | Creates the Python environment `.venv` |
| 5 | Installs the Python packages |
| 6 | Builds the Java service |

Actions 4 to 6:

```bat
set "UV_PYTHON_INSTALL_DIR=%CD%\tools\python"
tools\uv\uv.exe venv --python 3.13.18 --managed-python .venv
tools\uv\uv.exe pip install -p .venv\Scripts\python.exe -r sample\assistant\requirements.txt
set "JAVA_HOME=%CD%\tools\jdk"
tools\maven\bin\mvn.cmd -q -f sample\order-service\pom.xml package
```

## start.bat

`scripts\start.ps1` runs the commands of lesson 01, steps 3 to 9, without opening windows. For each program it:

1. Saves the process number in `.run\`.
2. Writes the output to `logs\`.
3. Waits until the program's address answers.

To start one program only:

```bat
start.bat grafana
```

## stop.bat

Stops the processes recorded in `.run\`. Programs started by hand are not recorded: stop them with **Ctrl+C**.

To stop one program only:

```bat
stop.bat grafana
```

## check.bat

Prints `OK` or `NOT OK` for each program. By hand, for one program:

```bat
curl http://127.0.0.1:9090/-/ready
```

## traffic.bat

**File:** `traffic.bat`
```bat
@echo off
"%~dp0.venv\Scripts\python.exe" "%~dp0scripts\traffic.py" %*
```

Runs for 180 seconds. To run for 10 minutes:

```bat
traffic.bat 600
```
