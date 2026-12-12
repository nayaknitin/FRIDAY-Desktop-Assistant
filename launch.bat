
@echo off
title F.R.I.D.A.Y. Launcher
color 0B

cd /d "%~dp0"

echo ========================================
echo       F.R.I.D.A.Y. AI ASSISTANT
echo ========================================

if not exist ".venv\Scripts\python.exe" (
    echo Please run install.bat first.
    pause
    exit /b 1
)

echo Initializing F.R.I.D.A.Y...

".venv\Scripts\python.exe" main.py

if errorlevel 1 (
    echo Application encountered an error.
    pause
    exit /b 1
)

exit /b 0
