# 🚀 How to Run the Complete IoT Blockchain Project

This guide walks you through running the entire IoT Blockchain Monitoring System.

## Prerequisites

- **Python 3.8+** installed
- **Node.js and npm** installed (for Ganache)
- **Git** (if cloning from repository)

---

## 📋 Step-by-Step Instructions

### **Step 1: Initial Setup (First Time Only)**

Run the setup script to install all dependencies:

```bash
chmod +x setup.sh
./setup.sh
```

This will:
- ✅ Check Python, Node.js installation
- ✅ Install Ganache CLI globally
- ✅ Create Python virtual environment
- ✅ Install Python dependencies
- ✅ Create necessary directories
- ✅ Create `.env` file template

---

### **Step 2: Start Ganache Blockchain**

Open a **new terminal** and start the local blockchain:

```bash
./start_ganache.sh
```

Or manually:
```bash
ganache-cli --port 7545 --networkId 5777 --accounts 10 --defaultBalanceEther 1000
```

**Keep this terminal running** - the blockchain must be running for the system to work.

---

### **Step 3: Deploy Smart Contract**

Open **another new terminal** and deploy the contract:

```bash
# Activate virtual environment
source venv/bin/activate

# Deploy contract
python3 blockchain/deploy.py
```

**Important:** Copy the contract address from the output. It will look like:
```
📍 Contract Address: 0x1234567890abcdef...
```

---

### **Step 4: Configure Environment**

Edit the `.env` file and add the contract address:

```bash
nano .env
```

Or use your preferred editor. Add/update:
```
CONTRACT_ADDRESS=0x1234567890abcdef...  # Use the address from Step 3
BLOCKCHAIN_URL=http://127.0.0.1:7545
```

If you're using Ganache defaults, you can skip `PRIVATE_KEY` and `ACCOUNT_ADDRESS` (the system will use defaults).

---

### **Step 5: Run the System**

You have **two options**:

#### **Option A: Quick Start (Recommended)**

Run everything at once:

```bash
# Make scripts executable (first time only)
chmod +x run_system.sh stop_system.sh

# Start the system
./run_system.sh
```

This starts:
- ✅ IoT Simulator (background)
- ✅ Web Dashboard (background)

**Access the dashboard at:** http://localhost:5001

**To stop the system:**
```bash
./stop_system.sh
```

#### **Option B: Manual Start**

Run components in separate terminals:

**Terminal 1 - IoT Simulator:**
```bash
source venv/bin/activate
python3 iot-sim/simulate.py
```

**Terminal 2 - Dashboard:**
```bash
source venv/bin/activate
python3 dashboard/app.py
```

Then open: http://localhost:5000

---

## 📊 Available Features

### **Web Dashboard**
- **URL:** http://localhost:5001
- Real-time sensor readings
- Blockchain transaction info
- Alert notifications
- Data visualization

### **Data Storage**
- **CSV:** `iot-sim/data/sensor_readings.csv`
- **JSON:** `iot-sim/data/sensor_readings.json`

### **Generate Reports & Graphs**
After collecting some data:

```bash
source venv/bin/activate
python3 reports/generate_graphs.py
```

Graphs will be saved to: `reports/graphs/`

---

## 🔍 Troubleshooting

### **"Ganache is not running"**
- Make sure Ganache is started in a separate terminal
- Check it's running on port 7545: `curl http://127.0.0.1:7545`

### **"Contract not deployed"**
- Run `python3 blockchain/deploy.py`
- Copy the contract address to `.env` file

### **"Module not found" errors**
- Activate virtual environment: `source venv/bin/activate`
- Reinstall dependencies: `pip install -r requirements.txt`

### **"Port 5001 already in use"** or **"Port 5000 already in use"**
- Port 5000 is commonly used by macOS AirPlay Receiver
- The dashboard now uses port 5001 to avoid this conflict
- If port 5001 is also in use, change the port in `dashboard/app.py`

### **"Connection refused" errors**
- Ensure Ganache is running
- Check `.env` file has correct `BLOCKCHAIN_URL`

---

## 🛑 Stopping the System

### **If using run_system.sh:**
```bash
./stop_system.sh
```

### **If running manually:**
- Press `Ctrl+C` in each terminal running a component
- Stop Ganache with `Ctrl+C` in its terminal

---

## 📁 Project Structure

```
iotProject/
├── blockchain/          # Smart contract and deployment
├── gateway/            # Blockchain gateway (Web3 connection)
├── iot-sim/            # IoT sensor simulation
├── dashboard/          # Web dashboard (Flask)
├── reports/            # Data analysis and graphs
├── run_system.sh       # Quick start script
├── stop_system.sh      # Stop all components
└── setup.sh            # Initial setup script
```

---

## 🎯 Quick Reference

```bash
# First time setup
./setup.sh

# Start blockchain (Terminal 1)
./start_ganache.sh

# Deploy contract (Terminal 2)
source venv/bin/activate
python3 blockchain/deploy.py
# Then update .env with contract address

# Run everything (Terminal 2 or 3)
./run_system.sh

# Access dashboard
open http://localhost:5000

# Generate graphs (after data collection)
python3 reports/generate_graphs.py

# Stop everything
./stop_system.sh
```

---

## 📝 Notes

- **Ganache** must always be running when using blockchain features
- Sensor readings are saved locally even without blockchain
- The system uses default Ganache accounts if `.env` is not fully configured
- Logs are saved to `logs/` directory when using `run_system.sh`

---

## 🆘 Need Help?

Check the logs:
```bash
tail -f logs/simulator.log    # IoT simulator logs
tail -f logs/dashboard.log    # Dashboard logs
```
