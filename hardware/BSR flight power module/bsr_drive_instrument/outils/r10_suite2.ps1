# r10b : STEP des cartes avec corps PCB renomme (*_PCB_r10), remplacement dans l'assemblage, vis M3x6 et fiches DC coudees
# reposees, configurations re-reglees, interferences, vues
$B="C:\Users\amass\Desktop\Smart Knob Facade\BSR_Drive_KiCad"; $O="C:\Users\amass\Desktop\Smart Knob Facade\Outils"; Set-Location $O; $log="$O\..\_tmp\r10_log.txt"
function run($s, $a, $w){ & powershell -ExecutionPolicy Bypass -File "$O\run_bg2.ps1" -Script $s -WaitSec $w -Args2 $a 2>$null | Out-Null; "== $s $a" | Out-File $log -Append; Get-Content "$O\..\_tmp\$s.out.txt" -Encoding UTF8 | Out-File $log -Append }
function relance(){ Get-Process sldworks -ErrorAction SilentlyContinue | Stop-Process -Force; Start-Sleep 5; Get-Process SLDEXITAPP -ErrorAction SilentlyContinue | Stop-Process
  Start-Process "C:\Users\Public\Desktop\SOLIDWORKS Design.lnk"
  $i=0; while($i -lt 150 -and -not (Get-Process sldworks -ErrorAction SilentlyContinue | ? {$_.MainWindowTitle -match 'Conception'})){Start-Sleep 5;$i+=5}; Start-Sleep 20; "SW relance $(Get-Date)" | Out-File $log -Append }
"reprise r10b $(Get-Date)" | Out-File $log -Append
foreach($p in @(@('Carte_controle_r10','e_dolly_PCB'),@('PMP_r10','pmp_khepri_PCB'))){
  $t=[IO.File]::ReadAllText("$B\step_r10\$($p[0]).step"); $n=([regex]::Matches($t, [regex]::Escape("'$($p[1])'"))).Count
  [IO.File]::WriteAllText("$B\step_r10\$($p[0])b.step", $t.Replace("'$($p[1])'", "'$($p[1])_r10'")); "renomme $($p[1]) x$n -> $($p[0])b.step" | Out-File $log -Append }
run 'sw_fermer_tout.py' 'x' 90
relance
run 'sw_pile_r10.py' 'a2' 900
run 'sw_pile_r10.py' 'r' 1500
foreach($k in 'defaut','coudees','droites','ph_droites','dc_droites'){
  run 'sw_pile_r10.py' "k $k" 600
  if (-not (Get-Process sldworks -ErrorAction SilentlyContinue)) { "SW plante sur $k" | Out-File $log -Append; relance; run 'sw_pile_r10.py' "k $k" 600 }
}
run 'sw_diag2_r10.py' 'x' 300
run 'sw_interf_r10.py' 'coudees' 1800
run 'sw_interf_r10.py' 'droites' 1800
run 'sw_pile_r10.py' 'v' 900
"FIN r10b $(Get-Date)" | Out-File $log -Append
