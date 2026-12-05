# Pile r14 : commandes physiques en facade (inverseurs C&K 7101 K12, capot rouge de SW103) et USB-C en (13 ; -34,8).
# Pieces neuves + reprises (capot, plaque de fond, tole du haut, remis d'abord a leur etat d'avant r13 / r14) -> modele
# 3D de l'inverseur dans la bibliotheque KiCad -> STEP de la carte facade r14 -> assemblage -> interferences -> vues.
# SolidWorks doit etre lance.
$O="C:\Users\amass\Desktop\Smart Knob Facade\Outils"; $V4="C:\Users\amass\Desktop\Smart Knob Facade\V4_Carte_facade"
$NAT="$V4\02_reconstruction"; $INV="$V4\13_inverseurs"; $F="C:\Users\amass\Desktop\Smart Knob Facade\KiCad_carte_facade"
$K="C:\Users\amass\AppData\Local\Programs\KiCad\9.0\bin"
$log="$O\..\_tmp\r14_log.txt"
"debut $(Get-Date)" | Out-File $log
Set-Location $O
function run($s, $a, $w){ & powershell -ExecutionPolicy Bypass -File "$O\run_bg2.ps1" -Script $s -WaitSec $w -Args2 $a 2>$null | Out-Null; "== $s $a" | Out-File $log -Append; Get-Content "$O\..\_tmp\$s.out.txt" -Encoding UTF8 | Out-File $log -Append }
if (-not (Get-Process sldworks -ErrorAction SilentlyContinue)) { "ARRET : SolidWorks n'est pas lance" | Out-File $log -Append; exit 1 }
New-Item -ItemType Directory -Force "$INV\step","$INV\logs","$F\lib\inverseurs.3dshapes" | Out-Null
# sauvegardes (une fois) puis remise a l'etat de depart des pieces reprises
foreach ($n in "Capot_Facade_Octo","Plaque_Fond_Octo") { if (-not (Test-Path "$NAT\${n}_r13.SLDPRT")) { Copy-Item "$NAT\$n.SLDPRT" "$NAT\${n}_r13.SLDPRT" } }
if (-not (Test-Path "$NAT\Tole_Demi_Octo_Haut_avant_r14.SLDPRT")) { Copy-Item "$NAT\Tole_Demi_Octo_Haut.SLDPRT" "$NAT\Tole_Demi_Octo_Haut_avant_r14.SLDPRT" }
if (-not (Test-Path "$NAT\SmartKnob_KHEPRI_175_TDB_avant_r14.SLDASM")) { Copy-Item "$NAT\SmartKnob_KHEPRI_175_TDB.SLDASM" "$NAT\SmartKnob_KHEPRI_175_TDB_avant_r14.SLDASM" }
run 'sw_fermer_tout.py' 'x' 120
foreach ($n in "Capot_Facade_Octo","Plaque_Fond_Octo") { Copy-Item "$NAT\${n}_avant_r13.SLDPRT" "$NAT\$n.SLDPRT" -Force }
Copy-Item "$NAT\Tole_Demi_Octo_Haut_avant_r14.SLDPRT" "$NAT\Tole_Demi_Octo_Haut.SLDPRT" -Force
"pieces remises a l'etat de depart" | Out-File $log -Append
run 'sw_inter_r14.py' 'm' 1500
if (-not (Test-Path "$INV\step\CK_7101_K12_encombrement.step")) { "ARRET : STEP de l'inverseur absent" | Out-File $log -Append; exit 1 }
Copy-Item "$INV\step\CK_7101_K12_encombrement.step" "$F\lib\inverseurs.3dshapes\CK_7101_K12_encombrement.step" -Force
& "$K\kicad-cli.exe" pcb export step --subst-models --user-origin 132.67x100mm -f -o "$F\doc\carte_facade_r14.step" "$F\carte_facade.kicad_pcb" 2>&1 | Select -Last 6 | Out-File $log -Append
if (-not (Test-Path "$F\doc\carte_facade_r14.step")) { "ARRET : STEP de la carte facade absent" | Out-File $log -Append; exit 1 }
run 'sw_fermer_tout.py' 'x' 120
run 'sw_inter_r14.py' 'f' 1800
run 'sw_inter_r14.py' 'r' 900
run 'sw_interf_r14.py' 'coudees' 1800
run 'sw_interf_r14.py' 'droites' 1800
run 'sw_inter_r14.py' 'v' 900
run 'sw_inter_r14.py' 'w' 900
run 'v4_deplie2.py' 'x' 600          # developpes DXF et STEP des toles (trou de la vis avant du dessus deplace)
"FIN $(Get-Date)" | Out-File $log -Append
