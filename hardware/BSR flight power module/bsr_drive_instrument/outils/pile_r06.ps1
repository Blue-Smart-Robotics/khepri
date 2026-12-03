# r06 : BSR Drive (J30 2x10) puis carte de controle (J17 2x10), sans boite de dialogue bloquante
$D="C:\Users\amass\Desktop\Smart Knob Facade\BSR_Drive_KiCad"; Set-Location $D
Copy-Item bsr_drive_instrument_r05_sauv.kicad_pcb bsr_drive_instrument.kicad_pcb -Force
Copy-Item ctrl\e_dolly_avant_pile.kicad_pcb ctrl\e_dolly.kicad_pcb -Force
$log="$D\pile_log.txt"; "debut" | Out-File $log
foreach($a in @(@('r06_pile.py','bsr_drive_instrument.kicad_pcb'),@('r06_pile_fill.py','bsr_drive_instrument.kicad_pcb'),@('ctrl\ctrl_pile_a.py','ctrl\e_dolly.kicad_pcb'),@('ctrl\ctrl_pile_b.py','ctrl\e_dolly.kicad_pcb'))){
  "== $($a[0])" | Out-File $log -Append
  & powershell -ExecutionPolicy Bypass -File "$D\run_kpy.ps1" -Script $a[0] -Args2 $a[1] -Max 150 2>&1 | Out-String | Out-File $log -Append
}
"FIN" | Out-File $log -Append
