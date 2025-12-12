#!/bin/bash
# Quick start script to run the entire system
# This script starts all components in the background

echo "╔════════════════════════════════════════════════════════════════╗"
echo "║  BLOCKCHAIN IoT MONITORING SYSTEM - QUICK START                ║"
echo "╚════════════════════════════════════════════════════════════════╝"
echo ""

# Check if .env exists
if [ ! -f ".env" ]; then
    echo "❌ .env file not found!"
    echo "   Please run ./setup.sh first"
    exit 1
fi

# Check if contract is deployed
source .env
if [ -z "$CONTRACT_ADDRESS" ] || [ "$CONTRACT_ADDRESS" == "0x..." ]; then
    echo "⚠️  Smart contract not deployed or .env not configured"
    echo ""
    echo "Please complete these steps first:"
    echo "1. Start Ganache: ./start_ganache.sh"
    echo "2. Deploy contract: python3 blockchain/deploy.py"
    echo "3. Update CONTRACT_ADDRESS in .env"
    echo ""
    exit 1
fi

# Activate virtual environment
echo "🔧 Activating virtual environment..."
source venv/bin/activate

# Check if Ganache is running
echo ""
echo "🔍 Checking Ganache connection..."
if ! curl -s http://127.0.0.1:7545 > /dev/null; then
    echo "❌ Ganache is not running!"
    echo "   Please start Ganache first: ./start_ganache.sh"
    exit 1
fi
echo "✅ Ganache is running"

# Create necessary directories
mkdir -p iot-sim/data
mkdir -p reports/graphs

# Start IoT simulator in background
echo ""
echo "🚀 Starting IoT Simulator..."
python3 iot-sim/simulate.py > logs/simulator.log 2>&1 &
SIMULATOR_PID=$!
echo "✅ IoT Simulator started (PID: $SIMULATOR_PID)"

# Wait a moment
sleep 2

# Start dashboard in background
echo ""
echo "🌐 Starting Web Dashboard..."
python3 dashboard/app.py > logs/dashboard.log 2>&1 &
DASHBOARD_PID=$!
echo "✅ Dashboard started (PID: $DASHBOARD_PID)"

# Save PIDs for cleanup
echo $SIMULATOR_PID > .simulator.pid
echo $DASHBOARD_PID > .dashboard.pid

echo ""
echo "╔════════════════════════════════════════════════════════════════╗"
echo "║  SYSTEM RUNNING! 🎉                                            ║"
echo "╚════════════════════════════════════════════════════════════════╝"
echo ""
echo "📊 Dashboard: http://localhost:5000"
echo "📁 Data: iot-sim/data/sensor_readings.csv"
echo "📋 Logs: logs/"
echo ""
echo "⌨️  Commands:"
echo "   • View simulator log: tail -f logs/simulator.log"
echo "   • View dashboard log: tail -f logs/dashboard.log"
echo "   • Generate graphs: python3 reports/generate_graphs.py"
echo "   • Stop system: ./stop_system.sh"
echo ""
echo "Press Ctrl+C to view this message again"
echo ""

# Keep script running
trap "echo ''; echo 'System still running. Use ./stop_system.sh to stop'; echo ''" INT

# Wait indefinitely
tail -f /dev/null

