#!/bin/bash
# Installation script for talk-to-doc

set -e

echo "🏥 Medical Transcription MCP Server - Installation"
echo "=================================================="
echo ""

# Check Python version
echo "Checking Python version..."
python_version=$(python --version 2>&1 | awk '{print $2}')
required_version="3.11.0"

if [ "$(printf '%s\n' "$required_version" "$python_version" | sort -V | head -n1)" != "$required_version" ]; then
    echo "❌ Python $required_version or higher is required. Found: $python_version"
    exit 1
fi
echo "✓ Python $python_version"

# Check FFmpeg
echo "Checking FFmpeg..."
if ! command -v ffmpeg &> /dev/null; then
    echo "❌ FFmpeg not found. Please install FFmpeg first."
    echo "   macOS: brew install ffmpeg"
    echo "   Linux: sudo apt-get install ffmpeg"
    exit 1
fi
echo "✓ FFmpeg $(ffmpeg -version | head -n1 | awk '{print $3}')"

# Create virtual environment
echo ""
echo "Creating virtual environment..."
python -m venv venv
echo "✓ Virtual environment created"

# Activate virtual environment
echo "Activating virtual environment..."
source venv/bin/activate
echo "✓ Virtual environment activated"

# Install package
echo ""
echo "Installing package and dependencies..."
pip install --upgrade pip
pip install -e .
echo "✓ Package installed"

# Install development dependencies (optional)
read -p "Install development dependencies? (y/n) " -n 1 -r
echo
if [[ $REPLY =~ ^[Yy]$ ]]; then
    pip install -e ".[dev]"
    echo "✓ Development dependencies installed"
fi

# Create .env file
echo ""
if [ ! -f .env ]; then
    echo "Creating .env file..."
    cp .env.example .env
    echo "✓ .env file created (please review and update settings)"
else
    echo "✓ .env file already exists"
fi

# Create directories
echo ""
echo "Creating directories..."
mkdir -p templates output logs
echo "✓ Directories created"

# Run tests (optional)
echo ""
read -p "Run tests? (y/n) " -n 1 -r
echo
if [[ $REPLY =~ ^[Yy]$ ]]; then
    echo "Running tests..."
    pytest
fi

echo ""
echo "✅ Installation complete!"
echo ""
echo "Next steps:"
echo "1. Review and update .env file"
echo "2. Activate virtual environment: source venv/bin/activate"
echo "3. Run the server: python -m src"
echo "4. Or run example: python examples/example_usage.py"
echo ""
echo "See README.md for full documentation."
