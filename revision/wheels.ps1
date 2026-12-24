param([int]$n)
Set-Location $PSScriptRoot
& 'C:\Program Files\Webots\msys64\ucrt64\bin\webots.exe' "--port=$(1280+$n)" --batch --mode=fast --no-rendering --stdout --stderr "worlds/ruedas$n.wbt" *> "datos/w$n.log"
