# Pile r12 : pneumatique. Pieces (traversees, joints, ecrous, cloches MS5611, HSC) -> modele 3D du HSC dans la
# bibliotheque KiCad -> STEP de la carte de controle (PCB renomme e_dolly_PCB_r12) -> fond perce -> assemblage ->
# interferences -> vues. SolidWorks doit etre lance.
$B="C:\Users\amass\Desktop\Smart Knob Facade\BSR_Drive_KiCad"; $O="C:\Users\amass\Desktop\Smart Knob Facade\Outils"
$PN="C:\Users\amass\Desktop\Smart Knob Facade\V4_Carte_facade\11_pneumatique"
$K="C:\Users\amass\AppData\Local\Programs\KiCad\9.0\bin"; $log="$O\..\_tmp\r12_log.txt"
"debut $(Get-Date)" | Out-File $log
Set-Location $O
function run($s, $a, $w){ & powershell -ExecutionPolicy Bypass -File "$O\run_bg2.ps1" -Script $s -WaitSec $w -Args2 $a 2>$null | Out-Null; "== $s $a" | Out-File $log -Append; Get-Content "$O\..\_tmp\$s.out.txt" -Encoding UTF8 | Out-File $log -Append }
if (-not (Get-Process sldworks -ErrorAction SilentlyContinue)) { "ARRET : SolidWorks n'est pas lance" | Out-File $log -Append; exit 1 }
New-Item -ItemType Directory -Force "$PN\step","$PN\logs" | Out-Null
if (-not (Test-Path "$PN\HSC_SMT_RR_Honeywell.SLDPRT")) { run 'sw_pneu_r12.py' 'm' 600 }
if (-not (Test-Path "$PN\step\HSC_SMT_RR_Honeywell.step")) { "ARRET : STEP du HSC absent" | Out-File $log -Append; exit 1 }
Copy-Item "$PN\step\HSC_SMT_RR_Honeywell.step" "$B\ctrl\Bibliotheque_kicad\edolly_3D\Honeywell_HSC_SMT_RR.step" -Force
Set-Location $B
if (-not (Test-Path "ctrl\e_dolly_avant_r12.kicad_pcb")) { Copy-Item "ctrl\e_dolly.kicad_pcb" "ctrl\e_dolly_avant_r12.kicad_pcb" }
$t=[IO.File]::ReadAllText("$B\ctrl\e_dolly.kicad_pcb"); $n=([regex]::Matches($t, "Honeywell_HSC_SMT_RR_encombrement\.step")).Count
[IO.File]::WriteAllText("$B\ctrl\e_dolly.kicad_pcb", $t.Replace("Honeywell_HSC_SMT_RR_encombrement.step", "Honeywell_HSC_SMT_RR.step")); "modele HSC remplace x$n" | Out-File $log -Append
New-Item -ItemType Directory -Force step_r12 | Out-Null
$p=Start-Process -FilePath "$K\kicad-cli.exe" -ArgumentList 'pcb','drc','--format','json','--severity-all','-o','ctrl\drc_ctrl_r12.json','ctrl\e_dolly.kicad_pcb' -WindowStyle Hidden -PassThru; $p.WaitForExit(300000) | Out-Null
$d=Get-Content 'ctrl\drc_ctrl_r12.json' -Raw | ConvertFrom-Json; "DRC ctrl : violations $($d.violations.Count) non connectes $($d.unconnected_items.Count)" | Out-File $log -Append
$p=Start-Process -FilePath "$K\kicad-cli.exe" -ArgumentList 'pcb','export','step','--force','--subst-models','-o','step_r12\Carte_controle_r12.step','ctrl\e_dolly.kicad_pcb' -WindowStyle Hidden -PassThru; $p.WaitForExit(900000) | Out-Null
$t=[IO.File]::ReadAllText("$B\step_r12\Carte_controle_r12.step"); $n=([regex]::Matches($t, "'e_dolly_PCB'")).Count
[IO.File]::WriteAllText("$B\step_r12\Carte_controle_r12b.step", $t.Replace("'e_dolly_PCB'", "'e_dolly_PCB_r12'")); "STEP renomme e_dolly_PCB x$n" | Out-File $log -Append
Set-Location $O
run 'sw_fermer_tout.py' 'x' 120
run 'sw_pneu_r12.py' 'a' 900
if (-not (Select-String -Path "$O\..\_tmp\sw_pneu_r12.py.out.txt" -Pattern '^RESULT OK' -Quiet)) { "ARRET : import STEP ctrl" | Out-File $log -Append; exit 1 }
run 'sw_pneu_r12.py' 'f' 300
run 'sw_pneu_r12.py' 'r' 1200
run 'sw_interf_r12.py' 'coudees' 1800
run 'sw_interf_r12.py' 'droites' 1800
run 'sw_pneu_r12.py' 'v' 900
"FIN $(Get-Date)" | Out-File $log -Append
