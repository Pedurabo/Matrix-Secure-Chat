@echo off
echo 🧠 Neural Network AI - Enterprise Platform
echo ============================================
echo.
echo Starting Electron.js Application...
echo.

REM Check if node_modules exists
if not exist "node_modules" (
    echo Installing dependencies...
    npm install
    if errorlevel 1 (
        echo ❌ Failed to install dependencies
        pause
        exit /b 1
    )
)

REM Start the application
echo 🚀 Launching Neural Network AI...
npm start

if errorlevel 1 (
    echo ❌ Application failed to start
    pause
    exit /b 1
)

echo ✅ Application closed successfully
pause 