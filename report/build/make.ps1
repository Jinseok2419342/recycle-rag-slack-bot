param([string]$Commit = "", [switch]$ShowImg, [int]$Dpi = 70, [string]$Repo = "", [string]$Out = "")
# 보고서 docx → Word 로 PDF → 쪽 그림 (검토용)
#   처음 한 번 이 폴더에서: npm install docx · ..\..\(저장소)\venv\Scripts\python.exe -m pip install --target pylib pymupdf
#   -Commit = 보고서 머리에 적을 «설명하는 코드의 커밋» · -Repo = 저장소 폴더(기본: 두 단계 위가 저장소면 거기, 아니면 아래 경로)
#   -Out = docx · pdf 를 쓸 폴더(기본: 이 폴더의 한 단계 위)
$ErrorActionPreference = "Stop"
$here = $PSScriptRoot
if (-not $Repo) {
    $up = (Resolve-Path (Join-Path $here "..\..")).Path
    if (Test-Path (Join-Path $up "build_index.py")) { $Repo = $up } else { $Repo = "C:\Users\USER\Documents\GitHub\recycle-rag-slack-bot" }
}
if (-not $Out) { $Out = Split-Path $here -Parent }
$docx = Join-Path $Out "20241499_장진석_최종보고서.docx"
$pdf = [IO.Path]::ChangeExtension($docx, ".pdf")
New-Item -ItemType Directory -Force $Out | Out-Null
"repo: $Repo"; "out : $Out"
$nodeArgs = @("$here\build_report.js", $Repo, $docx, $Commit)
if ($ShowImg) { $nodeArgs += "show-img" }
node @nodeArgs
if ($LASTEXITCODE -ne 0) { throw "node 실패" }
$w = New-Object -ComObject Word.Application
$w.Visible = $false; $w.DisplayAlerts = 0
try {
    $d = $w.Documents.Open($docx, $false, $true)
    $d.ExportAsFixedFormat($pdf, 17, $false, 0, 0, 0, 0, 0, $true, $true, 1)
    "pages: " + $d.ComputeStatistics(2)
    $d.Close(0)
} finally { $w.Quit() }
$pages = Join-Path $here "pages"
New-Item -ItemType Directory -Force $pages | Out-Null
Get-ChildItem $pages -Filter "p*.png" | ForEach-Object { [IO.File]::Delete($_.FullName) }
& "$Repo\venv\Scripts\python.exe" -I "$here\render.py" $pdf $pages $Dpi
