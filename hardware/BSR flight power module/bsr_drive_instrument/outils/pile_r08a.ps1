$D="C:\Users\amass\Desktop\Smart Knob Facade\BSR_Drive_KiCad"; Set-Location $D
$log="$D\r08a_log.txt"; "debut $(Get-Date)" | Out-File $log
Copy-Item ctrl\e_dolly_r07.kicad_pcb ctrl\e_dolly.kicad_pcb -Force
Copy-Item pmp\pmp_khepri_r07.kicad_pcb pmp\pmp_khepri.kicad_pcb -Force
foreach($a in @(@('ctrl\ctrl_r08_a.py','ctrl\e_dolly.kicad_pcb'),@('pmp\pmp_r08_a.py','pmp\pmp_khepri.kicad_pcb'),@('r05_export.py','pmp\pmp_khepri.kicad_pcb'))){
  "== $($a[0]) $($a[1])" | Out-File $log -Append
  & powershell -ExecutionPolicy Bypass -File "$D\run_kpy.ps1" -Script $a[0] -Args2 $a[1] -Max 200 2>&1 | Out-String | Out-File $log -Append
}
if (Test-Path geom_r04.json) { Move-Item geom_r04.json geom_pmp_r08.json -Force }
"FIN $(Get-Date)" | Out-File $log -Append
