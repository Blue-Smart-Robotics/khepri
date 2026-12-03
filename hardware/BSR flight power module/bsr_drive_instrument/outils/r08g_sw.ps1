$O="C:\Users\amass\Desktop\Smart Knob Facade\Outils"; Set-Location $O
$log="$O\..\_tmp\r08g_sw_log.txt"; "debut $(Get-Date)" | Out-File $log
function run($s, $a, $w){ & powershell -ExecutionPolicy Bypass -File "$O\run_bg2.ps1" -Script $s -WaitSec $w -Args2 $a 2>$null | Out-Null; "== $s $a" | Out-File $log -Append; Get-Content "$O\..\_tmp\$s.out.txt" -Encoding UTF8 | Out-File $log -Append }
run 'sw_fermer_tout.py' '' 90
Get-Process sldworks -ErrorAction SilentlyContinue | Stop-Process -Force; Start-Sleep 5; Get-Process SLDEXITAPP -ErrorAction SilentlyContinue | Stop-Process
Start-Process "C:\Users\Public\Desktop\SOLIDWORKS Design.lnk"
$i=0; while($i -lt 150 -and -not (Get-Process sldworks -ErrorAction SilentlyContinue | ? {$_.MainWindowTitle -match 'Conception'})){Start-Sleep 5;$i+=5}; Start-Sleep 20
"SW relance $(Get-Date)" | Out-File $log -Append
run 'sw_pile_r08.py' 'a' 400
run 'sw_pile_r08.py' 'm' 300
run 'sw_pile_r08.py' 'b --sans-embases' 500
run 'sw_pile_r08.py' 'e' 400
run 'sw_pile_r08.py' 'c' 1500
run 'sw_pile_r08.py' 'v' 300
"FIN $(Get-Date)" | Out-File $log -Append
