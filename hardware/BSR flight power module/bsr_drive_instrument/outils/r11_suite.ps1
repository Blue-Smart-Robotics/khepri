$O="C:\Users\amass\Desktop\Smart Knob Facade\Outils"; Set-Location $O; $log="$O\..\_tmp\r11_log.txt"
function run($s, $a, $w){ & powershell -ExecutionPolicy Bypass -File "$O\run_bg2.ps1" -Script $s -WaitSec $w -Args2 $a 2>$null | Out-Null; "== $s $a" | Out-File $log -Append; Get-Content "$O\..\_tmp\$s.out.txt" -Encoding UTF8 | Out-File $log -Append }
"reprise r11 (dissipateur 4e) $(Get-Date)" | Out-File $log -Append
run 'sw_interf_r11.py' 'coudees' 1800
run 'sw_interf_r11.py' 'droites' 1800
run 'sw_pile_r11.py' 'v' 900
"FIN r11b $(Get-Date)" | Out-File $log -Append
