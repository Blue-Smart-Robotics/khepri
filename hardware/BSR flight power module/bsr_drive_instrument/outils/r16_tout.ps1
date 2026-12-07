# Pile r16 : USB de facade. STEP KiCad des cartes facade, controle et BSR Drive -> SolidWorks (cartes remplacees, plaque de
# fond reprise pour J101 GH 14, faisceau USB-C a 4 fils, cable GH 4 J30 -> J29) -> interferences -> vues.
# SolidWorks doit etre lance avec l'assemblage SmartKnob_KHEPRI_175_TDB.
$B = "C:\Users\amass\Desktop\Smart Knob Facade"; $O = "$B\Outils"; $V4 = "$B\V4_Carte_facade"; $NAT = "$V4\02_reconstruction"
$K = "C:\Users\amass\AppData\Local\Programs\KiCad\9.0\bin"; $KS = "$B\BSR_Drive_KiCad"; $F = "$B\KiCad_carte_facade"
$log = "$B\_tmp\r16_log.txt"
"debut $(Get-Date)" | Out-File $log
function run($s, $a, $w){ & powershell -ExecutionPolicy Bypass -File "$O\run_bg2.ps1" -Script $s -WaitSec $w -Args2 $a 2>$null | Out-Null; "== $s $a" | Out-File $log -Append; Get-Content "$B\_tmp\$s.out.txt" -Encoding UTF8 | Out-File $log -Append }
function stepk([string]$pcb, [string]$out, [string[]]$opts, [string]$old, [string]$new) {
  $al = @('pcb','export','step','--force','--subst-models') + @($opts | Where-Object { $_ }) + @('-o', "`"$out`"", "`"$pcb`"")
  $p = Start-Process -FilePath "$K\kicad-cli.exe" -ArgumentList $al -WindowStyle Hidden -PassThru; $p.WaitForExit(900000) | Out-Null
  if (-not (Test-Path $out)) { "ARRET : STEP absent $out" | Out-File $log -Append; exit 1 }
  $t = [IO.File]::ReadAllText($out); $n = ([regex]::Matches($t, "'$old'")).Count
  $o2 = $out -replace '\.step$', 'b.step'; [IO.File]::WriteAllText($o2, $t.Replace("'$old'", "'$new'"))
  "STEP $o2 : $((Get-Item $o2).Length) octets, corps $old renomme x$n" | Out-File $log -Append
}
if (-not (Get-Process sldworks -ErrorAction SilentlyContinue)) { "ARRET : SolidWorks n'est pas lance" | Out-File $log -Append; exit 1 }
New-Item -ItemType Directory -Force "$KS\step_r16", "$KS\step", "$V4\09_pile_BSR\step", "$V4\09_pile_BSR\logs" | Out-Null
stepk -pcb "$F\carte_facade.kicad_pcb" -out "$F\doc\carte_facade_r16.step" -opts @('--user-origin','132.67x100mm') -old 'carte_facade_PCB' -new 'carte_facade_PCB_r16'
stepk -pcb "$KS\ctrl\e_dolly.kicad_pcb" -out "$KS\step_r16\Carte_controle_r16.step" -opts @('') -old 'e_dolly_PCB' -new 'e_dolly_PCB_r16'
stepk -pcb "$KS\bsr_drive_instrument.kicad_pcb" -out "$KS\step\bsr_drive_instrument_r16.step" -opts @('--user-origin','78.2511x130.0036mm','--no-dnp') -old 'bsr_drive_instrument_PCB' -new 'bsr_drive_instrument_PCB_r16'
# sauvegardes (une fois) puis remise a l'etat de depart des pieces reprises
if (-not (Test-Path "$NAT\Plaque_Fond_Octo_avant_r16.SLDPRT")) { Copy-Item "$NAT\Plaque_Fond_Octo.SLDPRT" "$NAT\Plaque_Fond_Octo_avant_r16.SLDPRT" }
if (-not (Test-Path "$V4\12_usb_c\Faisceau_USB_C_avant_r16.SLDPRT")) { Copy-Item "$V4\12_usb_c\Faisceau_USB_C.SLDPRT" "$V4\12_usb_c\Faisceau_USB_C_avant_r16.SLDPRT" }
if (-not (Test-Path "$NAT\SmartKnob_KHEPRI_175_TDB_avant_r16.SLDASM")) { Copy-Item "$NAT\SmartKnob_KHEPRI_175_TDB.SLDASM" "$NAT\SmartKnob_KHEPRI_175_TDB_avant_r16.SLDASM" }
run 'sw_fermer_tout.py' 'x' 120
Copy-Item "$NAT\Plaque_Fond_Octo_avant_r16.SLDPRT" "$NAT\Plaque_Fond_Octo.SLDPRT" -Force
"plaque de fond remise a l'etat d'avant r16" | Out-File $log -Append
run 'sw_usb_r16.py' 'a' 1800
run 'sw_usb_r16.py' 'd' 900
run 'sw_usb_r16.py' 'm' 900
run 'sw_usb_r16.py' 'b' 1500
run 'sw_interf_r16.py' 'coudees' 2400
run 'sw_interf_r16.py' 'droites' 2400
run 'sw_usb_r16.py' 'v' 1200
"FIN $(Get-Date)" | Out-File $log -Append
