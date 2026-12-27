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

`setup.ps1` does the following.

| # | Action |
|---|---|
| 1 | Downloads each tool listed in `scripts\versions.ps1` |
| 2 | Compares the checksum of each download |
| 3 | Unzips it into `tools\` |
| 4 | Creates the Python environment `.venv` |
| 5 | Installs the Python packages |
| 6 | Builds the Java service |

From `scripts/setup.ps1`, line 43:
```powershell
    & $uv venv --python 3.13.18 --managed-python (Join-Path $Root '.venv')
```
From `scripts/setup.ps1`, line 49:
```powershell
& $uv pip install --quiet --python (Join-Path $Root '.venv\Scripts\python.exe') -r (Join-Path $Root 'sample\assistant\requirements.txt')
```
From `scripts/setup.ps1`, line 56:
```powershell
& (Join-Path $ToolsDir 'maven\bin\mvn.cmd') -q -B "-Dmaven.repo.local=$ToolsDir\m2" -f (Join-Path $Root 'sample\order-service\pom.xml') package
```

## start.bat

`scripts\services.ps1` lists the programs. `Exe` and `Args` are the commands of lesson 01. `Ready` is the address used to test each one.

From `scripts/services.ps1`, line 2:
```powershell
$Services = @(
  @{ Name='tempo';      Exe='tools\tempo\tempo.exe';           Args='-config.file=config/tempo/tempo.yaml'; Ready='http://127.0.0.1:3200/ready' }
  @{ Name='prometheus'; Exe='tools\prometheus\prometheus.exe'; Args='--config.file=config/prometheus/prometheus.yml --storage.tsdb.path=data/prometheus --storage.tsdb.retention.time=7d --web.listen-address=127.0.0.1:9090 --web.enable-lifecycle'; Ready='http://127.0.0.1:9090/-/ready' }
  @{ Name='grafana';    Exe='tools\grafana\bin\grafana.exe';   Args='server --homepath tools/grafana --config config/grafana/grafana.ini'; Ready='http://127.0.0.1:3000/api/health' }
  @{ Name='practice';   Exe='.venv\Scripts\python.exe';       Args='practice/meter.py'; Ready='http://127.0.0.1:8010/metrics' }
  @{ Name='assistant';     Exe='.venv\Scripts\python.exe'; Args='sample/assistant/app.py'; Ready='http://127.0.0.1:8000/health' }
  @{ Name='order-service'; Exe='tools\jdk\bin\java.exe';   Args='-jar sample/order-service/target/order-service.jar'; Ready='http://127.0.0.1:8081/actuator/health' }
)
```

`start.ps1` starts each program without a window, saves its process number in `.run\`, writes its output to `logs\`, and waits for the `Ready` address.

From `scripts/start.ps1`, line 13:
```powershell
    $p = Start-Process $exe -ArgumentList $s.Args -WorkingDirectory $Root -WindowStyle Hidden -PassThru `
        -RedirectStandardOutput "$LogDir\$name.out.log" -RedirectStandardError "$LogDir\$name.log"
    Set-Content (Join-Path $RunDir "$name.pid") $p.Id

    $limit = (Get-Date).AddSeconds(90)
    while (-not (Test-Url $s.Ready) -and -not $p.HasExited -and (Get-Date) -lt $limit) { Start-Sleep -Seconds 1 }
    if (Test-Url $s.Ready) { Write-Host "STARTED  $name" }
    else { Write-Host "NOT OK   $name did not answer. Read logs\$name.log" }
```

One program only:

```powershell
.\start.bat grafana
```

## stop.bat

Stops the processes recorded in `.run\`. Programs started by hand are not recorded: stop them with **Ctrl+C**.

From `scripts/stop.ps1`, line 4:
```powershell
foreach ($s in Select-Services $args) {
    $p = Get-OurProcess $s.Name
    if ($p) {
        & taskkill.exe /PID $p.Id /T /F | Out-Null
        Write-Host "STOPPED  $($s.Name)"
    } else { Write-Host "-        $($s.Name) was not running" }
    Remove-Item (Join-Path $RunDir "$($s.Name).pid") -ErrorAction SilentlyContinue
```

## check.bat

Prints `OK` or `NOT OK` for each program.

From `scripts/check.ps1`, line 3:
```powershell
foreach ($s in $Services) {
    if (Test-Url $s.Ready) { Write-Host "OK       $($s.Name)" -ForegroundColor Green }
    else { Write-Host "NOT OK   $($s.Name): run start.bat, then read logs\$($s.Name).log" -ForegroundColor Red }
```

## traffic.bat

**File:** `traffic.bat`
```bat
@echo off
"%~dp0.venv\Scripts\python.exe" "%~dp0scripts\traffic.py" %*
```

Runs for 180 seconds. To run for 10 minutes:

```powershell
.\traffic.bat 600
```
