$D="C:\Users\amass\Desktop\Smart Knob Facade\BSR_Drive_KiCad"; Set-Location $D; $K="C:\Users\amass\AppData\Local\Programs\KiCad\9.0\bin"
$log="$D\r07_log.txt"; "debut $(Get-Date)" | Out-File $log
if(-not (Test-Path pmp\pmp_khepri_avant_r07.kicad_pcb)){ Copy-Item pmp\pmp_khepri.kicad_pcb pmp\pmp_khepri_avant_r07.kicad_pcb }
Copy-Item bsr_drive_instrument_r05_sauv.kicad_pcb bsr_drive_instrument.kicad_pcb -Force
Copy-Item ctrl\e_dolly_avant_pile.kicad_pcb ctrl\e_dolly.kicad_pcb -Force
Copy-Item pmp\pmp_khepri_avant_r07.kicad_pcb pmp\pmp_khepri.kicad_pcb -Force
foreach($a in @(@('r07_pile.py','bsr_drive_instrument.kicad_pcb'),@('ctrl\ctrl_r07_a.py','ctrl\e_dolly.kicad_pcb'),@('r07_degage.py','ctrl\e_dolly.kicad_pcb'),@('pmp\pmp_r07_a.py','pmp\pmp_khepri.kicad_pcb'),@('r07_degage.py','pmp\pmp_khepri.kicad_pcb'))){
  "== $($a[0]) $($a[1])" | Out-File $log -Append
  & powershell -ExecutionPolicy Bypass -File "$D\run_kpy.ps1" -Script $a[0] -Args2 $a[1] -Max 200 2>&1 | Out-String | Out-File $log -Append
}
function drc($pcb, $out){ $p=Start-Process -FilePath "$K\kicad-cli.exe" -ArgumentList 'pcb','drc','--format','json','--severity-all','-o',$out,$pcb -WindowStyle Hidden -PassThru; $p.WaitForExit(300000) | Out-Null; $d=Get-Content $out -Raw | ConvertFrom-Json; "$pcb : violations $($d.violations.Count) non connectes $($d.unconnected_items.Count)" | Out-File $log -Append }
drc 'bsr_drive_instrument.kicad_pcb' 'drc_r07.json'
drc 'ctrl\e_dolly.kicad_pcb' 'ctrl\drc_ctrl_r07.json'
drc 'pmp\pmp_khepri.kicad_pcb' 'pmp\drc_pmp_r07.json'
Copy-Item ctrl\e_dolly.kicad_pcb ctrl\e_dolly_rempli.kicad_pcb -Force
& powershell -ExecutionPolicy Bypass -File "$D\run_kpy.ps1" -Script 'ctrl\ctrl_pile_c.py' -Args2 'ctrl\e_dolly_rempli.kicad_pcb' -Max 240 2>&1 | Out-String | Out-File $log -Append
drc 'ctrl\e_dolly_rempli.kicad_pcb' 'ctrl\drc_ctrl_r07_rempli.json'
New-Item -ItemType Directory -Force step_r07 | Out-Null
foreach($s in @(@('bsr_drive_instrument.kicad_pcb','step_r07\BSR_Drive_r07.step'),@('ctrl\e_dolly.kicad_pcb','step_r07\Carte_controle_r07.step'),@('pmp\pmp_khepri.kicad_pcb','step_r07\PMP_r07.step'))){
  $p=Start-Process -FilePath "$K\kicad-cli.exe" -ArgumentList 'pcb','export','step','--force','--subst-models','-o',$s[1],$s[0] -WindowStyle Hidden -PassThru -RedirectStandardOutput "$D\step_out.txt"; $p.WaitForExit(600000) | Out-Null
  "STEP $($s[1]) : $((Get-Item $s[1] -ErrorAction SilentlyContinue).Length) octets" | Out-File $log -Append
}
"FIN $(Get-Date)" | Out-File $log -Append
