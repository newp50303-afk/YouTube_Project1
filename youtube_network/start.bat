@echo off
echo ================================================
echo YouTube Network Manager
echo ================================================
echo.

REM Activate virtual environment
call venv\Scripts\activate.bat

REM Start the application
echo Starting application...
echo Dashboard will be available at: http://localhost:5000
echo.
echo Press Ctrl+C to stop the server
echo.

python app.py

pause
