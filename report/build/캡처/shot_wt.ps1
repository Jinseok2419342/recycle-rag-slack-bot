param([string]$Out, [int]$Cols = 220, [int]$Rows = 62, [int]$Zoom = 2)
# Windows Terminal 새 창(그 창 하나만)을 열어 inner_wt.ps1 을 돌리고, PrintWindow 로 그 창만 찍는다
$ErrorActionPreference = "Stop"
$here = $PSScriptRoot
$repo = "C:\Users\USER\Documents\GitHub\recycle-rag-slack-bot"
$marker = Join-Path $here "marker_wt.txt"; $done = Join-Path $here "done_wt.txt"; $go = Join-Path $here "go_wt.txt"
foreach ($f in $marker, $done, $go) { if (Test-Path $f) { [IO.File]::Delete($f) } }
Add-Type -AssemblyName System.Drawing
Add-Type @"
using System; using System.Runtime.InteropServices;
public class W2 {
  [StructLayout(LayoutKind.Sequential)] public struct RECT { public int L, T, R, B; }
  [DllImport("user32.dll")] public static extern bool SetProcessDPIAware();
  [DllImport("user32.dll", CharSet=CharSet.Unicode)] public static extern IntPtr FindWindow(string cls, string title);
  [DllImport("user32.dll")] public static extern bool GetWindowRect(IntPtr h, out RECT r);
  [DllImport("user32.dll")] public static extern bool GetClientRect(IntPtr h, out RECT r);
  [DllImport("user32.dll")] public static extern bool PrintWindow(IntPtr h, IntPtr hdc, uint flags);
  [DllImport("user32.dll")] public static extern IntPtr PostMessage(IntPtr h, uint msg, IntPtr w, IntPtr l);
  [DllImport("user32.dll")] public static extern IntPtr GetForegroundWindow();
  [DllImport("user32.dll")] public static extern bool SetForegroundWindow(IntPtr h);
  [DllImport("user32.dll")] public static extern void keybd_event(byte vk, byte scan, uint flags, UIntPtr extra);
}
"@
[void][W2]::SetProcessDPIAware()
$title = "build_index --show"
$inner = "powershell.exe -NoProfile -ExecutionPolicy Bypass -File `"$here\inner_wt.ps1`" -Repo `"$repo`" -Marker `"$marker`" -Done `"$done`" -Go `"$go`""
Start-Process "$env:LOCALAPPDATA\Microsoft\WindowsApps\wt.exe" -ArgumentList "-w new --size $Cols,$Rows --pos 0,0 new-tab --title `"$title`" --suppressApplicationTitle $inner"
$h = [IntPtr]::Zero
try {
    $t = 0
    while ($true) {
        Start-Sleep -Milliseconds 500; $t++
        if ($t -gt 120) { throw "시간 초과" }
        if ($h -eq [IntPtr]::Zero) { $h = [W2]::FindWindow("CASCADIA_HOSTING_WINDOW_CLASS", $title) }
        if ($h -ne [IntPtr]::Zero) { break }
    }
    Start-Sleep -Milliseconds 1500
    if ([W2]::GetForegroundWindow() -ne $h) { [W2]::keybd_event(0x12, 0, 0, [UIntPtr]::Zero); [W2]::keybd_event(0x12, 0, 2, [UIntPtr]::Zero); [void][W2]::SetForegroundWindow($h); Start-Sleep -Milliseconds 500 }
    if ([W2]::GetForegroundWindow() -ne $h) { throw "터미널 창이 맨 앞이 아님 — 키를 보내지 않음" }
    for ($i = 0; $i -lt $Zoom; $i++) {
        if ([W2]::GetForegroundWindow() -ne $h) { throw "중간에 다른 창이 맨 앞으로 옴" }
        [W2]::keybd_event(0x11, 0, 0, [UIntPtr]::Zero); [W2]::keybd_event(0xBD, 0, 0, [UIntPtr]::Zero)
        [W2]::keybd_event(0xBD, 0, 2, [UIntPtr]::Zero); [W2]::keybd_event(0x11, 0, 2, [UIntPtr]::Zero)
        Start-Sleep -Milliseconds 400
    }
    Start-Sleep -Milliseconds 800
    [IO.File]::WriteAllText($go, "go")
    $t = 0
    while (-not (Test-Path $marker)) { Start-Sleep -Milliseconds 500; $t++; if ($t -gt 120) { throw "출력 시간 초과" } }
    Start-Sleep -Milliseconds 2500
    $wr = New-Object W2+RECT; [void][W2]::GetWindowRect($h, [ref]$wr)
    $cr = New-Object W2+RECT; [void][W2]::GetClientRect($h, [ref]$cr)
    $bmp = New-Object System.Drawing.Bitmap($cr.R, $cr.B)
    $g = [System.Drawing.Graphics]::FromImage($bmp)
    $hdc = $g.GetHdc()
    $ok = [W2]::PrintWindow($h, $hdc, 3)
    $g.ReleaseHdc($hdc); $g.Dispose()
    $bmp.Save($Out, [System.Drawing.Imaging.ImageFormat]::Png); $bmp.Dispose()
    "printwindow=$ok window=($($wr.L),$($wr.T))-($($wr.R),$($wr.B)) client=$($cr.R)x$($cr.B)"
} finally {
    [IO.File]::WriteAllText($done, "x")
    Start-Sleep -Milliseconds 1500
    if ($h -ne [IntPtr]::Zero -and [W2]::FindWindow("CASCADIA_HOSTING_WINDOW_CLASS", $title) -ne [IntPtr]::Zero) { [void][W2]::PostMessage($h, 0x0010, [IntPtr]::Zero, [IntPtr]::Zero) }
}
