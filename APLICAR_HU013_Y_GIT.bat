@echo off
setlocal
cd /d "%~dp0"
echo =============================================
echo HU-013 - ACTUALIZACION AUTOMATICA Y GIT
 echo =============================================
where py >nul 2>&1
if not errorlevel 1 (
 py -3 "%~dp0aplicar_hu013.py"
) else (
 python "%~dp0aplicar_hu013.py"
)
set "RESULT=%ERRORLEVEL%"
if not "%RESULT%"=="0" echo [ERROR] Actualizacion incompleta. Revise el mensaje anterior. No se publico una version fallida.
if "%RESULT%"=="0" echo [OK] Actualizacion finalizada. Revise la rama HU-013 en GitHub.
echo.
pause
exit /b %RESULT%
