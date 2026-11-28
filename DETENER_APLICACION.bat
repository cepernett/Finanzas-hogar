@echo off
powershell -NoProfile -Command "$p=Get-CimInstance Win32_Process | Where-Object {$_.CommandLine -match 'streamlit run app.py'}; $p | ForEach-Object {Stop-Process -Id $_.ProcessId -Force}"
pause
