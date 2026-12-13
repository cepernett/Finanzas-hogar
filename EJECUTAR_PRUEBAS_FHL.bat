@echo off
setlocal EnableExtensions
cd /d "%~dp0"
set "ENV_PY=%FHL_PYTHON%"
if exist ".runtime_env_path.txt" set /p ENV_PY=<".runtime_env_path.txt"
if not defined ENV_PY if exist ".venv\Scripts\python.exe" set "ENV_PY=%CD%\.venv\Scripts\python.exe"
if not defined ENV_PY set "ENV_PY=%LOCALAPPDATA%\FinanzasFamiliares\venv\Scripts\python.exe"
if not exist "%ENV_PY%" (
 echo [ERROR] No se encontro Python existente: %ENV_PY%
 exit /b 1
)
"%ENV_PY%" runner_hu013.py
exit /b %ERRORLEVEL%
