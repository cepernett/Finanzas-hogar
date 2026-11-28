@echo off
setlocal EnableExtensions
cd /d "%~dp0"
title Finanzas Familiares - Seleccionar entorno anterior

echo Seleccione el archivo python.exe ubicado dentro de:
echo .venv\Scripts\python.exe de una version anterior.
echo.
for /f "usebackq delims=" %%I in (`powershell -NoProfile -Command "Add-Type -AssemblyName System.Windows.Forms; $d=New-Object System.Windows.Forms.OpenFileDialog; $d.Filter='Python del entorno|python.exe'; $d.Title='Seleccione .venv\Scripts\python.exe'; if($d.ShowDialog() -eq 'OK'){ $d.FileName }"`) do set "ENV_PY=%%I"
if not defined ENV_PY (
    echo [INFO] No se selecciono ningun archivo.
    pause
    exit /b 1
)
if not exist "%ENV_PY%" (
    echo [ERROR] La ruta seleccionada no existe.
    pause
    exit /b 1
)
>".runtime_env_path.txt" echo %ENV_PY%
echo [OK] Entorno registrado: %ENV_PY%
echo Ahora ejecute INSTALAR_Y_ABRIR.bat.
pause
