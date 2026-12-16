@echo off
setlocal
cd /d "%~dp0"
where py >nul 2>&1
if not errorlevel 1 (py -3 -m unittest discover -s tests -v > resultado_pruebas_v4.txt 2>&1) else (python -m unittest discover -s tests -v > resultado_pruebas_v4.txt 2>&1)
type resultado_pruebas_v4.txt
pause
