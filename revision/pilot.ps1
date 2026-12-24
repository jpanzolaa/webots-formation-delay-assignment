param([int]$n)
$env:PILOT_WHEELS='1'
try { & "$PSScriptRoot\wheels.ps1" $n } finally { Remove-Item Env:PILOT_WHEELS }
