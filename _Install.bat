@echo off
setlocal
set "TEMP=%~dp0.cache\tmp"
set "TMP=%TEMP%"
if not exist "%TEMP%\" mkdir "%TEMP%" || exit /b 1
set "PSModuleAnalysisCachePath=%TEMP%\PSModuleAnalysisCache"
powershell.exe -NoProfile -ExecutionPolicy Bypass -File "%~dp0portable.ps1" install
set "rc=%errorlevel%"
pause
exit /b %rc%
