$ErrorActionPreference='Stop'
Set-Location $PSScriptRoot
$bin='C:\Program Files\Webots\msys64\ucrt64\bin'
if (!(Test-Path controllers/gains/core.dll)){
    python -m ziglang cc -O3 -shared controllers/gains/core.c -o controllers/gains/core.dll
    if ($LASTEXITCODE) {throw 'Error Zig'}
}
& "$bin\webots.exe" --port=1266 --batch --mode=fast --no-rendering --stdout --stderr worlds/gains.wbt

