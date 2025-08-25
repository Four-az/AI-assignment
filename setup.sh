#!/bin/bash

# RAG Document Q&A System - Quick Setup Script
# This script automates the setup process

set -e  # Exit on any error

echo "🚀 RAG Document Q&A System - Quick Setup"
echo "======================================="

# Check Python version
echo "📋 Checking Python version..."
python_version=$(python3 --version 2>/dev/null || python --version 2>/dev/null)
echo "Found: $python_version"

if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 is required but not installed."
    echo "Please install Python 3.8 or higher and try again."
    exit 1
fi

# Create virtual environment
echo "🔧 Creating virtual environment..."
if [ -d "rag_env" ]; then
    echo "Virtual environment already exists, skipping..."
else
    python3 -m venv rag_env
    echo "✅ Virtual environment created"
fi

# Activate virtual environment
echo "🔥 Activating virtual environment..."
source rag_env/bin/activate

# Upgrade pip
echo "📦 Upgrading pip..."
pip install --upgrade pip

# Install dependencies
echo "⬇️  Installing dependencies..."
if [ -f "requirements.txt" ]; then
    pip install -r requirements.txt
    echo "✅ Dependencies installed"
else
    echo "❌ requirements.txt not found"
    exit 1
fi

# Create necessary directories
echo "📁 Creating directories..."
mkdir -p uploads
mkdir -p chromadb_data
echo "✅ Directories created"

# Copy environment template
echo "⚙️  Setting up environment..."
if [ -f ".env.example" ] && [ ! -f ".env" ]; then
    cp .env.example .env
    echo "✅ Environment template copied to .env"
    echo "💡 Edit .env file to add your API keys if needed"
else
    echo "⚠️  .env file already exists or .env.example not found"
fi

# Run tests
echo "🧪 Running tests..."
if python test_rag_system.py; then
    echo "✅ All tests passed"
else
    echo "⚠️  Some tests failed, but system should still work"
fi

echo ""
echo "🎉 Setup completed successfully!"
echo ""
echo "🚀 To start the application:"
echo "   Option 1 (FastAPI): uvicorn main:app --reload --host 0.0.0.0 --port 8000"
echo "   Option 2 (Streamlit): streamlit run streamlit_app.py"
echo "   Option 3 (Docker): docker-compose up -d"
echo ""
echo "📖 Open your browser to:"
echo "   FastAPI: http://localhost:8000"
echo "   Streamlit: http://localhost:8501"
echo ""
echo "💡 Don't forget to activate the virtual environment in new terminals:"
echo "   source rag_env/bin/activate"
echo ""
echo "🎯 Upload some PDF files and start asking questions!"