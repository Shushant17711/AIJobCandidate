#!/bin/bash

# Start production server locally (for testing before systemd deployment)

set -e

# Load environment variables
if [ -f ".env.production" ]; then
    export $(cat .env.production | grep -v '^#' | xargs)
else
    echo "Error: .env.production file not found"
    exit 1
fi

# Activate virtual environment
if [ -d "venv" ]; then
    source venv/bin/activate
else
    echo "Error: Virtual environment not found"
    exit 1
fi

# Start Gunicorn
echo "Starting production server..."
echo "API will be available at http://0.0.0.0:${PORT:-8000}"
echo "Press Ctrl+C to stop"
echo ""

gunicorn -c gunicorn.conf.py wsgi:app
