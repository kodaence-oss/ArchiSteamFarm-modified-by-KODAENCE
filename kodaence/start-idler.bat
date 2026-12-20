@echo off
cd /d "%~dp0"
set /p BOT=Bot name (the config file name without .json, e.g. MyBot): 
set /p MINM=Min minutes per round [1]: 
set /p MAXM=Max minutes per round [60]: 
if "%MINM%"=="" set MINM=1
if "%MAXM%"=="" set MAXM=60
where python >nul 2>nul && (python idler.py --bot %BOT% --games games.txt --min %MINM% --max %MAXM%) || (py idler.py --bot %BOT% --games games.txt --min %MINM% --max %MAXM%)
pause
