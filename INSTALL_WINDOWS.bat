@echo off
REM ZombieCoder Windows Installation Script
REM One-click installation for Windows users

echo ╔═══════════════════════════════════════════════════════════════════╗
echo ║         🧠 ZombieCoder Windows Installation                      ║
echo ╚═══════════════════════════════════════════════════════════════════╝
echo.

echo 📦 Step 1: Checking Python installation...
python --version >nul 2>&1
if %ERRORLEVEL% NEQ 0 (
    echo ❌ Python is not installed!
    echo.
    echo Please install Python 3.8+ from:
    echo https://www.python.org/downloads/
    echo.
    pause
    exit /b 1
)

python --version
echo ✅ Python found
echo.

echo 📦 Step 2: Creating virtual environment...
if exist venv (
    echo ⚠️ Virtual environment already exists, skipping...
) else (
    python -m venv venv
    echo ✅ Virtual environment created
)
echo.

echo 📦 Step 3: Activating virtual environment...
call venv\Scripts\activate.bat
echo ✅ Virtual environment activated
echo.

echo 📦 Step 4: Upgrading pip...
python -m pip install --upgrade pip --quiet
echo ✅ pip upgraded
echo.

echo 📦 Step 5: Installing dependencies...
echo    This may take a few minutes...
python -m pip install -r requirements.txt --quiet
if %ERRORLEVEL% EQU 0 (
    echo ✅ All dependencies installed
) else (
    echo ❌ Dependency installation failed
    pause
    exit /b 1
)
echo.

echo 📦 Step 6: Setting up personal user configuration...
python personal_user_config.py
echo ✅ Personal user configured
echo.

echo ═══════════════════════════════════════════════════════════════════
echo ✅ Installation Complete!
echo ═══════════════════════════════════════════════════════════════════
echo.
echo 🚀 To start ZombieCoder:
echo    START_ALL_WINDOWS.bat
echo.
echo 🧪 To run tests:
echo    cd Unnecessary\demo
echo    START_TESTS_WINDOWS.bat
echo.
echo 🌐 Dashboard will be at:
echo    http://127.0.0.1:8200/monitor
echo.
echo 📖 For help, see:
echo    WINDOWS_README.md
echo.

pause

