$B="C:\Users\amass\Desktop\Smart Knob Facade\BSR_Drive_KiCad"; $O="C:\Users\amass\Desktop\Smart Knob Facade\Outils"
& powershell -ExecutionPolicy Bypass -File "$B\pile_r08p.ps1"
Set-Location $O
& powershell -ExecutionPolicy Bypass -File "$O\r08g_sw.ps1"
& powershell -ExecutionPolicy Bypass -File "$O\run_bg2.ps1" -Script 'sw_pile_r08.py' -WaitSec 1500 -Args2 'c' 2>$null | Out-Null
Copy-Item "$O\..\_tmp\sw_pile_r08.py.out.txt" "$O\..\_tmp\interferences_r08_final.txt" -Force
