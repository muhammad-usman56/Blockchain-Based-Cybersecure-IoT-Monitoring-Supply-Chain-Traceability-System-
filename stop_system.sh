#!/bin/bash
# Stop all running components

echo "🛑 Stopping Blockchain IoT Monitoring System..."
echo ""

# Kill simulator
if [ -f ".simulator.pid" ]; then
    PID=$(cat .simulator.pid)
    if ps -p $PID > /dev/null; then
        kill $PID
        echo "✅ IoT Simulator stopped (PID: $PID)"
    fi
    rm .simulator.pid
fi

# Kill dashboard
if [ -f ".dashboard.pid" ]; then
    PID=$(cat .dashboard.pid)
    if ps -p $PID > /dev/null; then
        kill $PID
        echo "✅ Dashboard stopped (PID: $PID)"
    fi
    rm .dashboard.pid
fi

# Cleanup any other Python processes from this project
pkill -f "iot-sim/simulate.py" 2>/dev/null
pkill -f "dashboard/app.py" 2>/dev/null

echo ""
echo "✅ System stopped"
echo ""
echo "To restart: ./run_system.sh"
echo ""

