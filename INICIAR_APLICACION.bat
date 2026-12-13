@echo off
setlocal EnableExtensions
cd /d "%~dp0"
set "ENV_PY="
if exist ".runtime_env_path.txt" set /p ENV_PY=<".runtime_env_path.txt"
if not defined ENV_PY if exist ".venv\Scripts\python.exe" set "ENV_PY=%CD%\.venv\Scripts\python.exe"
if not defined ENV_PY if exist "%LOCALAPPDATA%\FinanzasFamiliares\venv\Scripts\python.exe" set "ENV_PY=%LOCALAPPDATA%\FinanzasFamiliares\venv\Scripts\python.exe"
if not exist "%ENV_PY%" (
    echo [INFO] No se encontro un entorno configurado. Se ejecutara la preparacion incremental.
    call INSTALAR_Y_ABRIR.bat
    exit /b
)
start "" cmd /c "timeout /t 3 /nobreak >nul & start http://127.0.0.1:8501"
"%ENV_PY%" -m streamlit run app.py --server.address 127.0.0.1 --server.port 8501 --server.headless true --browser.gatherUsageStats false
if errorlevel 1 pause

