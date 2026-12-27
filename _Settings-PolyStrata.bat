@echo off
setlocal
set "PYTHONNOUSERSITE=1"
set "PYTHONUTF8=1"
set "PYTHONHOME="
set "PYTHONPATH="
set "PYW=%~dp0.runtime\python\pythonw.exe"
if not exist "%PYW%" (
  echo Run _Install.bat first.
  pause
  exit /b 1
)
start "" "%PYW%" "%~dp0Settings-PolyStrata.pyw"

