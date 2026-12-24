$env:EXTRA_RUN='1'
$ErrorActionPreference='Stop'
Set-Location $PSScriptRoot
$bin='C:\Program Files\Webots\msys64\ucrt64\bin'
if (!(Test-Path controllers/general/core.dll)){
    python -m ziglang cc -O3 -shared controllers/general/core.c -o controllers/general/core.dll
    if ($LASTEXITCODE) {throw 'Error Zig'}
}
& "$bin\webots.exe" --port=1253 --batch --mode=fast --no-rendering --stdout --stderr worlds/general.wbt

