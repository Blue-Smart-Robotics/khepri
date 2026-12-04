# Pile r11 : carte de controle encochee (KiCad) -> STEP (PCB renomme e_dolly_PCB_r11) -> SolidWorks (embases 3,6 mm
# platine 21, fiches relevees, vis M3x8 deplacees, tole en L retiree, configurations) -> interferences -> vues
$B="C:\Users\amass\Desktop\Smart Knob Facade\BSR_Drive_KiCad"; $O="C:\Users\amass\Desktop\Smart Knob Facade\Outils"
$K="C:\Users\amass\AppData\Local\Programs\KiCad\9.0\bin"; $log="$O\..\_tmp\r11_log.txt"
"debut $(Get-Date)" | Out-File $log
Set-Location $B
if (-not (Test-Path "ctrl\e_dolly_avant_r11.kicad_pcb")) { Copy-Item "ctrl\e_dolly.kicad_pcb" "ctrl\e_dolly_avant_r11.kicad_pcb" }
$r = & powershell -ExecutionPolicy Bypass -File "$B\run_kpy.ps1" -Script 'ctrl_r11_a.py' -Args2 'ctrl\e_dolly.kicad_pcb' -Max 200 2>&1 | Out-String; $r | Out-File $log -Append
if ($r -notmatch 'RESULT R11A OK') { "ARRET : ctrl_r11_a.py a echoue" | Out-File $log -Append; exit 1 }
New-Item -ItemType Directory -Force step_r11 | Out-Null
$p=Start-Process -FilePath "$K\kicad-cli.exe" -ArgumentList 'pcb','drc','--format','json','--severity-all','-o','ctrl\drc_ctrl_r11.json','ctrl\e_dolly.kicad_pcb' -WindowStyle Hidden -PassThru; $p.WaitForExit(300000) | Out-Null
$d=Get-Content 'ctrl\drc_ctrl_r11.json' -Raw | ConvertFrom-Json; "DRC ctrl : violations $($d.violations.Count) non connectes $($d.unconnected_items.Count)" | Out-File $log -Append
$p=Start-Process -FilePath "$K\kicad-cli.exe" -ArgumentList 'pcb','export','step','--force','--subst-models','-o','step_r11\Carte_controle_r11.step','ctrl\e_dolly.kicad_pcb' -WindowStyle Hidden -PassThru; $p.WaitForExit(900000) | Out-Null
$t=[IO.File]::ReadAllText("$B\step_r11\Carte_controle_r11.step"); $n=([regex]::Matches($t, "'e_dolly_PCB'")).Count
[IO.File]::WriteAllText("$B\step_r11\Carte_controle_r11b.step", $t.Replace("'e_dolly_PCB'", "'e_dolly_PCB_r11'")); "STEP renomme e_dolly_PCB x$n" | Out-File $log -Append
Set-Location $O
function run($s, $a, $w){ & powershell -ExecutionPolicy Bypass -File "$O\run_bg2.ps1" -Script $s -WaitSec $w -Args2 $a 2>$null | Out-Null; "== $s $a" | Out-File $log -Append; Get-Content "$O\..\_tmp\$s.out.txt" -Encoding UTF8 | Out-File $log -Append }
function relance(){ Get-Process sldworks -ErrorAction SilentlyContinue | Stop-Process -Force; Start-Sleep 5; Get-Process SLDEXITAPP -ErrorAction SilentlyContinue | Stop-Process
  Start-Process "C:\Users\Public\Desktop\SOLIDWORKS Design.lnk"
  $i=0; while($i -lt 150 -and -not (Get-Process sldworks -ErrorAction SilentlyContinue | ? {$_.MainWindowTitle -match 'Conception'})){Start-Sleep 5;$i+=5}; Start-Sleep 20; "SW relance $(Get-Date)" | Out-File $log -Append }
run 'sw_fermer_tout.py' 'x' 90
run 'sw_pile_r11.py' 'a' 900
if (-not (Select-String -Path "$O\..\_tmp\sw_pile_r11.py.out.txt" -Pattern '^RESULT OK' -Quiet)) { relance; run 'sw_pile_r11.py' 'a' 900
  if (-not (Select-String -Path "$O\..\_tmp\sw_pile_r11.py.out.txt" -Pattern '^RESULT OK' -Quiet)) { "ARRET : import STEP ctrl" | Out-File $log -Append; exit 1 } }
run 'sw_pile_r11.py' 'm' 900
run 'sw_pile_r11.py' 'r' 1800
foreach($k in 'defaut','coudees','droites','ph_droites','dc_droites'){
  run 'sw_pile_r11.py' "k $k" 600
  if (-not (Get-Process sldworks -ErrorAction SilentlyContinue)) { "ARRET : SolidWorks a plante sur $k" | Out-File $log -Append; exit 1 }
}
run 'sw_interf_r11.py' 'coudees' 1800
run 'sw_interf_r11.py' 'droites' 1800
run 'sw_pile_r11.py' 'v' 900
"FIN $(Get-Date)" | Out-File $log -Append
