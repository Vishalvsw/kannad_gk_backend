@echo off
echo 🚀 Starting GK Quiz Platform Backend...

REM Activate virtual environment
call venv\Scripts\activate

REM Run the application
uvicorn main:app --reload --host 0.0.0.0 --port 8000
pause
