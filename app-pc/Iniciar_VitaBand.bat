@echo off
setlocal
cd /d "%~dp0"
title VitaBand

if exist ".venv\Scripts\python.exe" goto comprobar

where py >nul 2>nul && (set PY=py -3) || (set PY=python)
%PY% --version >nul 2>nul
if errorlevel 1 (
  echo No se encuentra Python 3.10 o superior.
  echo Instalalo desde https://www.python.org/downloads/ marcando "Add python.exe to PATH" y vuelve a abrir este archivo.
  pause
  exit /b 1
)
echo Primera vez: creando el entorno de VitaBand ^(unos minutos, necesita internet^)...
%PY% -m venv .venv || goto error
".venv\Scripts\python.exe" -m pip install --upgrade pip --quiet
".venv\Scripts\python.exe" -m pip install -r requirements.txt || goto error

:comprobar
rem main.py comprueba por su cuenta si falta algun paquete y lo instala antes de arrancar
".venv\Scripts\python.exe" main.py
if errorlevel 1 (
  echo.
  echo VitaBand se ha cerrado con un error. Si persiste, revisa crash.log y tu conexion a internet.
  pause
)
exit /b 0

:error
echo.
echo Algo ha fallado en la instalacion. Revisa tu conexion y vuelve a abrir este archivo.
if exist ".venv" rmdir /s /q ".venv"
pause
exit /b 1
