# Shows OK or NOT OK for every program.
. (Join-Path $PSScriptRoot 'common.ps1')
foreach ($s in $Services) {
    if (Test-Url $s.Ready) { Write-Host "OK       $($s.Name)" -ForegroundColor Green }
    else { Write-Host "NOT OK   $($s.Name): run start.bat, then read logs\$($s.Name).log" -ForegroundColor Red }
}
