$D="C:\Users\amass\Desktop\Smart Knob Facade\BSR_Drive_KiCad"; Set-Location $D; $K="C:\Users\amass\AppData\Local\Programs\KiCad\9.0\bin"
$log="$D\r08p_log.txt"; "debut $(Get-Date)" | Out-File $log
foreach($a in @(@('pmp\pmp_r08_e.py','pmp\pmp_khepri.kicad_pcb'),@('r07_degage.py','pmp\pmp_khepri.kicad_pcb'),@('ctrl\ctrl_r08_e.py','ctrl\e_dolly.kicad_pcb'),@('r07_degage.py','ctrl\e_dolly.kicad_pcb'),@('polarite.py','ctrl\e_dolly.kicad_pcb'),@('polarite.py','pmp\pmp_khepri.kicad_pcb'))){
  "== $($a[0]) $($a[1])" | Out-File $log -Append
  & powershell -ExecutionPolicy Bypass -File "$D\run_kpy.ps1" -Script $a[0] -Args2 $a[1] -Max 200 2>&1 | Out-String | Out-File $log -Append
}
function drc($pcb, $out){ $p=Start-Process -FilePath "$K\kicad-cli.exe" -ArgumentList 'pcb','drc','--format','json','--severity-all','-o',$out,$pcb -WindowStyle Hidden -PassThru; $p.WaitForExit(300000) | Out-Null; $d=Get-Content $out -Raw | ConvertFrom-Json; "$pcb : violations $($d.violations.Count) non connectes $($d.unconnected_items.Count)" | Out-File $log -Append }
drc 'ctrl\e_dolly.kicad_pcb' 'ctrl\drc_ctrl_r08.json'
drc 'pmp\pmp_khepri.kicad_pcb' 'pmp\drc_pmp_r08.json'
foreach($s in @(@('ctrl\e_dolly.kicad_pcb','step_r08\Carte_controle_r08.step'),@('pmp\pmp_khepri.kicad_pcb','step_r08\PMP_r08.step'))){
  $p=Start-Process -FilePath "$K\kicad-cli.exe" -ArgumentList 'pcb','export','step','--force','--subst-models','-o',$s[1],$s[0] -WindowStyle Hidden -PassThru; $p.WaitForExit(900000) | Out-Null
  "STEP $($s[1]) : $((Get-Item $s[1]).Length)" | Out-File $log -Append
}
"FIN $(Get-Date)" | Out-File $log -Append
