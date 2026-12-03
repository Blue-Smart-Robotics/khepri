# reprise r09 apres l'arret de sw_pile_r09.py b (connexions.json du PC = V4) : vis DC, usinages, interferences, vues
$O="C:\Users\amass\Desktop\Smart Knob Facade\Outils"; Set-Location $O; $log="$O\..\_tmp\r09_log.txt"
function run($s, $a, $w){ & powershell -ExecutionPolicy Bypass -File "$O\run_bg2.ps1" -Script $s -WaitSec $w -Args2 $a 2>$null | Out-Null; "== $s $a" | Out-File $log -Append; Get-Content "$O\..\_tmp\$s.out.txt" -Encoding UTF8 | Out-File $log -Append }
"reprise $(Get-Date)" | Out-File $log -Append
run 'sw_pile_r09.py' 'b dc' 900
run 'sw_usinages_r09.py' 'x' 300
run 'sw_interf_r09.py' 'r09' 1800
run 'sw_pile_r09.py' 'v' 400
"FIN $(Get-Date)" | Out-File $log -Append
