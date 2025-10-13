# ZombieCoder AI Infrastructure - Backend API Startup Script

Write-Host "============================================" -ForegroundColor Cyan
Write-Host "ZombieCoder AI Infrastructure - Backend API" -ForegroundColor Cyan
Write-Host "============================================" -ForegroundColor Cyan
Write-Host ""

# Check if virtual environment exists
if (-Not (Test-Path "venv")) {
    Write-Host "Creating virtual environment..." -ForegroundColor Yellow
    python -m venv venv
    Write-Host ""
}

# Activate virtual environment
Write-Host "Activating virtual environment..." -ForegroundColor Green
& .\venv\Scripts\Activate.ps1
Write-Host ""

# Install/upgrade dependencies
Write-Host "Installing dependencies..." -ForegroundColor Green
pip install -r requirements.txt
Write-Host ""

# Check database connection
Write-Host "Checking database connection..." -ForegroundColor Green
try {
    python -c "import mysql.connector; print('Database connectivity: OK')"
} catch {
    Write-Host "WARNING: Cannot connect to MySQL. Please ensure MySQL is running." -ForegroundColor Red
    Write-Host ""
    Read-Host "Press Enter to continue anyway..."
}

# Start the API server
Write-Host ""
Write-Host "============================================" -ForegroundColor Cyan
Write-Host "Starting FastAPI server on port 5000..." -ForegroundColor Green
Write-Host "API Documentation: http://localhost:5000/docs" -ForegroundColor Yellow
Write-Host "============================================" -ForegroundColor Cyan
Write-Host ""

uvicorn main:app --host 0.0.0.0 --port 5000 --reload
