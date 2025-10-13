@echo off
REM ZombieCoder + Cline Integration Setup Script

echo ╔═══════════════════════════════════════════════════════════════════╗
echo ║         🤖 ZombieCoder + Cline Integration Setup                 ║
echo ╚═══════════════════════════════════════════════════════════════════╝
echo.

echo 📋 Step 1: Checking ZombieCoder servers...
echo.

REM Check Gateway (8001)
echo [1/3] Gateway (Port 8001):
curl -s -o nul -w "       Status Code: %%{http_code}" http://127.0.0.1:8001/health
echo.
curl -s http://127.0.0.1:8001/health >nul 2>&1
if %ERRORLEVEL% EQU 0 (
    echo        Status: ✅ RUNNING
) else (
    echo        Status: ❌ NOT RUNNING
    echo        Starting ZombieCoder servers...
    call START_ALL_WINDOWS.bat
    timeout /t 10 /nobreak >nul
)
echo.

REM Check Dashboard (8200)
echo [2/3] Dashboard (Port 8200):
curl -s -o nul -w "       Status Code: %%{http_code}" http://127.0.0.1:8200/
echo.
curl -s http://127.0.0.1:8200/ >nul 2>&1
if %ERRORLEVEL% EQU 0 (
    echo        Status: ✅ RUNNING
) else (
    echo        Status: ❌ NOT RUNNING
)
echo.

REM Check Bengali NLP (8002)
echo [3/3] Bengali NLP (Port 8002):
curl -s -o nul -w "       Status Code: %%{http_code}" http://127.0.0.1:8002/health
echo.
curl -s http://127.0.0.1:8002/health >nul 2>&1
if %ERRORLEVEL% EQU 0 (
    echo        Status: ✅ RUNNING
) else (
    echo        Status: ❌ NOT RUNNING
)
echo.

echo ═══════════════════════════════════════════════════════════════════
echo 🔧 Cline Configuration Instructions:
echo ═══════════════════════════════════════════════════════════════════
echo.
echo 1. Install Cline VS Code Extension:
echo    - Open VS Code
echo    - Go to Extensions (Ctrl+Shift+X)
echo    - Search for "Cline"
echo    - Install "Cline" extension
echo.
echo 2. Configure Cline Settings:
echo    API Provider: OpenAI Compatible
echo    API Endpoint: http://127.0.0.1:8001/v1/chat/completions
echo    API Key: sk-sahon-personal-2024
echo    Model: gpt-3.5-turbo
echo.
echo 3. Add Custom Headers:
echo    Header 1: Authorization = Bearer sk-sahon-personal-2024
echo    Header 2: X-ZombieCoder-Source = cline-integration
echo    Header 3: X-ZombieCoder-User = sahon
echo.
echo 4. Model Configuration:
echo    Temperature: 0.7
echo    Max Tokens: 32000
echo    Stream: true
echo.
echo ═══════════════════════════════════════════════════════════════════
echo 📊 ZombieCoder System Status:
echo ═══════════════════════════════════════════════════════════════════
echo.
echo    Dashboard:  http://127.0.0.1:8200/monitor
echo    Gateway:    http://127.0.0.1:8001/
echo    API Docs:   http://127.0.0.1:8001/docs
echo.
echo ═══════════════════════════════════════════════════════════════════
echo 🧪 Test Commands for Cline:
echo ═══════════════════════════════════════════════════════════════════
echo.
echo Test 1: "Hello, are you ZombieCoder Gateway?"
echo Test 2: "Generate a Python function to calculate factorial"
echo Test 3: "Say hello in Bengali"
echo Test 4: "Create a new file called hello.py with a hello world function"
echo Test 5: "Review this code: def add(a,b): return a+b"
echo.
echo ═══════════════════════════════════════════════════════════════════
echo 📖 Documentation:
echo ═══════════════════════════════════════════════════════════════════
echo.
echo    Setup Guide: CLINE_SETUP_GUIDE.md
echo    Configuration: cline_config.json
echo    VS Code Settings: .vscode/settings.json
echo.
echo ═══════════════════════════════════════════════════════════════════
echo ✅ Setup Complete! Ready for Cline Integration!
echo ═══════════════════════════════════════════════════════════════════
echo.

pause
