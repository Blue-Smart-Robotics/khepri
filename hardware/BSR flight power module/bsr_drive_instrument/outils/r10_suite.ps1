# reprise r10 apres le plantage de SolidWorks pendant la creation des configurations
$O="C:\Users\amass\Desktop\Smart Knob Facade\Outils"; Set-Location $O; $log="$O\..\_tmp\r10_log.txt"
function run($s, $a, $w){ & powershell -ExecutionPolicy Bypass -File "$O\run_bg2.ps1" -Script $s -WaitSec $w -Args2 $a 2>$null | Out-Null; "== $s $a" | Out-File $log -Append; Get-Content "$O\..\_tmp\$s.out.txt" -Encoding UTF8 | Out-File $log -Append }
function relance(){ Get-Process sldworks -ErrorAction SilentlyContinue | Stop-Process -Force; Start-Sleep 5; Get-Process SLDEXITAPP -ErrorAction SilentlyContinue | Stop-Process
  Start-Process "C:\Users\Public\Desktop\SOLIDWORKS Design.lnk"
  $i=0; while($i -lt 150 -and -not (Get-Process sldworks -ErrorAction SilentlyContinue | ? {$_.MainWindowTitle -match 'Conception'})){Start-Sleep 5;$i+=5}; Start-Sleep 20; "SW relance $(Get-Date)" | Out-File $log -Append }
"reprise $(Get-Date)" | Out-File $log -Append
relance
foreach($k in 'defaut','coudees','droites','ph_droites','dc_droites'){
  run 'sw_pile_r10.py' "k $k" 600
  if (-not (Get-Process sldworks -ErrorAction SilentlyContinue)) { "SW plante sur $k" | Out-File $log -Append; relance; run 'sw_pile_r10.py' "k $k" 600 }
}
run 'sw_interf_r10.py' 'coudees' 1800
run 'sw_interf_r10.py' 'droites' 1800
run 'sw_pile_r10.py' 'v' 900
"FIN $(Get-Date)" | Out-File $log -Append
