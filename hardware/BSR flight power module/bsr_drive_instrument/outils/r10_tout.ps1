# Pile r10 : KiCad (JB1 / JB3 deplaces, H3 / H6 de la carte de controle retires) -> STEP -> SolidWorks (barrettes fendues,
# fiches droites et coudees, configurations) -> interferences dans 2 configurations -> vues
$B="C:\Users\amass\Desktop\Smart Knob Facade\BSR_Drive_KiCad"; $O="C:\Users\amass\Desktop\Smart Knob Facade\Outils"
$K="C:\Users\amass\AppData\Local\Programs\KiCad\9.0\bin"; $log="$O\..\_tmp\r10_log.txt"
"debut $(Get-Date)" | Out-File $log
Set-Location $B
if (-not (Test-Path "ctrl\e_dolly_avant_r10.kicad_pcb")) { Copy-Item "ctrl\e_dolly.kicad_pcb" "ctrl\e_dolly_avant_r10.kicad_pcb" }
if (-not (Test-Path "pmp\pmp_khepri_avant_r10.kicad_pcb")) { Copy-Item "pmp\pmp_khepri.kicad_pcb" "pmp\pmp_khepri_avant_r10.kicad_pcb" }
foreach($a in @(@('kicad_r10_a.py','ctrl\e_dolly.kicad_pcb'),@('kicad_r10_a.py','pmp\pmp_khepri.kicad_pcb'),@('polarite.py','ctrl\e_dolly.kicad_pcb'),@('polarite.py','pmp\pmp_khepri.kicad_pcb'))){
  "== $($a[0]) $($a[1])" | Out-File $log -Append
  $r = & powershell -ExecutionPolicy Bypass -File "$B\run_kpy.ps1" -Script $a[0] -Args2 $a[1] -Max 200 2>&1 | Out-String; $r | Out-File $log -Append
  if ($a[0] -eq 'kicad_r10_a.py' -and $r -notmatch 'RESULT R10A OK') { "ARRET : kicad_r10_a.py a echoue sur $($a[1])" | Out-File $log -Append; exit 1 }
}
New-Item -ItemType Directory -Force step_r10 | Out-Null
foreach($s in @(@('ctrl\e_dolly.kicad_pcb','ctrl\drc_ctrl_r10.json','step_r10\Carte_controle_r10.step'),@('pmp\pmp_khepri.kicad_pcb','pmp\drc_pmp_r10.json','step_r10\PMP_r10.step'))){
  $p=Start-Process -FilePath "$K\kicad-cli.exe" -ArgumentList 'pcb','drc','--format','json','--severity-all','-o',$s[1],$s[0] -WindowStyle Hidden -PassThru; $p.WaitForExit(300000) | Out-Null
  $d=Get-Content $s[1] -Raw | ConvertFrom-Json; "DRC $($s[0]) : violations $($d.violations.Count) non connectes $($d.unconnected_items.Count)" | Out-File $log -Append
  $p=Start-Process -FilePath "$K\kicad-cli.exe" -ArgumentList 'pcb','export','step','--force','--subst-models','-o',$s[2],$s[0] -WindowStyle Hidden -PassThru; $p.WaitForExit(900000) | Out-Null
  "STEP $($s[2]) : $((Get-Item $s[2]).Length)" | Out-File $log -Append
}
Set-Location $O
function run($s, $a, $w){ & powershell -ExecutionPolicy Bypass -File "$O\run_bg2.ps1" -Script $s -WaitSec $w -Args2 $a 2>$null | Out-Null; "== $s $a" | Out-File $log -Append; Get-Content "$O\..\_tmp\$s.out.txt" -Encoding UTF8 | Out-File $log -Append }
run 'sw_fermer_tout.py' 'x' 90
Get-Process sldworks -ErrorAction SilentlyContinue | Stop-Process -Force; Start-Sleep 5; Get-Process SLDEXITAPP -ErrorAction SilentlyContinue | Stop-Process
Start-Process "C:\Users\Public\Desktop\SOLIDWORKS Design.lnk"
$i=0; while($i -lt 150 -and -not (Get-Process sldworks -ErrorAction SilentlyContinue | ? {$_.MainWindowTitle -match 'Conception'})){Start-Sleep 5;$i+=5}; Start-Sleep 20
"SW relance $(Get-Date)" | Out-File $log -Append
run 'sw_pile_r10.py' 'a' 900
run 'sw_pile_r10.py' 'd' 400
run 'sw_pile_r10.py' 'm' 600
run 'sw_pile_r10.py' 'b' 1500
run 'sw_pile_r10.py' 'k' 600
run 'sw_interf_r10.py' 'coudees' 1800
run 'sw_interf_r10.py' 'droites' 1800
run 'sw_pile_r10.py' 'v' 900
"FIN $(Get-Date)" | Out-File $log -Append
