@echo off
setlocal
cd /d "%~dp0"

where py >nul 2>nul
if %errorlevel%==0 (
  py -3 "%~dp0psvr_pc.py" %*
  goto :fim
)

where python >nul 2>nul
if %errorlevel%==0 (
  python "%~dp0psvr_pc.py" %*
  goto :fim
)

echo Python 3 nao foi encontrado.
echo Instala o Python 3 em https://www.python.org/downloads/ e marca "Add python.exe to PATH".
pause

:fim
endlocal
