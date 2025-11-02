#!/bin/bash

# Production Deployment Script for Resume Screening Web UI
# This script automates the deployment process

set -e  # Exit on error

echo "=========================================="
echo "Resume Screening Web UI - Deployment"
echo "=========================================="
echo ""

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Function to print colored output
print_success() {
    echo -e "${GREEN}✓ $1${NC}"
}

print_error() {
    echo -e "${RED}✗ $1${NC}"
}

print_warning() {
    echo -e "${YELLOW}⚠ $1${NC}"
}

# Check if running as root
if [ "$EUID" -eq 0 ]; then
    print_error "Please do not run this script as root"
    exit 1
fi

# Check if .env.production exists
if [ ! -f ".env.production" ]; then
    print_error ".env.production file not found"
    echo "Please copy .env.production.example to .env.production and configure it"
    exit 1
fi

# Load environment variables
export $(cat .env.production | grep -v '^#' | xargs)

# Validate required environment variables
if [ -z "$SECRET_KEY" ]; then
    print_error "SECRET_KEY not set in .env.production"
    exit 1
fi

if [ -z "$CORS_ORIGINS" ]; then
    print_error "CORS_ORIGINS not set in .env.production"
    exit 1
fi

print_success "Environment variables loaded"

# Step 1: Update Python dependencies
echo ""
echo "Step 1: Installing Python dependencies..."
if [ -d "venv" ]; then
    source venv/bin/activate
else
    print_error "Virtual environment not found. Please create it first:"
    echo "  python3 -m venv venv"
    exit 1
fi

pip install -q --upgrade pip
pip install -q -r requirements.txt
print_success "Python dependencies installed"

# Step 2: Download spaCy model if not present
echo ""
echo "Step 2: Checking spaCy language model..."
if ! python -c "import spacy; spacy.load('en_core_web_sm')" 2>/dev/null; then
    echo "Downloading spaCy language model..."
    python -m spacy download en_core_web_sm
    print_success "spaCy model downloaded"
else
    print_success "spaCy model already installed"
fi

# Step 3: Create upload directory
echo ""
echo "Step 3: Setting up upload directory..."
mkdir -p "$UPLOAD_FOLDER"
print_success "Upload directory created: $UPLOAD_FOLDER"

# Step 4: Build frontend
echo ""
echo "Step 4: Building frontend..."
cd frontend

if [ ! -f ".env.production" ]; then
    print_warning "frontend/.env.production not found, using defaults"
fi

npm install
npm run build:prod
print_success "Frontend built successfully"

cd ..

# Step 5: Test Gunicorn configuration
echo ""
echo "Step 5: Testing Gunicorn configuration..."
timeout 5 gunicorn -c gunicorn.conf.py wsgi:app --check-config || true
print_success "Gunicorn configuration valid"

# Step 6: Summary
echo ""
echo "=========================================="
echo "Deployment preparation complete!"
echo "=========================================="
echo ""
echo "Next steps:"
echo "1. Copy frontend/dist/* to your web server directory"
echo "2. Configure Nginx (see DEPLOYMENT.md)"
echo "3. Set up systemd service (see DEPLOYMENT.md)"
echo "4. Start the application:"
echo "   sudo systemctl start resume-screening-api"
echo ""
echo "For detailed instructions, see DEPLOYMENT.md"
echo ""
