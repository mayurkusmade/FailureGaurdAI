@echo off
echo ===========================================
echo       FailureGuardAI - Startup Script
echo ===========================================
echo.
echo [1/2] Checking dependencies...
pip install -r requirements.txt
echo.
echo [2/2] Launching Dashboard...
echo.
streamlit run app.py
echo.
pause
