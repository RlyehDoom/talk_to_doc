#!/bin/bash
# Fix Python dependencies issues

set -e

echo "========================================"
echo "Fixing Python Dependencies"
echo "========================================"
echo ""

# Upgrade pip
echo "Upgrading pip..."
python -m pip install --upgrade pip

# Install/reinstall dependencies
echo ""
echo "Installing dependencies..."
pip install -e .

# Install dev dependencies
echo ""
echo "Installing development dependencies..."
pip install -e ".[dev]"

# Install web dependencies
echo ""
echo "Installing web dependencies..."
pip install -r web/requirements.txt

echo ""
echo "========================================"
echo "Dependencies fixed successfully!"
echo "========================================"
echo ""
echo "Run verification:"
echo "  python verify_installation.py"
echo ""
