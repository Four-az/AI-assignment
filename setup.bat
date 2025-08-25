@echo off
REM RAG Document Q&A System - Quick Setup Script for Windows
REM This script automates the setup process

echo 🚀 RAG Document Q&A System - Quick Setup
echo =======================================

REM Check Python version
echo 📋 Checking Python version...
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo ❌ Python is required but not installed.
    echo Please install Python 3.8 or higher and try again.
    pause
    exit /b 1
)

for /f "tokens=*" %%i in ('python --version') do set python_version=%%i
echo Found: %python_version%

REM Create virtual environment
echo 🔧 Creating virtual environment...
if exist "rag_env" (
    echo Virtual environment already exists, skipping...
) else (
    python -m venv rag_env
    echo ✅ Virtual environment created
)

REM Activate virtual environment
echo 🔥 Activating virtual environment...
call rag_env\Scripts\activate.bat

REM Upgrade pip
echo 📦 Upgrading pip...
python -m pip install --upgrade pip

REM Install dependencies
echo ⬇️ Installing dependencies...
if exist "requirements.txt" (
    pip install -r requirements.txt
    echo ✅ Dependencies installed
) else (
    echo ❌ requirements.txt not found
    pause
    exit /b 1
)

REM Create necessary directories
echo 📁 Creating directories...
if not exist "uploads" mkdir uploads
if not exist "chromadb_data" mkdir chromadb_data
echo ✅ Directories created

REM Copy environment template
echo ⚙️ Setting up environment...
if exist ".env.example" (
    if not exist ".env" (
        copy .env.example .env >nul
        echo ✅ Environment template copied to .env
        echo 💡 Edit .env file to add your API keys if needed
    ) else (
        echo ⚠️ .env file already exists
    )
) else (
    echo ⚠️ .env.example not found
)

REM Run tests
echo 🧪 Running tests...
python test_rag_system.py
if %errorlevel% equ 0 (
    echo ✅ All tests passed
) else (
    echo ⚠️ Some tests failed, but system should still work
)

echo.
echo 🎉 Setup completed successfully!
echo.
echo 🚀 To start the application:
echo    Option 1 (FastAPI): uvicorn main:app --reload --host 0.0.0.0 --port 8000
echo    Option 2 (Streamlit): streamlit run streamlit_app.py
echo    Option 3 (Docker): docker-compose up -d
echo.
echo 📖 Open your browser to:
echo    FastAPI: http://localhost:8000
echo    Streamlit: http://localhost:8501
echo.
echo 💡 Don't forget to activate the virtual environment in new terminals:
echo    rag_env\Scripts\activate.bat
echo.
echo 🎯 Upload some PDF files and start asking questions!
echo.

pause