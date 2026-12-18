@echo off
rem Gera um executavel unico "PSVR no PC.exe" na pasta dist.
rem Precisa de Python 3 e de internet para instalar o PyInstaller.
setlocal
cd /d "%~dp0"

py -3 -m pip install --upgrade pyinstaller || goto :erro
py -3 -m PyInstaller --noconfirm --onefile --windowed --name "PSVR no PC" --add-data "web;web" psvr_pc.py || goto :erro

echo.
echo Pronto. O executavel esta em dist\PSVR no PC.exe
goto :fim

:erro
echo Falhou a criacao do executavel.
:fim
endlocal
pause
