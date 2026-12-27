# stop.bat             stops everything started by start.bat
# stop.bat practice    stops one program
. (Join-Path $PSScriptRoot 'common.ps1')
foreach ($s in Select-Services $args) {
    $p = Get-OurProcess $s.Name
    if ($p) {
        & taskkill.exe /PID $p.Id /T /F | Out-Null
        Write-Host "STOPPED  $($s.Name)"
    } else { Write-Host "-        $($s.Name) was not running" }
    Remove-Item (Join-Path $RunDir "$($s.Name).pid") -ErrorAction SilentlyContinue
}
