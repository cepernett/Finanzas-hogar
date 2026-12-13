@echo off
setlocal
cd /d "%~dp0"
if exist "modules\comparar_versiones.py" del /q "modules\comparar_versiones.py"
if exist "services\version_compare.py" del /q "services\version_compare.py"
echo [OK] Modulo Comparar versiones retirado.
echo [INFO] Ejecute EJECUTAR_PRUEBAS_FHL.bat. Se esperan 17 pruebas.
exit /b 0
