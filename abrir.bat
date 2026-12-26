@echo off
rem Prepara o ambiente na primeira vez e abre o Ouvido.
cd /d "%~dp0"
set "PY=.venv\Scripts\python.exe"
"%PY%" -c "import shazamio, pyaudiowpatch, PySide6" >nul 2>&1 && goto abrir
where py >nul 2>&1 && (py -3 -m venv .venv) || (python -m venv .venv)
"%PY%" -m pip install -q -r requirements.txt || goto erro
:abrir
"%PY%" app.py %*
if errorlevel 1 goto erro
exit /b 0
:erro
echo.
echo Algo falhou. Confira se o Python 3.11 ou mais novo esta instalado: https://www.python.org/downloads/
pause
exit /b 1
