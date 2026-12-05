# Pile r13 : USB-C de la PMP en facade. Pieces (prise GCT, Nano-Fit, faisceau) + reprises du capot et de la plaque de
# fond -> modele 3D de la prise dans la bibliotheque KiCad de la facade -> assemblage -> interferences -> vues.
# SolidWorks doit etre lance.
$O="C:\Users\amass\Desktop\Smart Knob Facade\Outils"; $V4="C:\Users\amass\Desktop\Smart Knob Facade\V4_Carte_facade"
$NAT="$V4\02_reconstruction"; $US="$V4\12_usb_c"; $F="C:\Users\amass\Desktop\Smart Knob Facade\KiCad_carte_facade"
$log="$O\..\_tmp\r13_log.txt"
"debut $(Get-Date)" | Out-File $log
Set-Location $O
function run($s, $a, $w){ & powershell -ExecutionPolicy Bypass -File "$O\run_bg2.ps1" -Script $s -WaitSec $w -Args2 $a 2>$null | Out-Null; "== $s $a" | Out-File $log -Append; Get-Content "$O\..\_tmp\$s.out.txt" -Encoding UTF8 | Out-File $log -Append }
if (-not (Get-Process sldworks -ErrorAction SilentlyContinue)) { "ARRET : SolidWorks n'est pas lance" | Out-File $log -Append; exit 1 }
New-Item -ItemType Directory -Force "$US\step","$US\logs" | Out-Null
foreach ($n in "Capot_Facade_Octo","Plaque_Fond_Octo") { if (-not (Test-Path "$NAT\${n}_avant_r13.SLDPRT")) { Copy-Item "$NAT\$n.SLDPRT" "$NAT\${n}_avant_r13.SLDPRT" } }
if (-not (Test-Path "$NAT\SmartKnob_KHEPRI_175_TDB_avant_r13.SLDASM")) { Copy-Item "$NAT\SmartKnob_KHEPRI_175_TDB.SLDASM" "$NAT\SmartKnob_KHEPRI_175_TDB_avant_r13.SLDASM" }
run 'sw_fermer_tout.py' 'x' 120
run 'sw_usbc_r13.py' 'm' 900
if (-not (Test-Path "$US\step\GCT_USB4725_encombrement.step")) { "ARRET : STEP de la prise absent" | Out-File $log -Append; exit 1 }
New-Item -ItemType Directory -Force "$F\lib\usbc.3dshapes" | Out-Null
Copy-Item "$US\step\GCT_USB4725_encombrement.step" "$F\lib\usbc.3dshapes\GCT_USB4725_encombrement.step" -Force
run 'sw_fermer_tout.py' 'x' 120
run 'sw_usbc_r13.py' 'r' 900
run 'sw_interf_r13.py' 'coudees' 1800
run 'sw_interf_r13.py' 'droites' 1800
run 'sw_usbc_r13.py' 'v' 900
"FIN $(Get-Date)" | Out-File $log -Append
