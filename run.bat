@echo off
setlocal
title CareerPilot AI
cd /d "%~dp0"

set "ROOT=%~dp0"
set "BACKEND_DIR=%ROOT%backend"
set "FRONTEND_DIR=%ROOT%careerpilot-frontend"
set "VENV_PY=%BACKEND_DIR%\venv\Scripts\python.exe"
set "REDIS_SOCKET_TIMEOUT=1"

echo ============================================================
echo   CareerPilot AI - Starting Application
echo ============================================================
echo.

:: Ensure .env files exist
if not exist "%BACKEND_DIR%\.env" (
    if exist "%BACKEND_DIR%\.env.example" (
        copy /Y "%BACKEND_DIR%\.env.example" "%BACKEND_DIR%\.env" >nul
    )
)
if not exist "%FRONTEND_DIR%\.env" (
    if exist "%FRONTEND_DIR%\.env.example" (
        copy /Y "%FRONTEND_DIR%\.env.example" "%FRONTEND_DIR%\.env" >nul
    )
)

:: Check Backend Python environment (only setup if missing)
if not exist "%VENV_PY%" (
    where python >nul 2>&1
    if errorlevel 1 (
        echo [ERROR] Python not found in PATH. Please install Python 3.11+.
        pause
        exit /b 1
    )
    echo [Setup] Creating backend virtual environment...
    python -m venv "%BACKEND_DIR%\venv"
    if errorlevel 1 (
        echo [ERROR] Failed to create backend virtual environment.
        pause
        exit /b 1
    )
)

"%VENV_PY%" -c "import fastapi, uvicorn, sqlalchemy, aiosqlite" >nul 2>&1
if errorlevel 1 (
    echo [Setup] Installing missing backend packages...
    "%VENV_PY%" -m pip install -r "%BACKEND_DIR%\requirements.txt" aiosqlite -q
    if errorlevel 1 (
        echo [ERROR] Failed to install backend packages.
        pause
        exit /b 1
    )
)

:: Check Frontend dependencies (only setup if missing)
if not exist "%FRONTEND_DIR%\node_modules\vite\bin\vite.js" (
    where npm >nul 2>&1
    if errorlevel 1 (
        echo [ERROR] Node.js / npm not found in PATH. Please install Node.js.
        pause
        exit /b 1
    )
    echo [Setup] Installing frontend packages...
    pushd "%FRONTEND_DIR%"
    call npm install
    if errorlevel 1 (
        popd
        echo [ERROR] Failed to install frontend packages.
        pause
        exit /b 1
    )
    popd
)

:: Free ports 8000 / 5173 if left open by a previous run
call :STOP_PORTS

echo [1/2] Starting Backend  (http://localhost:8000)...
pushd "%BACKEND_DIR%"
start "CareerPilot Backend" /min "venv\Scripts\python.exe" -m uvicorn app.main:app --host 127.0.0.1 --port 8000 --log-level info
popd

echo [2/2] Starting Frontend (http://localhost:5173)...
pushd "%FRONTEND_DIR%"
start "CareerPilot Frontend" /min node node_modules\vite\bin\vite.js --port 5173 --strictPort
popd

echo.
echo Waiting for servers to become ready...

powershell -NoProfile -ExecutionPolicy Bypass -Command "function Test-Url($u){ try { return ((Invoke-WebRequest -Uri $u -UseBasicParsing -TimeoutSec 2).StatusCode -eq 200) } catch { return $false } }; $deadline = (Get-Date).AddSeconds(45); $be = $false; $fe = $false; while ((Get-Date) -lt $deadline) { if (-not $fe -and ((Test-Url 'http://localhost:5173/') -or (Test-Url 'http://127.0.0.1:5173/'))) { $fe = $true; Write-Host '[OK] Frontend ready!' -ForegroundColor Green }; if (-not $be -and (Test-Url 'http://127.0.0.1:8000/api/v1/health')) { $be = $true; Write-Host '[OK] Backend ready!' -ForegroundColor Green }; if ($be -and $fe) { exit 0 }; Start-Sleep -Milliseconds 300 }; if (-not $be) { Write-Host '[WARN] Backend did not respond within 45s.' -ForegroundColor Yellow }; if (-not $fe) { Write-Host '[WARN] Frontend did not respond within 45s.' -ForegroundColor Yellow }; exit 1"

if errorlevel 1 (
    echo.
    echo [WARN] A server took too long to start. Check the minimized Backend/Frontend windows.
) else (
    echo.
    if /i not "%~1"=="--no-browser" (
        echo Opening CareerPilot AI in your browser...
        start "" "http://localhost:5173"
    )
)

echo.
echo ============================================================
echo   CareerPilot AI is running!
echo   Frontend: http://localhost:5173
echo   Backend:  http://localhost:8000
echo   API Docs: http://localhost:8000/api/docs
echo ============================================================
echo.
echo Press any key to stop all servers and close...
pause >nul

echo.
echo Stopping CareerPilot AI...
call :STOP_PORTS
taskkill /FI "WINDOWTITLE eq CareerPilot Backend*" /T /F >nul 2>&1
taskkill /FI "WINDOWTITLE eq CareerPilot Frontend*" /T /F >nul 2>&1
echo Servers stopped.
ping -n 2 127.0.0.1 >nul
exit /b 0

:STOP_PORTS
for /f "tokens=5" %%p in ('netstat -ano ^| findstr "LISTENING" ^| findstr /C:":8000 " /C:":5173 "') do (
    if not "%%p"=="0" taskkill /F /PID %%p /T >nul 2>&1
)
exit /b 0
