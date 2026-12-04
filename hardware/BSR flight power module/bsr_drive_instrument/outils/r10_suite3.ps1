# r10b, a lancer quand SolidWorks vient d'etre ouvert (connexion 3DEXPERIENCE faite) : import des STEP renommes,
# remplacement des cartes, vis M3x6 et fiches DC coudees, configurations, interferences, vues. Ne relance pas SolidWorks.
$O="C:\Users\amass\Desktop\Smart Knob Facade\Outils"; Set-Location $O; $log="$O\..\_tmp\r10_log.txt"
function run($s, $a, $w){ & powershell -ExecutionPolicy Bypass -File "$O\run_bg2.ps1" -Script $s -WaitSec $w -Args2 $a 2>$null | Out-Null; "== $s $a" | Out-File $log -Append; Get-Content "$O\..\_tmp\$s.out.txt" -Encoding UTF8 | Out-File $log -Append }
"reprise r10b (suite3) $(Get-Date)" | Out-File $log -Append
$i=0; while($i -lt 900 -and -not (Get-Process sldworks -ErrorAction SilentlyContinue | ? {$_.MainWindowTitle -match 'Conception'})){Start-Sleep 10;$i+=10}; Start-Sleep 20
if (-not (Get-Process sldworks -ErrorAction SilentlyContinue)) { "ARRET : SolidWorks n'est pas lance" | Out-File $log -Append; exit 1 }
run 'sw_pile_r10.py' 'a2' 900
run 'sw_pile_r10.py' 'r' 1500
foreach($k in 'defaut','coudees','droites','ph_droites','dc_droites'){ run 'sw_pile_r10.py' "k $k" 600; if (-not (Get-Process sldworks -ErrorAction SilentlyContinue)) { "ARRET : SolidWorks a plante sur $k" | Out-File $log -Append; exit 1 } }
run 'sw_diag2_r10.py' 'x' 300
run 'sw_interf_r10.py' 'coudees' 1800
run 'sw_interf_r10.py' 'droites' 1800
run 'sw_pile_r10.py' 'v' 900
"FIN r10b $(Get-Date)" | Out-File $log -Append
