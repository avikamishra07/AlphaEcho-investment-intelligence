@echo off
echo.
echo  ================================================
echo   AlphaEcho - Find the returns you didn't see
echo  ================================================
echo.

REM Activate venv if present
if exist "venv\Scripts\activate.bat" (
    call venv\Scripts\activate.bat
    echo [OK] Virtual environment activated.
) else (
    echo [WARN] No venv found - using system Python.
    echo        Run: python -m venv venv ^& venv\Scripts\activate ^& pip install -r requirements.txt
    echo.
)

REM Validate pipeline first
echo [1/2] Running pipeline validation...
python test_pipeline.py
if errorlevel 1 (
    echo.
    echo [ERROR] Pipeline validation failed. Check error above.
    pause
    exit /b 1
)

echo.
echo [2/2] Starting Streamlit frontend...
echo       Open http://localhost:8501 in your browser.
echo.
streamlit run frontend\app.py
