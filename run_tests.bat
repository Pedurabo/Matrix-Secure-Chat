@echo off
title AI Security Test System Launcher
color 0A

echo.
echo ========================================
echo    AI Security Test System Launcher
echo ========================================
echo.
echo Available Options:
echo.
echo 1. Run AI Security Test System
echo 2. Run Application Launcher
echo 3. Run Quick Banking Test
echo 4. Run System Status Checker
echo 5. Run All Tests
echo 6. Exit
echo.
echo ========================================
echo.

set /p choice="Select an option (1-6): "

if "%choice%"=="1" (
    echo.
    echo Running AI Security Test System...
    echo.
    python test_app.py
    pause
    goto :eof
)

if "%choice%"=="2" (
    echo.
    echo Running Application Launcher...
    echo.
    python launcher.py
    goto :eof
)

if "%choice%"=="3" (
    echo.
    echo Running Quick Banking Test...
    echo.
    python QUICK_BANKING_TEST.py
    pause
    goto :eof
)

if "%choice%"=="4" (
    echo.
    echo Running System Status Checker...
    echo.
    python system_status_checker.py
    pause
    goto :eof
)

if "%choice%"=="5" (
    echo.
    echo Running All Tests...
    echo.
    echo 1. AI Security Test System...
    python test_app.py
    echo.
    echo 2. Quick Banking Test...
    python QUICK_BANKING_TEST.py
    echo.
    echo 3. System Status Checker...
    python system_status_checker.py
    echo.
    echo All tests completed!
    pause
    goto :eof
)

if "%choice%"=="6" (
    echo.
    echo Goodbye!
    goto :eof
)

echo Invalid choice! Please select 1-6.
pause 