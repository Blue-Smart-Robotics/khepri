# Boucle KiCad -> STEP (repere Altium : origine en bas a gauche du PCB) ; usage : boucle_step.ps1 r01
param([string]$Rev)
$K="C:\Users\amass\AppData\Local\Programs\KiCad\9.0\bin"; $D="C:\Users\amass\Desktop\Smart Knob Facade\BSR_Drive_KiCad"
$p=Start-Process -FilePath "$K\kicad-cli.exe" -ArgumentList 'pcb','export','step','--user-origin','78.2511x130.0036mm','--subst-models','--no-dnp','--force','-o',"step\bsr_drive_instrument_$Rev.step",'bsr_drive_instrument.kicad_pcb' -WorkingDirectory $D -RedirectStandardOutput "$D\step.out.txt" -RedirectStandardError "$D\step.err.txt" -WindowStyle Hidden -PassThru
$p.WaitForExit(120000) | Out-Null
Get-Content "$D\step.out.txt","$D\step.err.txt" | Select-String "created|No model|Cannot|rror" | % { $_.Line } | Select -Last 12
Get-Item "$D\step\bsr_drive_instrument_$Rev.step" | select Name,Length
