@echo off
rem Arma build\exe\nier-replicant-esp-install.exe: el instalador en un solo archivo, sin Python.
rem Se ejecuta en Windows y necesita Python 3 solo para armarlo (py -3).
rem PyInstaller y cryptography van en un entorno aparte, en %TEMP%\nier-replicant-build.
chcp 65001 >nul
pushd "%~dp0.."
set "ROOT=%CD%"
set "WORK=%TEMP%\nier-replicant-build"
set "VENV=%WORK%\venv"
if not exist "%VENV%\Scripts\python.exe" (
    py -3 -m venv "%VENV%" || goto :error
)
"%VENV%\Scripts\python.exe" -m pip install --quiet --disable-pip-version-check --upgrade pyinstaller cryptography || goto :error
"%VENV%\Scripts\python.exe" -m PyInstaller --noconfirm --clean --onefile --console ^
    --name nier-replicant-esp-install ^
    --paths "%ROOT%\tools" ^
    --hidden-import adapter ^
    --hidden-import cpk ^
    --hidden-import iso ^
    --hidden-import sdat ^
    --add-data "%ROOT%\translation;translation" ^
    --distpath "%ROOT%\build\exe" ^
    --workpath "%WORK%\work" ^
    --specpath "%WORK%" ^
    "%ROOT%\install.py" || goto :error
popd
echo.
echo Listo: build\exe\nier-replicant-esp-install.exe
exit /b 0

:error
popd
echo.
echo No se pudo armar el .exe.
exit /b 1
