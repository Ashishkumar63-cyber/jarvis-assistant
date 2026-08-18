#!/bin/bash

# Jarvis Setup Script for Termux
# This script automates the entire setup process

echo "🚀 Welcome to Jarvis Setup"
echo "===================================="

# Colors for output
GREEN='\033[0;32m'
BLUE='\033[0;34m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
NC='\033[0m' # No Color

# Function to print status
status() {
    echo -e "${BLUE}[*]${NC} $1"
}

success() {
    echo -e "${GREEN}[✓]${NC} $1"
}

error() {
    echo -e "${RED}[✗]${NC} $1"
}

warning() {
    echo -e "${YELLOW}[!]${NC} $1"
}

# Step 1: Update packages
status "Step 1: Updating Termux packages..."
pkg update -y
pkg upgrade -y
success "Packages updated"

# Step 2: Install required tools
status "Step 2: Installing required tools..."
pkg install -y git python nodejs curl wget
success "Tools installed"

# Step 3: Configure Git
status "Step 3: Configuring Git..."
read -p "Enter your GitHub username: " github_user
read -p "Enter your GitHub email: " github_email

git config --global user.name "$github_user"
git config --global user.email "$github_email"
success "Git configured"

# Step 4: Setup Backend
status "Step 4: Setting up Python backend..."
cd backend
pip install -r requirements.txt
success "Backend dependencies installed"

# Step 5: Create .env file
status "Step 5: Creating configuration file..."
if [ ! -f .env ]; then
    cp .env.example .env
    warning "Please edit .env and add your API keys:"
    echo "  nano .env"
else
    success ".env file already exists"
fi

# Step 6: Setup Flutter
status "Step 6: Checking Flutter installation..."
if command -v flutter &> /dev/null; then
    success "Flutter is installed"
    cd ../flutter_app
    flutter pub get
    success "Flutter dependencies installed"
else
    warning "Flutter not found. Install it manually:"
    echo "  https://flutter.dev/docs/get-started/install"
fi

echo ""
echo -e "${GREEN}✅ Setup Complete!${NC}"
echo ""
echo "📝 Next steps:"
echo "  1. Edit backend/.env with your API keys"
echo "  2. Start backend: python backend/main.py"
echo "  3. Start Flutter app: flutter run"
echo ""
echo "For detailed setup, see docs/SETUP_TERMUX.md"
echo ""
