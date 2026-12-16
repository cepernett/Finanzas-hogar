@echo off
setlocal
cd /d "%~dp0"
where py >nul 2>&1
if not errorlevel 1 (py -3 "%~dp0iniciar.py") else (python "%~dp0iniciar.py")
set "RC=%ERRORLEVEL%"
if not "%RC%"=="0" echo [ERROR] V4 no pudo iniciar. Revise el mensaje anterior.
pause
exit /b %RC%
