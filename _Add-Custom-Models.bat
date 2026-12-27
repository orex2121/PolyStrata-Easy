@echo off
chcp 65001 >nul
cd /d "%~dp0"
set "TEMP=%~dp0.cache\tmp"
set "TMP=%TEMP%"
if not exist "%TEMP%\" mkdir "%TEMP%"
powershell.exe -NoProfile -ExecutionPolicy Bypass -File "%~dp0portable.ps1" add-custom
pause
