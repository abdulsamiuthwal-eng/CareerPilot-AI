@echo off
title CareerPilot AI - Launch Panel
cd /d "%~dp0"

:MENU
cls
echo ============================================================
echo            CAREERPILOT AI - LAUNCH PANEL
echo ============================================================
echo.
echo   [1] Start Development (backend + frontend + database)
echo   [2] Start Backend Only (FastAPI)
echo   [3] Start Frontend Only (Vite + React)
echo   [4] Start Full Stack (Docker Compose)
echo   [5] Open API Documentation
echo   [6] Open Frontend
echo   [7] Run Tests
echo   [8] Create .env file
echo   [9] Install Dependencies
echo   [0] Exit
echo.
echo ============================================================
set /p choice="Select option [0-9]: "

if "%choice%"=="1" goto DEV
if "%choice%"=="2" goto BACKEND
if "%choice%"=="3" goto FRONTEND
if "%choice%"=="4" goto DOCKER
if "%choice%"=="5" goto OPEN_API
if "%choice%"=="6" goto OPEN_FRONTEND
if "%choice%"=="7" goto TESTS
if "%choice%"=="8" goto ENVFILE
if "%choice%"=="9" goto INSTALL
if "%choice%"=="0" goto EOF
goto MENU

:DEV
cls
echo Starting Development Environment...
echo.
start "PostgreSQL" cmd /c "echo PostgreSQL must be running on localhost:5432"
start "Redis" cmd /c "echo Redis must be running on localhost:6379"
echo.
echo Starting Backend (FastAPI)...
cd /d "%~dp0backend"
start "CareerPilot Backend" cmd /c "uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload --log-level debug"
echo.
echo Starting Frontend (Vite)...
cd /d "%~dp0careerpilot-frontend"
start "CareerPilot Frontend" cmd /c "npm run dev"
echo.
echo ============================================================
echo  Backend:   http://localhost:8000
echo  API Docs:  http://localhost:8000/api/docs
echo  Frontend:  http://localhost:5173
echo ============================================================
echo.
timeout /t 5
goto MENU

:BACKEND
cls
echo Starting Backend Server...
echo.
cd /d "%~dp0backend"
echo Creating Python virtual environment if needed...
if not exist "venv" python -m venv venv
call venv\Scripts\activate.bat
pip install -r requirements.txt -q
echo.
echo Starting FastAPI server on http://localhost:8000
echo API Docs at http://localhost:8000/api/docs
echo.
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload --log-level info
pause
goto MENU

:FRONTEND
cls
echo Starting Frontend Server...
echo.
cd /d "%~dp0careerpilot-frontend"
if not exist "node_modules" (
    echo Installing dependencies...
    call npm install
)
echo.
echo Starting Vite dev server on http://localhost:5173
echo.
npm run dev
pause
goto MENU

:DOCKER
cls
echo Starting Full Stack with Docker Compose...
echo.
cd /d "%~dp0"
docker compose -f infra/docker/docker-compose.dev.yml up --build -d
echo.
echo Services starting... (this may take a minute)
echo.
echo  Backend:   http://localhost:8000
echo  API Docs:  http://localhost:8000/api/docs
echo  Frontend:  http://localhost:5173
echo  PGAdmin:   http://localhost:5050
echo.
pause
goto MENU

:OPEN_API
cls
echo Opening API Documentation...
start http://localhost:8000/api/docs
timeout /t 2
goto MENU

:OPEN_FRONTEND
cls
echo Opening Frontend...
start http://localhost:5173
timeout /t 2
goto MENU

:TESTS
cls
echo Running Tests...
echo.
cd /d "%~dp0backend"
call venv\Scripts\activate.bat 2>nul
echo Running Backend Tests...
python -m pytest tests/ -v --timeout=60 2>nul || echo No tests found or pytest not installed
echo.
cd /d "%~dp0careerpilot-frontend"
echo Running Frontend Tests...
npm test 2>nul || echo No tests configured
echo.
pause
goto MENU

:ENVFILE
cls
echo Creating .env file...
echo.
cd /d "%~dp0backend"
if not exist ".env" (
    copy .env.example .env
    echo Created .env from .env.example
    echo Please edit backend\.env with your configuration
) else (
    echo .env already exists
)
pause
goto MENU

:INSTALL
cls
echo Installing Dependencies...
echo.
echo Backend...
cd /d "%~dp0backend"
if not exist "venv" python -m venv venv
call venv\Scripts\activate.bat
pip install -r requirements.txt
echo.
echo Frontend...
cd /d "%~dp0careerpilot-frontend"
call npm install
echo.
echo Dependencies installed successfully!
echo.
pause
goto MENU

:EOF
cls
echo Goodbye!
timeout /t 2
