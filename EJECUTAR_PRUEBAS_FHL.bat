@echo off
setlocal EnableDelayedExpansion
cd /d "%~dp0"

rem HU-012: reutilizar ambiente persistente. Si no existe el archivo local,
rem buscar primero la ubicacion estandar de FinanzasFamiliares.
set "PYTHON="
if exist ".runtime_env_path.txt" set /p PYTHON=<.runtime_env_path.txt
if not defined PYTHON set "PYTHON=%LOCALAPPDATA%\FinanzasFamiliares\venv\Scripts\python.exe"

if not exist "%PYTHON%" (
  echo [ERROR] No se encontro el ambiente Python persistente.
  echo Ruta verificada: %PYTHON%
  echo Ejecute INSTALAR_Y_ABRIR.bat una sola vez o corrija .runtime_env_path.txt.
  exit /b 1
)

rem Reconstruir el archivo local si falta. Git lo ignora.
if not exist ".runtime_env_path.txt" (
  >".runtime_env_path.txt" echo %PYTHON%
  echo [OK] Se reconstruyo .runtime_env_path.txt
)

set REPORT=resultado_pruebas_actual.txt
set TOTAL=0
set PASS=0
set FAIL=0
>"%REPORT%" echo FHL - PRUEBAS COMPLETAS
>>"%REPORT%" echo Python: %PYTHON%
for /f "delims=" %%G in ('git branch --show-current') do >>"%REPORT%" echo Rama: %%G

for %%T in (tests\test_*.py) do (
  set /a TOTAL+=1
  echo [!TOTAL!] %%T
  >>"%REPORT%" echo ===== %%T =====
  "%PYTHON%" "%%T" >>"%REPORT%" 2>&1
  if errorlevel 1 (
    set /a FAIL+=1
    echo [FALLIDA] %%T
  ) else (
    set /a PASS+=1
    echo [APROBADA] %%T
  )
)

echo Total: !TOTAL!
echo Aprobadas: !PASS!
echo Fallidas: !FAIL!
>>"%REPORT%" echo Total: !TOTAL!
>>"%REPORT%" echo Aprobadas: !PASS!
>>"%REPORT%" echo Fallidas: !FAIL!
if not "!FAIL!"=="0" exit /b 1
exit /b 0
