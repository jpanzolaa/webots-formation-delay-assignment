$env:MATCHED_ONLY='1'
try {
    & "$PSScriptRoot\simular.ps1"
} finally {Remove-Item Env:MATCHED_ONLY}
