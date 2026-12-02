# Lance un script Python KiCad (pcbnew) et ferme les boites "Message" wx qui bloqueraient en arriere-plan
param([string]$Script, [string]$Args2 = "bsr_drive_instrument.kicad_pcb", [int]$Max = 120)
$K="C:\Users\amass\AppData\Local\Programs\KiCad\9.0\bin"; $D="C:\Users\amass\Desktop\Smart Knob Facade\BSR_Drive_KiCad"
Add-Type @"
using System; using System.Runtime.InteropServices;
public class W3 { [DllImport("user32.dll")] public static extern bool PostMessage(IntPtr h, uint m, IntPtr w, IntPtr l); }
"@
Add-Type -AssemblyName UIAutomationClient
$p=Start-Process -FilePath "$K\python.exe" -ArgumentList $Script,$Args2 -WorkingDirectory $D -RedirectStandardOutput "$D\kpy.out.txt" -RedirectStandardError "$D\kpy.err.txt" -WindowStyle Hidden -PassThru
$t=0
while (-not $p.HasExited -and $t -lt $Max) {
  Start-Sleep 3; $t+=3
  $c=New-Object Windows.Automation.PropertyCondition([Windows.Automation.AutomationElement]::ProcessIdProperty, $p.Id)
  $ws=[Windows.Automation.AutomationElement]::RootElement.FindAll([Windows.Automation.TreeScope]::Children,$c)
  foreach($w in $ws){ if($w.Current.Name -eq "Message"){ $txt=($w.FindAll([Windows.Automation.TreeScope]::Descendants,[Windows.Automation.Condition]::TrueCondition) | % {$_.Current.Name}) -join " "; "boite fermee : $txt"; [W3]::PostMessage([IntPtr]$w.Current.NativeWindowHandle,0x0010,[IntPtr]::Zero,[IntPtr]::Zero) | Out-Null } }
}
if (-not $p.HasExited) { "TOUJOURS EN COURS apres $Max s (pid $($p.Id))" }
Get-Content "$D\kpy.out.txt"
Get-Content "$D\kpy.err.txt" | Select-String -NotMatch "Unexpected Layer|Fontconfig" | Select -Last 5 | % { $_.Line }
