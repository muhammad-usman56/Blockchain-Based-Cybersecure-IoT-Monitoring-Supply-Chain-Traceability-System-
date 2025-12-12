#!/usr/bin/env python3
"""
System Test Script
Tests all components without requiring blockchain
"""

import sys
import os
from pathlib import Path

print("=" * 70)
print("BLOCKCHAIN IoT MONITORING - SYSTEM TEST")
print("=" * 70)
print()

# Test 1: Check Python version
print("1️⃣  Testing Python version...")
if sys.version_info >= (3, 8):
    print(f"✅ Python {sys.version_info.major}.{sys.version_info.minor}.{sys.version_info.micro}")
else:
    print(f"❌ Python version too old: {sys.version}")
    sys.exit(1)

# Test 2: Check imports
print("\n2️⃣  Testing package imports...")
try:
    import web3
    print(f"✅ web3 {web3.__version__}")
except ImportError as e:
    print(f"❌ web3 not installed: {e}")

try:
    import flask
    print(f"✅ flask {flask.__version__}")
except ImportError as e:
    print(f"❌ flask not installed: {e}")

try:
    import matplotlib
    print(f"✅ matplotlib {matplotlib.__version__}")
except ImportError as e:
    print(f"❌ matplotlib not installed: {e}")

try:
    import pandas
    print(f"✅ pandas {pandas.__version__}")
except ImportError as e:
    print(f"❌ pandas not installed: {e}")

# Test 3: Check project structure
print("\n3️⃣  Testing project structure...")
required_dirs = [
    "blockchain",
    "blockchain/contracts",
    "iot-sim",
    "iot-sim/sensors",
    "gateway",
    "dashboard",
    "dashboard/templates",
    "reports"
]

for dir_path in required_dirs:
    if Path(dir_path).exists():
        print(f"✅ {dir_path}/")
    else:
        print(f"❌ Missing: {dir_path}/")

# Test 4: Check key files
print("\n4️⃣  Testing key files...")
required_files = [
    "requirements.txt",
    ".env",
    "blockchain/contracts/SupplyChainLogger.sol",
    "blockchain/deploy.py",
    "iot-sim/simulate.py",
    "gateway/listener.py",
    "gateway/utils.py",
    "dashboard/app.py",
    "dashboard/templates/index.html",
    "reports/generate_graphs.py"
]

for file_path in required_files:
    if Path(file_path).exists():
        print(f"✅ {file_path}")
    else:
        print(f"❌ Missing: {file_path}")

# Test 5: Test sensor modules
print("\n5️⃣  Testing sensor modules...")
try:
    sys.path.append("iot-sim")
    from sensors import TemperatureSensor, HumiditySensor, LightSensor, VibrationSensor
    
    temp = TemperatureSensor()
    reading = temp.read()
    print(f"✅ Temperature sensor: {reading}°C")
    
    hum = HumiditySensor()
    reading = hum.read()
    print(f"✅ Humidity sensor: {reading}%")
    
    light = LightSensor()
    reading = light.read()
    print(f"✅ Light sensor: {reading}")
    
    vib = VibrationSensor()
    reading = vib.read()
    print(f"✅ Vibration sensor: {reading}")
except Exception as e:
    print(f"❌ Sensor test failed: {e}")

# Test 6: Test utility functions
print("\n6️⃣  Testing utility functions...")
try:
    sys.path.append("gateway")
    from utils import create_data_hash, validate_reading
    
    test_reading = {
        'device_id': 'TEST-001',
        'timestamp': '2024-01-01T12:00:00',
        'temperature': 5.0,
        'humidity': 45.0,
        'light': 0,
        'vibration': 10.0
    }
    
    hash_val = create_data_hash(test_reading)
    print(f"✅ Data hashing: {hash_val[:32]}...")
    
    is_valid, msg = validate_reading(test_reading)
    if is_valid:
        print(f"✅ Reading validation: {msg}")
    else:
        print(f"❌ Validation failed: {msg}")
except Exception as e:
    print(f"❌ Utility test failed: {e}")

# Summary
print("\n" + "=" * 70)
print("SYSTEM TEST COMPLETE")
print("=" * 70)
print()
print("✅ If all tests passed, you're ready to:")
print("   1. Start Ganache: ./start_ganache.sh")
print("   2. Deploy contract: python3 blockchain/deploy.py")
print("   3. Run simulator: python3 iot-sim/simulate.py")
print()
print("⚠️  If any tests failed:")
print("   - Run: pip install -r requirements.txt")
print("   - Check: ./setup.sh")
print()

