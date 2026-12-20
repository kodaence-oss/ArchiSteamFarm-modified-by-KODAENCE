@echo off
setlocal
cd /d "%~dp0"
title KODAENCE launcher

rem Find Python (python, then the py launcher)
set "PY="
where pythonw >nul 2>nul && set "PY=pythonw"
if not defined PY ( where pyw >nul 2>nul && set "PY=pyw" )
if not defined PY (
  echo Python 3 was not found.
  echo Install it from https://www.python.org/downloads/ ^(tick "Add python.exe to PATH"^), then run this again.
  pause
  exit /b 1
)
if not exist "kodaence\gui.py" ( echo kodaence\gui.py is missing - did you extract the whole folder? & pause & exit /b 1 )
start "" %PY% "kodaence\gui.py"
exit /b 0
