# start.bat            starts everything
# start.bat grafana    starts one program
. (Join-Path $PSScriptRoot 'common.ps1')
New-Item -ItemType Directory -Force $RunDir, $LogDir, "$Root\data\grafana", "$Root\data\tempo" | Out-Null

foreach ($s in Select-Services $args) {
    $name = $s.Name
    if (Get-OurProcess $name) { Write-Host "RUNNING  $name (already)"; continue }
    if (Test-Url $s.Ready) { Write-Host "NOT OK   ${name}: another program already uses its port. Close it first."; continue }
    $exe = Join-Path $Root $s.Exe
    if (-not (Test-Path $exe)) { Write-Host "NOT OK   ${name}: $($s.Exe) is missing. Run setup.bat first."; continue }

    $p = Start-Process $exe -ArgumentList $s.Args -WorkingDirectory $Root -WindowStyle Hidden -PassThru `
        -RedirectStandardOutput "$LogDir\$name.out.log" -RedirectStandardError "$LogDir\$name.log"
    Set-Content (Join-Path $RunDir "$name.pid") $p.Id

    $limit = (Get-Date).AddSeconds(90)
    while (-not (Test-Url $s.Ready) -and -not $p.HasExited -and (Get-Date) -lt $limit) { Start-Sleep -Seconds 1 }
    if (Test-Url $s.Ready) { Write-Host "STARTED  $name" }
    else { Write-Host "NOT OK   $name did not answer. Read logs\$name.log" }
}
