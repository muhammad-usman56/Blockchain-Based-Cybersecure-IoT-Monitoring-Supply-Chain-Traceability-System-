#!/bin/bash
# Setup script for Blockchain IoT Monitoring System

echo "╔════════════════════════════════════════════════════════════════╗"
echo "║  BLOCKCHAIN IoT MONITORING SYSTEM - SETUP                      ║"
echo "╚════════════════════════════════════════════════════════════════╝"
echo ""

# Check Python
echo "🔍 Checking Python..."
if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 is not installed. Please install Python 3.8 or higher."
    exit 1
fi
echo "✅ Python $(python3 --version | cut -d' ' -f2) found"

# Check Node.js and npm
echo ""
echo "🔍 Checking Node.js..."
if ! command -v node &> /dev/null; then
    echo "⚠️  Node.js not found. Install from https://nodejs.org/"
    echo "   (Required for Ganache)"
else
    echo "✅ Node.js $(node --version) found"
fi

# Check Ganache
echo ""
echo "🔍 Checking Ganache CLI..."
if ! command -v ganache-cli &> /dev/null; then
    echo "⚠️  Ganache CLI not found."
    echo "   Installing Ganache CLI..."
    npm install -g ganache-cli
    if [ $? -eq 0 ]; then
        echo "✅ Ganache CLI installed successfully"
    else
        echo "❌ Failed to install Ganache CLI"
        echo "   Please run: npm install -g ganache-cli"
    fi
else
    echo "✅ Ganache CLI found"
fi

# Create virtual environment
echo ""
echo "🔧 Setting up Python virtual environment..."
if [ ! -d "venv" ]; then
    python3 -m venv venv
    echo "✅ Virtual environment created"
else
    echo "✅ Virtual environment already exists"
fi

# Activate and install dependencies
echo ""
echo "📦 Installing Python dependencies..."
source venv/bin/activate
pip install --upgrade pip
pip install -r requirements.txt

if [ $? -eq 0 ]; then
    echo "✅ All Python dependencies installed"
else
    echo "❌ Failed to install dependencies"
    exit 1
fi

# Create necessary directories
echo ""
echo "📁 Creating project directories..."
mkdir -p iot-sim/data
mkdir -p blockchain/build
mkdir -p reports/graphs
mkdir -p dashboard/templates
echo "✅ Directories created"

# Setup .env file
echo ""
echo "⚙️  Setting up environment file..."
if [ ! -f ".env" ]; then
    cp .env.example .env
    echo "✅ .env file created from template"
    echo "⚠️  Please edit .env file with your blockchain credentials"
    echo "   after starting Ganache and deploying the contract"
else
    echo "✅ .env file already exists"
fi

# Summary
echo ""
echo "╔════════════════════════════════════════════════════════════════╗"
echo "║  SETUP COMPLETE! 🎉                                            ║"
echo "╚════════════════════════════════════════════════════════════════╝"
echo ""
echo "📋 NEXT STEPS:"
echo ""
echo "1️⃣  Start Ganache blockchain:"
echo "   ./start_ganache.sh"
echo "   (or: ganache-cli --port 7545 --networkId 5777)"
echo ""
echo "2️⃣  In a NEW terminal, activate virtual environment:"
echo "   source venv/bin/activate"
echo ""
echo "3️⃣  Deploy smart contract:"
echo "   python3 blockchain/deploy.py"
echo ""
echo "4️⃣  Update .env file with contract address from step 3"
echo ""
echo "5️⃣  Start IoT simulator:"
echo "   python3 iot-sim/simulate.py"
echo ""
echo "6️⃣  Start dashboard (in another terminal):"
echo "   python3 dashboard/app.py"
echo "   Then open: http://localhost:5000"
echo ""
echo "7️⃣  Generate graphs (after collecting data):"
echo "   python3 reports/generate_graphs.py"
echo ""
echo "📖 For detailed instructions, see README.md"
echo ""

