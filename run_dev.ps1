# SimCity AI Development Runner
Write-Host "===================================================" -ForegroundColor Cyan
Write-Host "  Starting SimCity AI (Backend + Frontend)" -ForegroundColor Cyan
Write-Host "===================================================" -ForegroundColor Cyan

$scriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path

# Start FastAPI backend
Start-Process powershell -ArgumentList "-NoExit", "-Command", "cd '$scriptDir'; python -m uvicorn backend.app.main:app --host 0.0.0.0 --port 8000 --reload"

# Start Vite React frontend
Start-Process powershell -ArgumentList "-NoExit", "-Command", "cd '$scriptDir\frontend'; npm run dev"

Write-Host "Both services launched!" -ForegroundColor Green
Write-Host "• FastAPI Docs: http://localhost:8000/docs" -ForegroundColor Yellow
Write-Host "• React Web App: http://localhost:5173" -ForegroundColor Yellow
