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

{{file:demo:start.bat}}

| Part | Meaning |
|---|---|
| `@echo off` | Do not print the commands |
| `-ExecutionPolicy Bypass` | Allow this script to run, this time only |
| `%~dp0` | The folder that contains the `.bat` file |
| `%*` | Pass on the words typed after the file name |
| `if "%~1"=="" pause` | Keep the window open after a double-click |

## setup.bat

{{file:demo:setup.bat}}

`setup.ps1` does the following.

| # | Action |
|---|---|
| 1 | Downloads each tool listed in `scripts\versions.ps1` |
| 2 | Compares the checksum of each download |
| 3 | Unzips it into `tools\` |
| 4 | Creates the Python environment `.venv` |
| 5 | Installs the Python packages |
| 6 | Builds the Java service |

{{lines:demo:scripts/setup.ps1|& $uv venv|& $uv venv}}
{{lines:demo:scripts/setup.ps1|& $uv pip install|& $uv pip install}}
{{lines:demo:scripts/setup.ps1|'maven\bin\mvn.cmd'|'maven\bin\mvn.cmd'}}

## start.bat

`scripts\services.ps1` lists the programs. `Exe` and `Args` are the commands of lesson 01. `Ready` is the address used to test each one.

{{lines:demo:scripts/services.ps1|$Services = @(|)}}

`start.ps1` starts each program without a window, saves its process number in `.run\`, writes its output to `logs\`, and waits for the `Ready` address.

{{lines:demo:scripts/start.ps1|$p = Start-Process|else { Write-Host "NOT OK}}

One program only:

```powershell
.\start.bat grafana
```

## stop.bat

Stops the processes recorded in `.run\`. Programs started by hand are not recorded: stop them with **Ctrl+C**.

{{lines:demo:scripts/stop.ps1|foreach ($s in Select-Services|Remove-Item}}

## check.bat

Prints `OK` or `NOT OK` for each program.

{{lines:demo:scripts/check.ps1|foreach ($s in $Services)|Write-Host "NOT OK}}

## traffic.bat

{{file:demo:traffic.bat}}

Runs for 180 seconds. To run for 10 minutes:

```powershell
.\traffic.bat 600
```
