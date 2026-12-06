# Pile r15b : nappe de la dalle 1,64" d apres la vraie dalle (queue en Z seule). Nappe + reprises de la dalle et du
# capot -> assemblage -> interferences -> vues. SolidWorks doit etre lance.
$O="C:\Users\amass\Desktop\Smart Knob Facade\Outils"; $V4="C:\Users\amass\Desktop\Smart Knob Facade\V4_Carte_facade"
$NAT="$V4\02_reconstruction"; $D164="$V4\04_ecran_1.64\dalle_PCB"
$log="$O\..\_tmp\r15b_log.txt"
"debut $(Get-Date)" | Out-File $log
Set-Location $O
function run($s, $a, $w){ & powershell -ExecutionPolicy Bypass -File "$O\run_bg2.ps1" -Script $s -WaitSec $w -Args2 $a 2>$null | Out-Null; "== $s $a" | Out-File $log -Append; Get-Content "$O\..\_tmp\$s.out.txt" -Encoding UTF8 | Out-File $log -Append }
if (-not (Get-Process sldworks -ErrorAction SilentlyContinue)) { "ARRET : SolidWorks n'est pas lance" | Out-File $log -Append; exit 1 }
if (-not (Test-Path "$D164\MS-DO0164FMST02_avant_r15.SLDPRT")) { Copy-Item "$D164\MS-DO0164FMST02.SLDPRT" "$D164\MS-DO0164FMST02_avant_r15.SLDPRT" }
if (-not (Test-Path "$NAT\Capot_Facade_Octo_avant_r15.SLDPRT")) { Copy-Item "$NAT\Capot_Facade_Octo.SLDPRT" "$NAT\Capot_Facade_Octo_avant_r15.SLDPRT" }
if (-not (Test-Path "$NAT\SmartKnob_KHEPRI_175_TDB_avant_r15.SLDASM")) { Copy-Item "$NAT\SmartKnob_KHEPRI_175_TDB.SLDASM" "$NAT\SmartKnob_KHEPRI_175_TDB_avant_r15.SLDASM" }
run 'sw_fermer_tout.py' 'x' 120
run 'sw_nappe_r15b.py' 'm' 900
run 'sw_fermer_tout.py' 'x' 120
run 'sw_nappe_r15b.py' 'r' 900
run 'sw_interf_r15b.py' 'coudees' 1800
run 'sw_interf_r15b.py' 'droites' 1800
run 'sw_nappe_r15b.py' 'v' 1500
"FIN $(Get-Date)" | Out-File $log -Append
