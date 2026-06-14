#!/bin/bash

# Setup script for Autonomous Trending Video Creator Agent

echo "======================================"
echo "Setup: Autonomous Video Creator Agent"
echo "======================================"
echo ""

# Check for Python
if ! command -v python3 &> /dev/null; then
    echo "ERROR: Python 3 is not installed"
    echo "Please install Python 3.9+ using: brew install python3"
    exit 1
fi

# Check for Node.js
if ! command -v node &> /dev/null; then
    echo "ERROR: Node.js is not installed"
    echo "Please install Node.js 18+ using: brew install node"
    exit 1
fi

echo "✓ Python found: $(python3 --version)"
echo "✓ Node.js found: $(node --version)"
echo ""

# Create virtual environment
if [ ! -d "venv" ]; then
    echo "Creating Python virtual environment..."
    python3 -m venv venv
    echo "✓ Virtual environment created"
else
    echo "✓ Virtual environment already exists"
fi
echo ""

# Activate virtual environment
echo "Activating virtual environment..."
source venv/bin/activate
echo ""

# Install Python dependencies
echo "Installing Python dependencies..."
pip install -q -r requirements.txt
if [ $? -ne 0 ]; then
    echo "ERROR: Failed to install Python dependencies"
    exit 1
fi
echo "✓ Python dependencies installed"
echo ""

# Install Node dependencies
echo "Installing Node.js dependencies..."
cd web
npm install -q
if [ $? -ne 0 ]; then
    echo "ERROR: Failed to install Node dependencies"
    exit 1
fi
echo "✓ Node.js dependencies installed"
cd ..
echo ""

# Check for FFmpeg
if ! command -v ffmpeg &> /dev/null; then
    echo "WARNING: FFmpeg is not installed"
    echo "Please install FFmpeg using: brew install ffmpeg"
    echo ""
fi

echo "======================================"
echo "Setup Complete!"
echo "======================================"
echo ""
echo "To start the application:"
echo ""
echo "Terminal 1: Run Backend"
echo "   python -m uvicorn app:app --host 127.0.0.1 --port 8000"
echo ""
echo "Terminal 2: Run Frontend"
echo "   cd web"
echo "   npm run dev"
echo ""
echo "Then open: http://localhost:3000"
echo ""
