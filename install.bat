@echo off
rem Instalador de la traduccion al espanol de NieR Replicant (PS3, necesita Python 3 y cryptography).
chcp 65001 >nul
pushd "%~dp0"
where py >nul 2>nul
if %errorlevel%==0 (py -3 install.py %*) else (python install.py %*)
popd
pause
