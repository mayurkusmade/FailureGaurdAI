@echo off
echo ====================================================
echo    FailureGuardAI - LIVE TWIN-SYSTEM DEMO
echo ====================================================
echo.
echo [1/2] Launching Institution Server (Port 5000)...
start "Institution Target Server" cmd /k "python external_system/server.py"
echo.
echo Waiting for server to initialize...
timeout 3 >nul
echo.
echo [2/2] Launching AI Monitor Dashboard...
streamlit run app.py
pause
