@echo off
echo Starting AI Job Candidate Screening System...
echo.

REM Start backend in a new window
echo Starting Backend API...
start "Backend API" cmd /k "cd /d %~dp0 && .venv\Scripts\activate && python run_api.py"

REM Wait a moment for backend to initialize
timeout /t 3 /nobreak >nul

REM Start frontend in a new window
echo Starting Frontend...
start "Frontend Dev Server" cmd /k "cd /d %~dp0frontend && npm run dev"

echo.
echo Both servers are starting in separate windows!
echo Backend: http://localhost:5000
echo Frontend: http://localhost:3000
echo.
echo Close this window or press any key to exit...
pause >nul
