$D="C:\Users\amass\Desktop\Smart Knob Facade\BSR_Drive_KiCad"; Set-Location $D; $K="C:\Users\amass\AppData\Local\Programs\KiCad\9.0\bin"
$log="$D\r08m_log.txt"; "debut $(Get-Date)" | Out-File $log
Copy-Item ctrl\e_dolly.kicad_pcb ctrl\e_dolly_avant_modeles.kicad_pcb -Force; Copy-Item pmp\pmp_khepri.kicad_pcb pmp\pmp_khepri_avant_modeles.kicad_pcb -Force
foreach($a in @(@('modeles_r08.py','ctrl\e_dolly.kicad_pcb'),@('modeles_r08.py','pmp\pmp_khepri.kicad_pcb'),@('inv_models.py','ctrl\e_dolly.kicad_pcb'),@('inv_models.py','pmp\pmp_khepri.kicad_pcb'))){
  "== $($a[0]) $($a[1])" | Out-File $log -Append
  & powershell -ExecutionPolicy Bypass -File "$D\run_kpy.ps1" -Script $a[0] -Args2 $a[1] -Max 200 2>&1 | Out-String | Out-File $log -Append
}
foreach($s in @(@('ctrl\e_dolly.kicad_pcb','step_r08\Carte_controle_r08.step'),@('pmp\pmp_khepri.kicad_pcb','step_r08\PMP_r08.step'))){
  $p=Start-Process -FilePath "$K\kicad-cli.exe" -ArgumentList 'pcb','export','step','--force','--subst-models','-o',$s[1],$s[0] -WindowStyle Hidden -PassThru -RedirectStandardError "$D\step_err.txt"; $p.WaitForExit(900000) | Out-Null
  "STEP $($s[1]) : $((Get-Item $s[1]).Length)" | Out-File $log -Append; Get-Content "$D\step_err.txt" | Select-String -Pattern 'not found|introuvable|Could not' | select -First 10 | Out-File $log -Append
}
"FIN $(Get-Date)" | Out-File $log -Append
