@echo off
echo ===================================================
echo   Starting SimCity AI (Backend + Frontend)
echo ===================================================

echo Starting FastAPI Backend on http://localhost:8000 ...
start "SimCity AI - Backend API" cmd /k "cd /d %~dp0 && python -m uvicorn backend.app.main:app --host 0.0.0.0 --port 8000 --reload"

echo Starting Vite React Frontend on http://localhost:5173 ...
start "SimCity AI - React Frontend" cmd /k "cd /d %~dp0frontend && npm run dev"

echo.
echo Both services launched!
echo - API Docs: http://localhost:8000/docs
echo - Web App:  http://localhost:5173
echo ===================================================
pause
