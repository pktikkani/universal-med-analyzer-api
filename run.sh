#!/bin/bash

# Universal Medical Text Analyzer API - Run Script

echo "🚀 Starting Universal Medical Text Analyzer API..."
echo ""

# Activate virtual environment and run with uvicorn
uv run uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
