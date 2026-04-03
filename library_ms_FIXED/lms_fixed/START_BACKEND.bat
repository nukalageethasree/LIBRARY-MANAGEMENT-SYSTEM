@echo off
title Library Management System - Backend
color 0A
echo ============================================
echo   Library Management System - Backend
echo   ARKA JAIN UNIVERSITY
echo ============================================
echo.
echo [1] Making sure you are in the backend folder...
cd /d "%~dp0backend"

echo [2] Installing required Python packages...
pip install -r requirements.txt

echo.
echo [3] Starting Flask server on http://127.0.0.1:5000
echo.
echo  *** DO NOT CLOSE THIS WINDOW ***
echo  Keep this running while using the app.
echo.
echo [4] Open your browser and go to:
echo     http://127.0.0.1:5500/lms_full/frontend/index.html
echo.
echo     Login with:  admin / Admin@123
echo ============================================
echo.
python app.py
pause
