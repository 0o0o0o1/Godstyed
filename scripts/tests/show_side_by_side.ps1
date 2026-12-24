# 가짜 플레이어 시험 창 두 개를 한 모니터에 좌우로 나란히 놓는다. 쓰는 법: powershell -File show_side_by_side.ps1 [-Swap] [-List]
# 시험 창 = 제목이 "Place1 - Roblox Studio" 인 창만 (편집 중인 맵 창은 건드리지 않음)
param([switch]$Swap, [switch]$List)
Add-Type -TypeDefinition @'
using System; using System.Text; using System.Collections.Generic; using System.Runtime.InteropServices;
public static class Win {
  public delegate bool Proc(IntPtr h, IntPtr l);
  [DllImport("user32.dll")] public static extern bool EnumWindows(Proc p, IntPtr l);
  [DllImport("user32.dll", CharSet=CharSet.Unicode)] public static extern int GetWindowText(IntPtr h, StringBuilder s, int n);
  [DllImport("user32.dll")] public static extern bool IsWindowVisible(IntPtr h);
  [DllImport("user32.dll")] public static extern bool ShowWindow(IntPtr h, int c);
  [DllImport("user32.dll")] public static extern bool SetProcessDpiAwarenessContext(IntPtr v);
  [DllImport("user32.dll")] public static extern bool SetWindowPos(IntPtr h, IntPtr a, int x, int y, int w, int t, uint f);
  [DllImport("user32.dll")] public static extern uint GetWindowThreadProcessId(IntPtr h, out uint p);
  public static List<IntPtr> Find(string t) { var r = new List<IntPtr>(); EnumWindows((h, l) => { var s = new StringBuilder(300); GetWindowText(h, s, 300); if (IsWindowVisible(h) && s.ToString() == t) r.Add(h); return true; }, IntPtr.Zero); return r; }
}
'@
[void][Win]::SetProcessDpiAwarenessContext([IntPtr](-4))
Add-Type -AssemblyName System.Windows.Forms
$found = @([Win]::Find("Place1 - Roblox Studio") | Sort-Object { $p = 0; [void][Win]::GetWindowThreadProcessId($_, [ref]$p); $p })
if ($Swap) { [array]::Reverse($found) }
$screen = [System.Windows.Forms.Screen]::AllScreens | Sort-Object { $_.Bounds.X } | Select-Object -First 1
$a = $screen.WorkingArea
"windows $($found.Count) area $($a.X),$($a.Y) $($a.Width)x$($a.Height)"
if ($List -or $found.Count -lt 2) { exit }
$w = [int]($a.Width / 2)
for ($i = 0; $i -lt 2; $i++) {
  [void][Win]::ShowWindow($found[$i], 1)
  $ok = [Win]::SetWindowPos($found[$i], [IntPtr]::Zero, $a.X + $i * $w, $a.Y, $w, $a.Height, 0x0050)
  "window $i placed $ok"
}
