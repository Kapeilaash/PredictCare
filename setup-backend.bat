@echo off
echo ==========================================
echo Smart Healthcare Assistant Backend Setup
echo ==========================================
echo.

REM Navigate to backend directory
cd /d "k:\project own\backend"

REM Check if virtual environment exists
if not exist .venv (
    echo Creating virtual environment...
    python -m venv .venv
    if errorlevel 1 (
        echo ERROR: Failed to create virtual environment
        echo Make sure Python is installed and in your PATH
        pause
        exit /b 1
    )
    echo Virtual environment created successfully!
) else (
    echo Virtual environment already exists.
)

echo.
echo Activating virtual environment...
call .venv\Scripts\activate

echo.
echo Upgrading pip...
python -m pip install --upgrade pip

echo.
echo Installing dependencies...
pip install -r requirements.txt
if errorlevel 1 (
    echo ERROR: Failed to install dependencies
    echo Check if requirements.txt exists and contains valid packages
    pause
    exit /b 1
)

echo.
echo Setting up environment variables...
if not exist .env (
    if exist .env.example (
        copy .env.example .env
        echo Environment file created from .env.example
        echo Please edit .env file with your configuration
    ) else (
        echo WARNING: .env.example file not found
    )
) else (
    echo .env file already exists
)

echo.
echo ==========================================
echo Setup completed successfully!
echo ==========================================
echo.
echo To start the development server, run:
echo uvicorn main:app --reload
echo.
echo The API will be available at:
echo - Main API: http://localhost:8000
echo - Documentation: http://localhost:8000/docs
echo - Alternative docs: http://localhost:8000/redoc
echo.
pause
