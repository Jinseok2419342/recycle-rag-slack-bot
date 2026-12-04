param([string]$Repo, [string]$Marker, [string]$Done, [string]$Go)
# Windows Terminal 탭 안 — Go 파일(글자 크기 조정 끝)을 기다렸다가 실제로 build_index.py --show 를 실행
Set-Location $Repo
$env:PYTHONUTF8 = 1; [Console]::OutputEncoding = [Text.Encoding]::UTF8
while (-not (Test-Path $Go)) { Start-Sleep -Milliseconds 200 }
Clear-Host
Write-Host ("PS " + $PWD.Path + "> .\venv\Scripts\python.exe build_index.py --show")
& .\venv\Scripts\python.exe build_index.py --show
Write-Host ("PS " + $PWD.Path + "> ") -NoNewline
[IO.File]::WriteAllText($Marker, "ok")
while (-not (Test-Path $Done)) { Start-Sleep -Milliseconds 300 }