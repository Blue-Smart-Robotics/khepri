$D="C:\Users\amass\Desktop\Smart Knob Facade\BSR_Drive_KiCad"; Set-Location $D; $K="C:\Users\amass\AppData\Local\Programs\KiCad\9.0\bin"
$log="$D\r08c_log.txt"; "debut $(Get-Date)" | Out-File $log
Copy-Item ctrl\e_dolly_r07.kicad_pcb ctrl\e_dolly.kicad_pcb -Force
foreach($a in @(@('ctrl\ctrl_r08_a.py','ctrl\e_dolly.kicad_pcb'),@('ctrl\ctrl_r08_b.py','ctrl\e_dolly.kicad_pcb'),@('r07_degage.py','ctrl\e_dolly.kicad_pcb'))){
  "== $($a[0]) $($a[1])" | Out-File $log -Append
  & powershell -ExecutionPolicy Bypass -File "$D\run_kpy.ps1" -Script $a[0] -Args2 $a[1] -Max 200 2>&1 | Out-String | Out-File $log -Append
}
$p=Start-Process -FilePath "$K\kicad-cli.exe" -ArgumentList 'pcb','drc','--format','json','--severity-all','-o','ctrl\drc_ctrl_r08.json','ctrl\e_dolly.kicad_pcb' -WindowStyle Hidden -PassThru; $p.WaitForExit(300000) | Out-Null
$d=Get-Content ctrl\drc_ctrl_r08.json -Raw | ConvertFrom-Json; "ctrl : violations $($d.violations.Count) non connectes $($d.unconnected_items.Count)" | Out-File $log -Append
$p=Start-Process -FilePath "$K\kicad-cli.exe" -ArgumentList 'pcb','export','step','--force','--subst-models','-o','step_r08\Carte_controle_r08.step','ctrl\e_dolly.kicad_pcb' -WindowStyle Hidden -PassThru; $p.WaitForExit(600000) | Out-Null
"STEP : $((Get-Item step_r08\Carte_controle_r08.step).Length)" | Out-File $log -Append
"FIN $(Get-Date)" | Out-File $log -Append
