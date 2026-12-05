@echo off
title CareerPilot AI
cd /d "%~dp0"
echo Starting CareerPilot AI...
echo.
echo Database: PostgreSQL on localhost:5432
echo Redis:     localhost:6379
echo Backend:   http://localhost:8000
echo API Docs:  http://localhost:8000/api/docs
echo Frontend:  http://localhost:5173
echo.

:: Start Backend
cd /d "%~dp0backend"
if not exist "venv" python -m venv venv
call venv\Scripts\activate.bat
pip install -r requirements.txt -q

echo [Backend] Starting FastAPI server...
start "CareerPilot Backend" cmd /c "uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload --log-level info"

:: Start Frontend
cd /d "%~dp0careerpilot-frontend"
if not exist "node_modules" call npm install

echo [Frontend] Starting Vite dev server...
start "CareerPilot Frontend" cmd /c "npm run dev"

:: Open browser
timeout /t 5 >nul
start http://localhost:5173

echo.
echo CareerPilot AI is running!
echo Press any key to stop all servers...
pause >nul

:: Kill processes
taskkill /f /im python.exe /t 2>nul
taskkill /f /im node.exe /t 2>nul
echo Servers stopped.
timeout /t 2 >nul
