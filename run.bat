@echo off
title Book Scraper System - Verbose Mode
cls

echo ========================================
echo   STEP 1: Installing/Checking Dependencies
echo ========================================
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo [ERROR] Python not found. Please install Python.
    pause
    exit /b
)
pip install pandas requests beautifulsoup4 --quiet

echo.
echo ========================================
echo   STEP 2: Running Main Scraper
echo ========================================
:: We run this normally; all 'print' statements in main.py will show here
python main.py

echo.
echo ========================================
echo   STEP 3: Running ISBN Repair (URL Method)
echo ========================================
:: This will show the [SUCCESS] and [SKIPPED] lines we added to the script
python repair_isbn.py

echo.
echo ========================================
echo   STEP 4: Generating Final Analysis
echo ========================================
:: This will show your formatted summary report
python analyzer.py

echo.
echo ========================================
echo   PROCESS COMPLETE!
echo ========================================
pause