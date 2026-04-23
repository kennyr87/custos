#!/bin/bash
set -e

# This script creates a python virtual environment and installs marker-pdf

VENV_DIR=".venv"

echo "Creating Python virtual environment in $VENV_DIR..."
python3 -m venv $VENV_DIR

echo "Activating virtual environment..."
source $VENV_DIR/bin/activate

echo "Installing pytest"
pip install pytest

echo "Setup complete."
echo "To activate the virtual environment in your current shell, run:"
echo "source $VENV_DIR/bin/activate"
