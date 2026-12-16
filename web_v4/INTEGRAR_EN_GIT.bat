@echo off
setlocal
cd /d "%~dp0"
call "%~dp0deploy\INTEGRAR_EN_GIT.bat"
exit /b %ERRORLEVEL%
