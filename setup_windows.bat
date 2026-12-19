@echo off
title AI TOON STUDIO - Windows Setup
echo ============================================
echo    AI TOON STUDIO - One-Click Setup
echo ============================================
echo.

where python >nul 2>nul
if %errorlevel% neq 0 (
    echo [ERROR] Python is not installed or not in PATH.
    echo Please install Python 3.10+ from https://www.python.org/downloads/
    echo Make sure to check "Add Python to PATH".
    pause
    exit /b 1
)

where node >nul 2>nul
if %errorlevel% neq 0 (
    echo [ERROR] Node.js is not installed or not in PATH.
    echo Please install Node.js LTS from https://nodejs.org/
    pause
    exit /b 1
)

where ffmpeg >nul 2>nul
if %errorlevel% neq 0 (
    echo [WARNING] FFmpeg was not found in PATH.
    echo Run this command to install it:  winget install Gyan.FFmpeg
    echo After installing, restart your terminal.
    echo.
)

echo [1/4] Creating Python virtual environment...
python -m venv backend\.venv
if %errorlevel% neq 0 (
    echo [ERROR] Failed to create virtual environment.
    pause
    exit /b 1
)

echo [2/4] Installing backend Python packages...
call backend\.venv\Scripts\activate.bat
python -m pip install --upgrade pip
pip install -r backend\requirements.txt
if %errorlevel% neq 0 (
    echo [ERROR] Failed to install Python dependencies.
    pause
    exit /b 1
)

echo [3/4] Installing frontend packages (React + Vite)...
cd frontend
call npm install
if %errorlevel% neq 0 (
    echo [ERROR] Failed to install frontend dependencies.
    cd ..
    pause
    exit /b 1
)
cd ..

echo [4/4] Creating .env from .env.example if missing...
if not exist backend\.env (
    copy .env.example backend\.env >nul
)

echo.
echo ============================================
echo   SETUP COMPLETE!
echo   Double-click run_windows.bat to start!
echo ============================================
pause
