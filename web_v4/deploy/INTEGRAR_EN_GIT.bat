@echo off
setlocal
cd /d "%~dp0"
where py >nul 2>&1
if not errorlevel 1 (py -3 "%~dp0integrar_git.py") else (python "%~dp0integrar_git.py")
set "RC=%ERRORLEVEL%"
if "%RC%"=="0" (echo [OK] Rama de integracion preparada.) else (echo [ERROR] Sin publicacion. Revise INFORME_GIT_V4.txt.)
pause
exit /b %RC%
