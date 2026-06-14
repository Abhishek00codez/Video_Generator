@echo off
REM Setup script for Autonomous Trending Video Creator Agent

echo ======================================
echo Setup: Autonomous Video Creator Agent
echo ======================================
echo.

REM Check for Python
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo ERROR: Python is not installed or not in PATH
    echo Please install Python 3.9+ and add it to PATH
    pause
    exit /b 1
)

REM Check for Node.js
node --version >nul 2>&1
if %errorlevel% neq 0 (
    echo ERROR: Node.js is not installed or not in PATH
    echo Please install Node.js 18+ and add it to PATH
    pause
    exit /b 1
)

echo ✓ Python found: %python%
python --version
echo.
echo ✓ Node.js found: %node%
node --version
echo.

REM Create virtual environment
echo Creating Python virtual environment...
if not exist venv (
    python -m venv venv
    echo ✓ Virtual environment created
) else (
    echo ✓ Virtual environment already exists
)
echo.

REM Activate virtual environment
echo Activating virtual environment...
call venv\Scripts\activate.bat
echo.

REM Install Python dependencies
echo Installing Python dependencies...
pip install -q -r requirements.txt
if %errorlevel% neq 0 (
    echo ERROR: Failed to install Python dependencies
    pause
    exit /b 1
)
echo ✓ Python dependencies installed
echo.

REM Install Node dependencies
echo Installing Node.js dependencies...
cd web
call npm install -q
if %errorlevel% neq 0 (
    echo ERROR: Failed to install Node dependencies
    pause
    exit /b 1
)
echo ✓ Node.js dependencies installed
cd ..
echo.

REM Check for FFmpeg
ffmpeg -version >nul 2>&1
if %errorlevel% neq 0 (
    echo WARNING: FFmpeg is not installed
    echo Please install FFmpeg from https://ffmpeg.org/download.html
    echo.
)

echo ======================================
echo Setup Complete!
echo ======================================
echo.
echo To start the application:
echo.
echo Terminal 1: Run Backend
echo   python -m uvicorn app:app --host 127.0.0.1 --port 8000
echo.
echo Terminal 2: Run Frontend
echo   cd web
echo   npm run dev
echo.
echo Then open: http://localhost:3000
echo.
pause
