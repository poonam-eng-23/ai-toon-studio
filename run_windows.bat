@echo off
title AI TOON STUDIO - Running
echo ============================================
echo    Starting AI TOON STUDIO...
echo ============================================
echo.

if not exist backend\.venv\Scripts\python.exe (
    echo [INFO] First time setup detected. Running setup_windows.bat...
    call setup_windows.bat
)

echo Starting FastAPI Backend (http://localhost:8000)...
start "AI Toon Studio - Backend" cmd /k "cd /d %~dp0backend && .venv\Scripts\activate.bat && uvicorn app.main:app --reload --port 8000"

timeout /t 3 /nobreak >nul

echo Starting React + Vite Frontend (http://localhost:5173)...
start "AI Toon Studio - Frontend" cmd /k "cd /d %~dp0frontend && npm run dev"

timeout /t 3 /nobreak >nul
start http://localhost:5173

echo.
echo AI TOON STUDIO is running!
echo Close the Backend and Frontend terminal windows to stop the app.
echo.
pause
