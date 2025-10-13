@echo off
echo ============================================
echo ZombieCoder AI Infrastructure - Backend API
echo ============================================
echo.

REM Check if virtual environment exists
if not exist "venv\" (
    echo Creating virtual environment...
    python -m venv venv
    echo.
)

REM Activate virtual environment
echo Activating virtual environment...
call venv\Scripts\activate.bat
echo.

REM Install/upgrade dependencies
echo Installing dependencies...
pip install -r requirements.txt
echo.

REM Check database connection
echo Checking database connection...
python -c "import mysql.connector; print('Database connectivity: OK')" 2>nul
if errorlevel 1 (
    echo WARNING: Cannot connect to MySQL. Please ensure MySQL is running.
    echo.
    pause
)

REM Start the API server
echo.
echo ============================================
echo Starting FastAPI server on port 5000...
echo API Documentation: http://localhost:5000/docs
echo ============================================
echo.

uvicorn main:app --host 0.0.0.0 --port 5000 --reload
