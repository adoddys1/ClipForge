@echo off
cd /d "%~dp0"
if exist "ClipForge-Manager.exe" (
  start "" "ClipForge-Manager.exe"
  exit /b
)
py -3.12 manager.py
if errorlevel 1 pause
