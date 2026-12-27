# 00. Manual installation

**Objective:** install the tools for lessons 02 to 18 by typing the commands yourself.

## Prerequisites

| Item | Requirement |
|---|---|
| Terminal | Windows Command Prompt (`cmd`) |
| Disk space | 3 GB free |
| Internet | Needed for all steps |
| Course folder | Copied to your laptop, such as `C:\obs` |

| Folder | Content |
|---|---|
| `C:\obs-tools` | The tools. Nothing is installed in Windows |
| `C:\obs-handson` | Your project |

To use other folders, change these two paths everywhere they appear.

If you ran `setup.bat` in lesson 01, the tools already exist: do step 1 with `TOOLS=C:\obs\Code\demo\tools`, then go to step 7.

## Steps

### Step 1. Create the project window script

Every new Command Prompt for the project needs the same settings. Keep them in one file.

```bat
mkdir C:\obs-handson
notepad C:\obs-handson\env.bat
```

Paste, change the two paths if needed, and save.

**File:** `env.bat`
```bat
@echo off
set "TOOLS=C:\obs-tools"
set "COURSE=C:\obs\Code"
set "JAVA_HOME=%TOOLS%\jdk"
set "PATH=%JAVA_HOME%\bin;%PATH%"
set "UV_PYTHON_INSTALL_DIR=%TOOLS%\python"
cd /d C:\obs-handson
```

| Line | Purpose |
|---|---|
| `TOOLS` | Folder of the tools |
| `COURSE` | The `Code` folder of the course |
| `JAVA_HOME`, `PATH` | Use this Java in this window only |
| `UV_PYTHON_INSTALL_DIR` | Keep Python inside the tools folder |
| `cd /d` | Go to your project |

Run it:

```bat
C:\obs-handson\env.bat
```

**Expected result:** the prompt shows `C:\obs-handson>`.

A **project window** is a new Command Prompt in which you ran `C:\obs-handson\env.bat`.

### Step 2. Download Java

```bat
mkdir %TOOLS%\downloads %TOOLS%\jdk
cd /d %TOOLS%\downloads
curl -fL -o jdk.zip https://github.com/adoptium/temurin21-binaries/releases/download/jdk-21.0.13.1%2B2/OpenJDK21U-jdk_x64_windows_hotspot_21.0.13.1_2.zip
certutil -hashfile jdk.zip SHA256
tar -xf jdk.zip -C %TOOLS%\jdk --strip-components=1
java -version
```

**Expected result:** the checksum is `bbebea1469996b276683c9299c227b294f85c847039c82633218186a4ad4fbf2`, and `java -version` shows `21.0.13`.

| Command | Purpose |
|---|---|
| `curl -fL -o` | Download to a file |
| `certutil -hashfile` | Show the checksum, to confirm the file is complete and unchanged |
| `tar -xf ... --strip-components=1` | Unzip without the top folder |

**If it fails:** a different checksum means a damaged download. Download again.
<!-- check: output | 21.0.13 -->

### Step 3. Download Prometheus

```bat
mkdir %TOOLS%\prometheus
curl -fL -o prometheus.zip https://github.com/prometheus/prometheus/releases/download/v3.17.0/prometheus-3.17.0.windows-amd64.zip
certutil -hashfile prometheus.zip SHA256
tar -xf prometheus.zip -C %TOOLS%\prometheus --strip-components=1
%TOOLS%\prometheus\prometheus.exe --version
```

**Expected result:** checksum `855e5b8faef5b332da9ee49dd18cb14eaa8e215cdccf0a7e54c3f24cec39f3d9`, and `version 3.17.0`.
<!-- check: output | 3.17.0 -->

### Step 4. Download Grafana

```bat
mkdir %TOOLS%\grafana
curl -fL -o grafana.tar.gz https://dl.grafana.com/grafana/release/13.4.1/grafana_13.4.1_50820429376_windows_amd64.tar.gz
certutil -hashfile grafana.tar.gz SHA256
tar -xf grafana.tar.gz -C %TOOLS%\grafana --strip-components=1
%TOOLS%\grafana\bin\grafana.exe --version
```

**Expected result:** checksum `01e7d5df278d1da4d50d26c22dc32d384723cdde177685500e3e2d8fe56a5dbc`, and `13.4.1`. Unzipping takes a few minutes.
<!-- check: output | 13.4.1 -->

### Step 5. Download Tempo

```bat
mkdir %TOOLS%\tempo
curl -fL -o tempo.tar.gz https://github.com/grafana/tempo/releases/download/v3.1.2/tempo_3.1.2_windows_amd64.tar.gz
certutil -hashfile tempo.tar.gz SHA256
tar -xf tempo.tar.gz -C %TOOLS%\tempo
%TOOLS%\tempo\tempo.exe --version
```

**Expected result:** checksum `97002d9482c2ba71a69ac66c90726a19045fd6e9caa15241dfb3a59970448575`, and `3.1.2`.
<!-- check: output | 3.1.2 -->

### Step 6. Download Python

`uv` is a tool that downloads Python and Python libraries.

```bat
mkdir %TOOLS%\uv
curl -fL -o uv.zip https://github.com/astral-sh/uv/releases/download/0.14.0/uv-x86_64-pc-windows-msvc.zip
certutil -hashfile uv.zip SHA256
tar -xf uv.zip -C %TOOLS%\uv
%TOOLS%\uv\uv.exe python install 3.13.18
```

**Expected result:** checksum `4599e5fcab7f4eb1c1524c2ead0a95f825971b5d32015cdc22477193b4b7e27f`, and `Installed Python 3.13.18`.

### Step 7. Return to the project

```bat
C:\obs-handson\env.bat
```

## Verify

```bat
java -version
%TOOLS%\prometheus\prometheus.exe --version
%TOOLS%\grafana\bin\grafana.exe --version
%TOOLS%\tempo\tempo.exe --version
```

- ☐ Each command prints a version
- ☐ `env.bat` opens `C:\obs-handson`

## Adapt to your project

| Value | Change to |
|---|---|
| Versions | The versions your team uses. Take the checksum from the download page |
| `JAVA_HOME` | Your installed Java, if version 21 or later |

**Next:** [01. Run the demo application](../01-the-demo-app/index.html)
