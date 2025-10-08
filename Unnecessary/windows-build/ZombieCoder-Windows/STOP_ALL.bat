@echo off
title ZombieCoder - Stop All Services
color 0C

echo ========================================
echo  Stopping ZombieCoder Services...
echo ========================================
echo.

REM Kill Python processes on specific ports
for /f "tokens=5" %%a in ('netstat -ano ^| findstr ":8001"') do (
    echo Stopping Gateway (Port 8001) - PID: %%a
    taskkill /F /PID %%a >nul 2>&1
)

for /f "tokens=5" %%a in ('netstat -ano ^| findstr ":8002"') do (
    echo Stopping Bengali NLP (Port 8002) - PID: %%a
    taskkill /F /PID %%a >nul 2>&1
)

for /f "tokens=5" %%a in ('netstat -ano ^| findstr ":8003"') do (
    echo Stopping Code Generation (Port 8003) - PID: %%a
    taskkill /F /PID %%a >nul 2>&1
)

for /f "tokens=5" %%a in ('netstat -ano ^| findstr ":8004"') do (
    echo Stopping Code Review (Port 8004) - PID: %%a
    taskkill /F /PID %%a >nul 2>&1
)

for /f "tokens=5" %%a in ('netstat -ano ^| findstr ":8005"') do (
    echo Stopping Documentation (Port 8005) - PID: %%a
    taskkill /F /PID %%a >nul 2>&1
)

for /f "tokens=5" %%a in ('netstat -ano ^| findstr ":8006"') do (
    echo Stopping Testing (Port 8006) - PID: %%a
    taskkill /F /PID %%a >nul 2>&1
)

for /f "tokens=5" %%a in ('netstat -ano ^| findstr ":8007"') do (
    echo Stopping Deployment (Port 8007) - PID: %%a
    taskkill /F /PID %%a >nul 2>&1
)

timeout /t 2 /nobreak >nul

echo.
echo ========================================
echo  All Services Stopped!
echo ========================================
echo.

pause

