<# Launch check of the finished Windows package on this PC (user's rule, 30 December 2026). Not a play test. Needs a ticket. After ActRaiser 2's launch_windows.ps1.
     pwsh -File tests\launch_windows.ps1 -Package game\VagrantStoryEnhanced-Windows.tar.gz -Disc FOLDER_WITH_THE_DISCS_ZIPS -Out <new folder>
   Unpacks the package as it is and opens it without sound, in a window: 1 without a disc (the disc screen), 2 the same window while the disc's zips are copied in (it has to go on by itself, unpack and reach the title),
   3 once more as every later start. Only the upper left of its own window is copied from the screen; only the process started here is ended. Windows' own questions are not answered. #>
param([Parameter(Mandatory)][string]$Package, [Parameter(Mandatory)][string]$Disc, [Parameter(Mandatory)][string]$Out)
$ErrorActionPreference = 'Stop'
if (Test-Path $Out) { throw "exists: $Out" }
$Package = (Resolve-Path $Package).Path; $Out = (New-Item -ItemType Directory $Out).FullName
New-Item -ItemType Directory "$Out\p" | Out-Null; tar -xf $Package -C "$Out\p"; $G = "$Out\p\VagrantStoryEnhanced"; $exe = "$G\rood.exe"
Copy-Item "$G\pc\first\*" "$G\pc\user" -Recurse -Force; (Get-Content "$G\pc\user\settings.cfg") -replace '^window_mode .*', 'window_mode windowed' | Set-Content "$G\pc\user\settings.cfg"
Add-Type -AssemblyName System.Drawing
Add-Type @'
using System; using System.Runtime.InteropServices;
public static class Win {
  [StructLayout(LayoutKind.Sequential)] public struct R { public int L, T, Rt, B; }
  [StructLayout(LayoutKind.Sequential)] public struct P { public int X, Y; }
  [DllImport("user32.dll")] public static extern IntPtr SetThreadDpiAwarenessContext(IntPtr c);
  [DllImport("user32.dll")] public static extern bool GetClientRect(IntPtr h, out R r);
  [DllImport("user32.dll")] public static extern bool ClientToScreen(IntPtr h, ref P p);
  [DllImport("user32.dll")] public static extern bool SetWindowPos(IntPtr h, IntPtr after, int x, int y, int w, int c, uint f);
}
'@
function Copy-Window($h, $to) {
    [void][Win]::SetThreadDpiAwarenessContext([IntPtr](-4)); [void][Win]::SetWindowPos($h, [IntPtr](-1), 0, 0, 0, 0, 0x51); Start-Sleep -Milliseconds 500
    $r = New-Object Win+R; $o = New-Object Win+P; [void][Win]::GetClientRect($h, [ref]$r); [void][Win]::ClientToScreen($h, [ref]$o)
    $m = New-Object Drawing.Bitmap ([Math]::Min($r.Rt, 1280)), ([Math]::Min($r.B, 800)); $g = [Drawing.Graphics]::FromImage($m); $g.CopyFromScreen($o.X, $o.Y, 0, 0, $m.Size); $g.Dispose(); $m.Save($to)
    $c = @{}; for ($y = 0; $y -lt $m.Height; $y += 7) { for ($x = 0; $x -lt $m.Width; $x += 7) { $c[$m.GetPixel($x, $y).ToArgb()] = 1 } }; $m.Dispose(); $c.Count
}
function Start-Game { Start-Process $exe -ArgumentList '--window' -WorkingDirectory $G -PassThru -RedirectStandardError "$G\rood.log" }
function See($p, $name) {
    $p.Refresh(); if ($p.HasExited) { "${name}: ENDED BY ITSELF, exit code $($p.ExitCode)"; $script:ok = $false; return }
    if ($p.MainWindowHandle -eq [IntPtr]::Zero) { "${name}: up, no window"; $script:ok = $false; return }
    $n = Copy-Window $p.MainWindowHandle "$Out\$name.png"; "${name}: up, window '$($p.MainWindowTitle)', answers: $($p.Responding), $n colours on the screen, memory $([int]($p.WorkingSet64 / 1MB)) MB"; if ($n -lt 5) { $script:ok = $false }
}
$env:ROOD_RENDERER = 'vulkan'; $env:ROOD_SETTINGS = 'pc/user/settings.cfg'; $env:ROOD_AUDIO = 'none'; $env:ROOD_WINDOW = '1120x700'; $env:SDL_AUDIO_DRIVER = 'dummy'; $script:ok = $true
$p = Start-Game; Start-Sleep 5; See $p '1-no-disc'
Copy-Item "$Disc\*" "$G\disks"; $t = Get-Date; $seen = 0
while (-not $p.HasExited -and ((Get-Date) - $t).TotalSeconds -lt 120 -and -not (Test-Path "$G\disks\SLUS-01040.bin")) { Start-Sleep -Milliseconds 700; $p.Refresh(); if (-not $seen -and (Test-Path "$G\disks\SLUS-01040.bin.part") -and (Get-Item "$G\disks\SLUS-01040.bin.part").Length -gt 60MB) { See $p '2-unpacking'; $seen = 1 } }
"disc ready $([int]((Get-Date) - $t).TotalSeconds) s after the zips were copied, seen working: $seen"
Start-Sleep 4; See $p '3-start-screen'   # (with Play: a program without a script waits there)
if (-not $p.HasExited) { Stop-Process -Id $p.Id; $p.WaitForExit(8000) | Out-Null }
Set-Content "$G\pc\user\start.txt" 'skip 1'   # as the box "Skip this screen next time" leaves it
$p = Start-Game; Start-Sleep 45; See $p '4-in-the-game'
if (-not $p.HasExited) { Stop-Process -Id $p.Id; $p.WaitForExit(8000) | Out-Null }
Get-Content "$G\rood.log" | Select-String -Pattern '^\[disc\]|rror|Vulkan|\[vk\]' | Select-Object -First 8 | ForEach-Object { $_.Line }
if ($script:ok -and $seen) { 'OPENS ON WINDOWS (look at the pictures)' } else { 'NOT AS WANTED'; exit 1 }
