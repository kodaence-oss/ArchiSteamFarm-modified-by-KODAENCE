@echo off
setlocal
cd /d "%~dp0\.."
title ASF (Kodaence) launcher
if not exist "kodaence\config\MyBot.json" (
  echo Create kodaence\config\MyBot.json first: copy MyBot.json.example and put YOUR Steam login in it.
  pause & exit /b )
where dotnet >nul 2>nul || ( echo Install the .NET SDK from https://dotnet.microsoft.com/download & pause & exit /b )
if not exist "build\ArchiSteamFarm.dll" (
  echo Building ASF from source, this takes a few minutes...
  dotnet publish ArchiSteamFarm\ArchiSteamFarm.csproj -c Release -o build || ( echo Build failed. & pause & exit /b )
)
xcopy /e /i /y "kodaence\config" "build\config" >nul
if exist "build\config\MyBot.json.example" del "build\config\MyBot.json.example"
if exist "build\config\ASF.json.example" if not exist "build\config\ASF.json" ren "build\config\ASF.json.example" ASF.json
cd build
dotnet ArchiSteamFarm.dll
echo ASF exited with code %errorlevel%. See build\logs\log.txt
pause
