@echo off
setlocal EnableExtensions EnableDelayedExpansion
cd /d "%~dp0"
title Finanzas Familiares - Preparacion incremental

set "ENV_PY="
set "ENV_SOURCE="
set "POINTER=.runtime_env_path.txt"
set "SHARED_ENV=%LOCALAPPDATA%\FinanzasFamiliares\venv"

rem 1. Ruta registrada previamente para esta copia.
if exist "%POINTER%" (
    set /p ENV_PY=<"%POINTER%"
    if exist "!ENV_PY!" (
        set "ENV_SOURCE=registrado"
    ) else (
        set "ENV_PY="
    )
)

rem 2. Entorno local de esta version.
if not defined ENV_PY if exist ".venv\Scripts\python.exe" (
    for %%I in (".venv\Scripts\python.exe") do set "ENV_PY=%%~fI"
    set "ENV_SOURCE=local"
)

rem 3. Entorno compartido persistente.
if not defined ENV_PY if exist "%SHARED_ENV%\Scripts\python.exe" (
    set "ENV_PY=%SHARED_ENV%\Scripts\python.exe"
    set "ENV_SOURCE=compartido"
)

rem 4. Buscar cualquier .venv util dentro de Descargas, incluido V72 y otras versiones.
if not defined ENV_PY (
    for /f "usebackq delims=" %%I in (`where /r "%USERPROFILE%\Downloads" python.exe 2^>nul ^| findstr /i /r "\\.venv\\Scripts\\python.exe$"`) do (
        if not defined ENV_PY (
            set "ENV_PY=%%I"
            set "ENV_SOURCE=version anterior"
        )
    )
)

rem 5. Crear entorno compartido solo si no existe ninguno reutilizable.
if not defined ENV_PY (
    set "PY_CMD="
    where py >nul 2>&1 && set "PY_CMD=py -3"
    if not defined PY_CMD where python >nul 2>&1 && set "PY_CMD=python"
    if not defined PY_CMD (
        echo [ERROR] No se encontro Python. Instale Python 3.11 o superior.
        pause
        exit /b 1
    )

    echo [INFO] No se encontro un entorno reutilizable.
    echo [INFO] Creando entorno compartido en: %SHARED_ENV%
    if exist "%SHARED_ENV%" rmdir /s /q "%SHARED_ENV%"
    if not exist "%LOCALAPPDATA%\FinanzasFamiliares" mkdir "%LOCALAPPDATA%\FinanzasFamiliares"
    !PY_CMD! -m venv "%SHARED_ENV%"
    if errorlevel 1 (
        echo [ERROR] No fue posible crear el entorno compartido con !PY_CMD!.
        pause
        exit /b 1
    )
    set "ENV_PY=%SHARED_ENV%\Scripts\python.exe"
    set "ENV_SOURCE=nuevo compartido"
)

if not exist "!ENV_PY!" (
    echo [ERROR] El ejecutable seleccionado no existe: !ENV_PY!
    pause
    exit /b 1
)

>"%POINTER%" echo !ENV_PY!
echo [INFO] Entorno seleccionado: !ENV_SOURCE!
echo [INFO] Python: !ENV_PY!

rem pip conserva lo satisfecho e instala o actualiza solo lo faltante o incompatible.
"!ENV_PY!" -m pip install --disable-pip-version-check -r requirements.txt
if errorlevel 1 (
    echo [ERROR] Fallo la validacion incremental de dependencias.
    pause
    exit /b 1
)

"!ENV_PY!" tests\test_regression.py || (pause & exit /b 1)
"!ENV_PY!" tests\test_document_approval.py || (pause & exit /b 1)
"!ENV_PY!" tests\test_requested_corrections.py || (pause & exit /b 1)
"!ENV_PY!" tests\test_budget_upload_regression.py || (pause & exit /b 1)
"!ENV_PY!" tests\test_full_evolution.py || (pause & exit /b 1)
"!ENV_PY!" tests\test_form_import_duplicates.py || (pause & exit /b 1)
"!ENV_PY!" tests\test_financial_table_types.py || (pause & exit /b 1)
"!ENV_PY!" tests\test_form_real_workbook.py || (pause & exit /b 1)
"!ENV_PY!" tests\test_reset_service.py || (pause & exit /b 1)
"!ENV_PY!" tests\test_balance_reconciliation.py || (pause & exit /b 1)
"!ENV_PY!" tests\test_same_day_order.py || (pause & exit /b 1)
call INICIAR_APLICACION.bat
