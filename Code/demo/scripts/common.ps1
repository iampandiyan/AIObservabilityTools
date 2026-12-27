$ErrorActionPreference = 'Stop'
$Root = Split-Path $PSScriptRoot -Parent
$ToolsDir = Join-Path $Root 'tools'
. (Join-Path $PSScriptRoot 'versions.ps1')
. (Join-Path $PSScriptRoot 'services.ps1')
$RunDir = Join-Path $Root '.run'
$LogDir = Join-Path $Root 'logs'

function Test-Url($url) {
    try { (Invoke-WebRequest $url -UseBasicParsing -TimeoutSec 3).StatusCode -eq 200 } catch { $false }
}

# The running process that start.bat recorded, only if it really belongs to this folder.
function Get-OurProcess($name) {
    $pidFile = Join-Path $RunDir "$name.pid"
    if (-not (Test-Path $pidFile)) { return $null }
    $p = Get-Process -Id ([int](Get-Content $pidFile)) -ErrorAction SilentlyContinue
    if ($p -and $p.Path -and $p.Path.StartsWith($Root, [StringComparison]::OrdinalIgnoreCase)) { return $p }
    return $null
}

# Pick the services named on the command line, or all of them.
function Select-Services($names) {
    if (-not $names) { return $Services }
    $unknown = $names | Where-Object { $_ -notin $Services.Name }
    if ($unknown) { throw "Unknown name: $unknown. Use one of: $($Services.Name -join ', ')" }
    $Services | Where-Object { $_.Name -in $names }
}
