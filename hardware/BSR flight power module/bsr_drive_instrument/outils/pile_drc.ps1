$D="C:\Users\amass\Desktop\Smart Knob Facade\BSR_Drive_KiCad"; Set-Location $D; $K="C:\Users\amass\AppData\Local\Programs\KiCad\9.0\bin"
$log="$D\pile_drc_log.txt"; "debut" | Out-File $log
function drc($pcb, $out){ $p=Start-Process -FilePath "$K\kicad-cli.exe" -ArgumentList 'pcb','drc','--format','json','--severity-all','-o',$out,$pcb -WindowStyle Hidden -PassThru; $p.WaitForExit(200000) | Out-Null; $d=Get-Content $out -Raw | ConvertFrom-Json; "$pcb : violations $($d.violations.Count) non connectes $($d.unconnected_items.Count)" | Out-File $log -Append }
drc 'bsr_drive_instrument.kicad_pcb' 'drc_r06.json'
drc 'ctrl\e_dolly.kicad_pcb' 'ctrl\drc_ctrl_pile.json'
Copy-Item ctrl\e_dolly.kicad_pcb ctrl\e_dolly_rempli.kicad_pcb -Force
& powershell -ExecutionPolicy Bypass -File "$D\run_kpy.ps1" -Script 'ctrl\ctrl_pile_c.py' -Args2 'ctrl\e_dolly_rempli.kicad_pcb' -Max 200 2>&1 | Out-String | Out-File $log -Append
drc 'ctrl\e_dolly_rempli.kicad_pcb' 'ctrl\drc_ctrl_rempli.json'
"FIN" | Out-File $log -Append
