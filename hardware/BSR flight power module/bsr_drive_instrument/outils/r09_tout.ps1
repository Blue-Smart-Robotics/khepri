# Pile r09 : KiCad (PMP sans HP3/HP6) -> STEP -> SolidWorks (barrettes piece unique, fixation des embases) -> interferences -> vues
$B="C:\Users\amass\Desktop\Smart Knob Facade\BSR_Drive_KiCad"; $O="C:\Users\amass\Desktop\Smart Knob Facade\Outils"
$K="C:\Users\amass\AppData\Local\Programs\KiCad\9.0\bin"; $log="$O\..\_tmp\r09_log.txt"
"debut $(Get-Date)" | Out-File $log
Set-Location $B
if (-not (Test-Path "pmp\pmp_khepri_avant_r09.kicad_pcb")) { Copy-Item "pmp\pmp_khepri.kicad_pcb" "pmp\pmp_khepri_avant_r09.kicad_pcb" }
foreach($a in @(@('pmp_r09_a.py','pmp\pmp_khepri.kicad_pcb'),@('polarite.py','pmp\pmp_khepri.kicad_pcb'),@('polarite.py','ctrl\e_dolly.kicad_pcb'))){
  "== $($a[0]) $($a[1])" | Out-File $log -Append
  $r = & powershell -ExecutionPolicy Bypass -File "$B\run_kpy.ps1" -Script $a[0] -Args2 $a[1] -Max 200 2>&1 | Out-String; $r | Out-File $log -Append
  if ($a[0] -eq 'pmp_r09_a.py' -and $r -notmatch 'RESULT R09A OK') { "ARRET : pmp_r09_a.py a echoue" | Out-File $log -Append; exit 1 }
}
$p=Start-Process -FilePath "$K\kicad-cli.exe" -ArgumentList 'pcb','drc','--format','json','--severity-all','-o','pmp\drc_pmp_r09.json','pmp\pmp_khepri.kicad_pcb' -WindowStyle Hidden -PassThru; $p.WaitForExit(300000) | Out-Null
$d=Get-Content 'pmp\drc_pmp_r09.json' -Raw | ConvertFrom-Json; "DRC PMP r09 : violations $($d.violations.Count) non connectes $($d.unconnected_items.Count)" | Out-File $log -Append
New-Item -ItemType Directory -Force step_r09 | Out-Null
$p=Start-Process -FilePath "$K\kicad-cli.exe" -ArgumentList 'pcb','export','step','--force','--subst-models','-o','step_r09\PMP_r09.step','pmp\pmp_khepri.kicad_pcb' -WindowStyle Hidden -PassThru; $p.WaitForExit(900000) | Out-Null
"STEP PMP r09 : $((Get-Item 'step_r09\PMP_r09.step').Length)" | Out-File $log -Append
Set-Location $O
function run($s, $a, $w){ & powershell -ExecutionPolicy Bypass -File "$O\run_bg2.ps1" -Script $s -WaitSec $w -Args2 $a 2>$null | Out-Null; "== $s $a" | Out-File $log -Append; Get-Content "$O\..\_tmp\$s.out.txt" -Encoding UTF8 | Out-File $log -Append }
run 'sw_fermer_tout.py' 'x' 90
Get-Process sldworks -ErrorAction SilentlyContinue | Stop-Process -Force; Start-Sleep 5; Get-Process SLDEXITAPP -ErrorAction SilentlyContinue | Stop-Process
Start-Process "C:\Users\Public\Desktop\SOLIDWORKS Design.lnk"
$i=0; while($i -lt 150 -and -not (Get-Process sldworks -ErrorAction SilentlyContinue | ? {$_.MainWindowTitle -match 'Conception'})){Start-Sleep 5;$i+=5}; Start-Sleep 20
"SW relance $(Get-Date)" | Out-File $log -Append
run 'sw_pile_r09.py' 'a' 600
run 'sw_pile_r09.py' 'd' 400
run 'sw_pile_r09.py' 'm' 300
run 'sw_usinages_r09.py' 'x' 300
run 'sw_pile_r09.py' 'b' 900
run 'sw_interf_r09.py' 'r09' 1800
run 'sw_pile_r09.py' 'v' 400
"FIN $(Get-Date)" | Out-File $log -Append
