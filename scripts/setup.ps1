# Downloads the tools into the "tools" folder. Nothing is installed in Windows.
. (Join-Path $PSScriptRoot 'common.ps1')
$dl = Join-Path $ToolsDir 'downloads'
New-Item -ItemType Directory -Force $dl | Out-Null

foreach ($t in $Tools) {
    $name, $url, $hash, $algo, $probe = $t
    $dest = Join-Path $ToolsDir $name
    if (Test-Path (Join-Path $dest $probe)) { Write-Host "OK       $name (already there)"; continue }

    $file = Join-Path $dl ([uri]::UnescapeDataString(($url -split '/')[-1]))
    Write-Host "Download $name ..."
    & curl.exe -fL --retry 3 --progress-bar -o $file $url
    if ($LASTEXITCODE -ne 0) { throw "Download failed: $url. Check your internet and run setup.bat again." }
    if ((Get-FileHash $file -Algorithm $algo).Hash -ne $hash) {
        Remove-Item $file
        throw "$name download is damaged (checksum differs). Run setup.bat again."
    }

    Write-Host "Unzip    $name ..."
    $tmp = Join-Path $ToolsDir "_$name"
    if (Test-Path $tmp) { Remove-Item $tmp -Recurse -Force }
    New-Item -ItemType Directory -Force $tmp | Out-Null
    & "$env:SystemRoot\System32\tar.exe" -xf $file -C $tmp
    if ($LASTEXITCODE -ne 0) { throw "Could not unzip $name. Move this folder to a shorter path, for example C:\ai-obs." }

    # Most archives hold one top folder. Move its content up.
    $top = @(Get-ChildItem $tmp)
    $src = if ($top.Count -eq 1 -and $top[0].PSIsContainer) { $top[0].FullName } else { $tmp }
    if (Test-Path $dest) { Remove-Item $dest -Recurse -Force }
    Move-Item $src $dest
    if (Test-Path $tmp) { Remove-Item $tmp -Recurse -Force }
    Remove-Item $file
    if (-not (Test-Path (Join-Path $dest $probe))) { throw "$name is missing $probe after unzip." }
    Write-Host "OK       $name"
}
# Python, kept inside this folder too.
$env:UV_PYTHON_INSTALL_DIR = Join-Path $ToolsDir 'python'
$env:UV_CACHE_DIR = Join-Path $ToolsDir 'uv-cache'
$uv = Join-Path $ToolsDir 'uv\uv.exe'
if (-not (Test-Path (Join-Path $Root '.venv\Scripts\python.exe'))) {
    Write-Host 'Download python ...'
    & $uv venv --python 3.12.11 --managed-python (Join-Path $Root '.venv')
    if ($LASTEXITCODE -ne 0) { throw 'Could not set up Python. Run setup.bat again.' }
}
Write-Host 'OK       python'

Write-Host ''
Write-Host 'Setup finished. Next: start.bat'
