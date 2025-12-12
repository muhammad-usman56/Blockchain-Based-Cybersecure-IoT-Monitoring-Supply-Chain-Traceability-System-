#!/usr/bin/env python3
"""
IoT Sensor Simulation System
Simulates realistic sensor readings for medical supply chain monitoring
Records data locally and sends to blockchain via gateway
"""

import sys
import os
import json
import csv
import time
import hashlib
from datetime import datetime
from pathlib import Path

# Add sensors to path
sys.path.append(str(Path(__file__).parent))
from sensors import TemperatureSensor, HumiditySensor, LightSensor, VibrationSensor

# Add gateway to path
sys.path.append(str(Path(__file__).parent.parent))
from gateway.utils import create_data_hash, format_reading

class IoTSimulator:
    def __init__(self, device_id="IoT-Sensor-001", interval=5):
        self.device_id = device_id
        self.interval = interval
        
        # Initialize sensors
        self.temp_sensor = TemperatureSensor(device_id=f"{device_id}-TEMP")
        self.humidity_sensor = HumiditySensor(device_id=f"{device_id}-HUM")
        self.light_sensor = LightSensor(device_id=f"{device_id}-LIGHT")
        self.vibration_sensor = VibrationSensor(device_id=f"{device_id}-VIB")
        
        # Setup data directories
        self.data_dir = Path(__file__).parent / "data"
        self.data_dir.mkdir(exist_ok=True)
        
        self.csv_file = self.data_dir / "sensor_readings.csv"
        self.json_file = self.data_dir / "sensor_readings.json"
        
        # Initialize data storage
        self.readings = []
        self.reading_count = 0
        
        self._init_csv()
        
    def _init_csv(self):
        """Initialize CSV file with headers"""
        if not self.csv_file.exists():
            with open(self.csv_file, 'w', newline='') as f:
                writer = csv.writer(f)
                writer.writerow([
                    'reading_id',
                    'device_id',
                    'timestamp',
                    'temperature_c',
                    'humidity_pct',
                    'light_status',
                    'vibration_level',
                    'data_hash',
                    'tx_hash',
                    'block_number',
                    'gas_used',
                    'latency_ms'
                ])
    
    def read_sensors(self):
        """Read all sensors and create data package"""
        timestamp = datetime.now().isoformat()
        
        # Read sensor values
        temperature = self.temp_sensor.read()
        humidity = self.humidity_sensor.read()
        light = self.light_sensor.read()
        vibration = self.vibration_sensor.read()
        
        # Create reading data
        reading = {
            'device_id': self.device_id,
            'timestamp': timestamp,
            'temperature': temperature,
            'humidity': humidity,
            'light': light,
            'vibration': vibration
        }
        
        # Generate hash
        reading['hash'] = create_data_hash(reading)
        
        return reading
    
    def save_reading(self, reading, blockchain_data=None):
        """Save reading to CSV and JSON"""
        self.reading_count += 1
        
        # Add to readings list
        full_reading = {
            'reading_id': self.reading_count,
            **reading
        }
        
        # Add blockchain data if available
        if blockchain_data:
            full_reading.update(blockchain_data)
        
        self.readings.append(full_reading)
        
        # Save to CSV
        with open(self.csv_file, 'a', newline='') as f:
            writer = csv.writer(f)
            writer.writerow([
                full_reading.get('reading_id', ''),
                full_reading.get('device_id', ''),
                full_reading.get('timestamp', ''),
                full_reading.get('temperature', ''),
                full_reading.get('humidity', ''),
                full_reading.get('light', ''),
                full_reading.get('vibration', ''),
                full_reading.get('hash', ''),
                full_reading.get('tx_hash', ''),
                full_reading.get('block_number', ''),
                full_reading.get('gas_used', ''),
                full_reading.get('latency_ms', '')
            ])
        
        # Save to JSON
        with open(self.json_file, 'w') as f:
            json.dump(self.readings, f, indent=2)
        
        return full_reading
    
    def print_reading(self, reading, blockchain_data=None):
        """Print reading in formatted way"""
        print("\n" + "="*70)
        print(f"📊 READING #{self.reading_count} | {reading['timestamp']}")
        print("="*70)
        print(f"🌡️  Temperature:  {reading['temperature']:>6.2f}°C", end="")
        if reading['temperature'] < 2 or reading['temperature'] > 8:
            print("  ⚠️  OUT OF RANGE!")
        else:
            print("  ✅")
            
        print(f"💧 Humidity:     {reading['humidity']:>6.2f}%", end="")
        if reading['humidity'] < 30 or reading['humidity'] > 60:
            print("   ⚠️  OUT OF RANGE!")
        else:
            print("   ✅")
            
        print(f"💡 Light:        {'ON (Door Open)' if reading['light'] == 1 else 'OFF (Door Closed)'}")
        print(f"📳 Vibration:    {reading['vibration']:>6.2f}", end="")
        if reading['vibration'] > 50:
            print("     ⚠️  SHOCK DETECTED!")
        else:
            print()
            
        print(f"🔒 Data Hash:    {reading['hash'][:32]}...")
        
        if blockchain_data:
            print(f"\n⛓️  BLOCKCHAIN:")
            print(f"   TX Hash:      {blockchain_data.get('tx_hash', 'N/A')[:32]}...")
            print(f"   Block:        #{blockchain_data.get('block_number', 'N/A')}")
            print(f"   Gas Used:     {blockchain_data.get('gas_used', 'N/A')}")
            print(f"   Latency:      {blockchain_data.get('latency_ms', 'N/A')} ms")
        
        print("="*70)
    
    def run(self, gateway_client=None):
        """Main simulation loop"""
        print("\n" + "🚀 "*20)
        print("IoT SENSOR SIMULATION SYSTEM - MEDICAL SUPPLY CHAIN")
        print("🚀 "*20)
        print(f"\n📱 Device ID: {self.device_id}")
        print(f"⏱️  Interval: {self.interval} seconds")
        print(f"💾 Data saved to: {self.data_dir}")
        print(f"⛓️  Blockchain: {'Enabled' if gateway_client else 'Disabled (local only)'}")
        print("\nPress Ctrl+C to stop simulation\n")
        
        try:
            while True:
                # Read sensors
                reading = self.read_sensors()
                
                # Send to blockchain if gateway available
                blockchain_data = None
                if gateway_client:
                    try:
                        blockchain_data = gateway_client.send_reading(reading)
                    except Exception as e:
                        print(f"⚠️  Blockchain error: {e}")
                        blockchain_data = {'tx_hash': 'FAILED', 'block_number': 0, 'gas_used': 0, 'latency_ms': 0}
                
                # Save and print
                full_reading = self.save_reading(reading, blockchain_data)
                self.print_reading(reading, blockchain_data)
                
                # Wait for next reading
                time.sleep(self.interval)
                
        except KeyboardInterrupt:
            print("\n\n🛑 Simulation stopped by user")
            print(f"📊 Total readings: {self.reading_count}")
            print(f"💾 Data saved to:")
            print(f"   CSV:  {self.csv_file}")
            print(f"   JSON: {self.json_file}")
            print("\n✅ Simulation complete!\n")

def main():
    """Main entry point"""
    import argparse
    from dotenv import load_dotenv
    
    load_dotenv()
    
    parser = argparse.ArgumentParser(description='IoT Sensor Simulator')
    parser.add_argument('--device-id', default=os.getenv('DEVICE_ID', 'IoT-Sensor-001'),
                      help='Device ID')
    parser.add_argument('--interval', type=int, default=int(os.getenv('READING_INTERVAL', 5)),
                      help='Reading interval in seconds')
    parser.add_argument('--no-blockchain', action='store_true',
                      help='Disable blockchain integration (local only)')
    
    args = parser.parse_args()
    
    # Create simulator
    simulator = IoTSimulator(device_id=args.device_id, interval=args.interval)
    
    # Create gateway client if blockchain enabled
    gateway_client = None
    if not args.no_blockchain:
        try:
            from gateway.listener import BlockchainGateway
            gateway_client = BlockchainGateway()
            print("✅ Blockchain gateway connected")
        except Exception as e:
            print(f"⚠️  Could not connect to blockchain: {e}")
            print("Running in local-only mode")
    
    # Run simulation
    simulator.run(gateway_client)

if __name__ == "__main__":
    main()

