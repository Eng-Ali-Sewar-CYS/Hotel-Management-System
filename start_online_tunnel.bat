@echo off
echo ======================================================
echo    🏨 Hotel System - Online Tunnel Runner
echo ======================================================
echo.
echo [1] Checking requirements...
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo [X] Python is not installed!
    pause
    exit /b
)

echo [2] Starting Cloudflare Tunnel and Auto-Config...
echo 💡 This will generate a new URL and update .env and Config.java
echo ⏳ Please wait for the URL to appear...
echo.

python start_cloudflare.py

pause
