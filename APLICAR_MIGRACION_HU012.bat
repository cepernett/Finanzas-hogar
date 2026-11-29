@echo off
setlocal EnableDelayedExpansion
cd /d "%~dp0"

set "PYTHON="
if exist ".runtime_env_path.txt" set /p PYTHON=<.runtime_env_path.txt
if not defined PYTHON set "PYTHON=%LOCALAPPDATA%\FinanzasFamiliares\venv\Scripts\python.exe"
if not exist "%PYTHON%" (
  echo [ERROR] No se encontro Python: %PYTHON%
  exit /b 1
)
if not exist "database\finanzas.db" (
  echo [ERROR] No existe database\finanzas.db
  exit /b 1
)

echo ============================================================
echo HU-012 - MIGRACION CONTROLADA
 echo ============================================================
echo [1/4] Ejecutando pruebas previas...
call EJECUTAR_PRUEBAS_FHL.bat
if errorlevel 1 (
  echo [ERROR] Las pruebas previas fallaron. No se modifico la base.
  exit /b 1
)

echo [2/4] Aplicando migracion aditiva con respaldo automatico...
"%PYTHON%" migrations\001_hu012_multicurrency.py database\finanzas.db
if errorlevel 1 (
  echo [ERROR] La migracion fallo. Revise el mensaje anterior y conserve el respaldo.
  exit /b 1
)

echo [3/4] Verificando integridad, tablas y registro de version...
"%PYTHON%" VERIFICAR_MIGRACION_HU012.py
if errorlevel 1 (
  echo [ERROR] La verificacion posterior fallo. No haga commit.
  exit /b 1
)

echo [4/4] Ejecutando pruebas posteriores...
call EJECUTAR_PRUEBAS_FHL.bat
if errorlevel 1 (
  echo [ERROR] Las pruebas posteriores fallaron. No haga commit.
  exit /b 1
)

echo ============================================================
echo [OK] MIGRACION HU-012 COMPLETADA Y VERIFICADA
 echo Pruebas esperadas: 14 aprobadas, 0 fallidas.
echo Revise el nombre del respaldo mostrado por la migracion.
echo ============================================================
exit /b 0
