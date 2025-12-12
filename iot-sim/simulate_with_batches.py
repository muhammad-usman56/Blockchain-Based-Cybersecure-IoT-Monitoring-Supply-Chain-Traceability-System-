#!/usr/bin/env python3
"""
IoT Sensor Simulation with Medicine Batch Tracking
Monitors conditions for specific medicine batches from entry to exit
"""

import sys
import os
import time
from pathlib import Path
from datetime import datetime

# Add paths
sys.path.append(str(Path(__file__).parent))
sys.path.append(str(Path(__file__).parent.parent))

from sensors import TemperatureSensor, HumiditySensor, LightSensor, VibrationSensor
from batch_manager import BatchManager
from gateway.utils import create_data_hash
from gateway.listener import BlockchainGateway

class BatchIoTSimulator:
    def __init__(self, device_id="IoT-Sensor-001", interval=5):
        self.device_id = device_id
        self.interval = interval
        
        # Initialize sensors
        self.temp_sensor = TemperatureSensor(device_id=f"{device_id}-TEMP")
        self.humidity_sensor = HumiditySensor(device_id=f"{device_id}-HUM")
        self.light_sensor = LightSensor(device_id=f"{device_id}-LIGHT")
        self.vibration_sensor = VibrationSensor(device_id=f"{device_id}-VIB")
        
        # Initialize batch manager
        self.batch_manager = BatchManager()
        
        # Initialize blockchain gateway
        try:
            self.gateway = BlockchainGateway()
            print("✅ Blockchain gateway connected")
        except Exception as e:
            print(f"⚠️  Blockchain unavailable: {e}")
            self.gateway = None
    
    def read_sensors(self):
        """Read all sensors"""
        timestamp = datetime.now().isoformat()
        
        reading = {
            'device_id': self.device_id,
            'timestamp': timestamp,
            'temperature': self.temp_sensor.read(),
            'humidity': self.humidity_sensor.read(),
            'light': self.light_sensor.read(),
            'vibration': self.vibration_sensor.read()
        }
        
        reading['hash'] = create_data_hash(reading)
        return reading
    
    def print_reading(self, reading, batch_id=None):
        """Print reading with batch info"""
        print("\n" + "="*70)
        if batch_id:
            batch = self.batch_manager.get_batch_info(batch_id)
            print(f"📦 BATCH: {batch_id} - {batch['medicine_name']}")
        print(f"📊 READING | {reading['timestamp']}")
        print("="*70)
        
        temp = reading['temperature']
        hum = reading['humidity']
        
        print(f"🌡️  Temperature:  {temp:>6.2f}°C", end="")
        if temp < 2 or temp > 8:
            print("  ⚠️  VIOLATION!")
        else:
            print("  ✅")
        
        print(f"💧 Humidity:     {hum:>6.2f}%", end="")
        if hum < 30 or hum > 60:
            print("   ⚠️  VIOLATION!")
        else:
            print("   ✅")
        
        print(f"💡 Light:        {'ON' if reading['light'] == 1 else 'OFF'}")
        print(f"📳 Vibration:    {reading['vibration']:>6.2f}")
        print("="*70)
    
    def run_with_batch(self, batch_id):
        """Run monitoring for a specific batch"""
        batch = self.batch_manager.get_batch_info(batch_id)
        if not batch:
            print(f"❌ Batch {batch_id} not found!")
            return
        
        print(f"\n🚀 Starting monitoring for batch: {batch_id}")
        print(f"   Medicine: {batch['medicine_name']}")
        print(f"   Press Ctrl+C to stop and exit batch\n")
        
        reading_count = 0
        
        try:
            while True:
                # Read sensors
                reading = self.read_sensors()
                reading_count += 1
                
                # Send to blockchain
                blockchain_data = None
                if self.gateway:
                    try:
                        blockchain_data = self.gateway.send_reading(reading)
                        reading['tx_hash'] = blockchain_data['tx_hash']
                        reading['block_number'] = blockchain_data['block_number']
                    except Exception as e:
                        print(f"⚠️  Blockchain error: {e}")
                
                # Add to batch
                self.batch_manager.add_reading_to_batch(batch_id, reading)
                
                # Print reading
                self.print_reading(reading, batch_id)
                
                time.sleep(self.interval)
        
        except KeyboardInterrupt:
            print(f"\n\n🛑 Monitoring stopped for batch {batch_id}")
            print(f"📊 Total readings: {reading_count}")
            
            # Exit batch and generate QR code
            qr_path = self.batch_manager.exit_batch(batch_id)
            
            # Show statistics
            stats = self.batch_manager.get_batch_statistics(batch_id)
            print(f"\n📈 BATCH STATISTICS:")
            print(f"   Average Temperature: {stats['avg_temp']:.2f}°C")
            print(f"   Average Humidity: {stats['avg_humidity']:.2f}%")
            print(f"   Total Violations: {stats['violations']}")
            print(f"   QR Code: {qr_path}")
            print("\n✅ Batch monitoring complete!\n")

def main():
    """Main entry point"""
    from dotenv import load_dotenv
    import argparse
    
    load_dotenv()
    
    parser = argparse.ArgumentParser(description='Medicine Batch IoT Simulator')
    parser.add_argument('--create-batch', action='store_true', help='Create new batch')
    parser.add_argument('--batch-id', type=str, help='Monitor existing batch')
    parser.add_argument('--medicine', type=str, help='Medicine name')
    parser.add_argument('--quantity', type=str, help='Quantity')
    parser.add_argument('--manufacturer', type=str, help='Manufacturer')
    parser.add_argument('--expiry', type=str, help='Expiry date (YYYY-MM-DD)')
    parser.add_argument('--interval', type=int, default=5, help='Reading interval')
    
    args = parser.parse_args()
    
    simulator = BatchIoTSimulator(interval=args.interval)
    
    if args.create_batch:
        # Create new batch
        medicine = args.medicine or input("Medicine name: ")
        quantity = args.quantity or input("Quantity: ")
        manufacturer = args.manufacturer or input("Manufacturer: ")
        expiry = args.expiry or input("Expiry date (YYYY-MM-DD): ")
        
        batch_id = simulator.batch_manager.create_batch(
            medicine, quantity, manufacturer, expiry
        )
        
        # Start monitoring
        simulator.run_with_batch(batch_id)
    
    elif args.batch_id:
        # Monitor existing batch
        simulator.run_with_batch(args.batch_id)
    
    else:
        # Interactive mode
        print("\n" + "="*70)
        print("MEDICINE BATCH IoT MONITORING SYSTEM")
        print("="*70)
        print("\nOptions:")
        print("  1 - Create new batch and start monitoring")
        print("  2 - Continue monitoring existing batch")
        print("  3 - List all batches")
        print()
        
        choice = input("Enter choice: ").strip()
        
        if choice == '1':
            medicine = input("Medicine name: ")
            quantity = input("Quantity: ")
            manufacturer = input("Manufacturer: ")
            expiry = input("Expiry date (YYYY-MM-DD): ")
            
            batch_id = simulator.batch_manager.create_batch(
                medicine, quantity, manufacturer, expiry
            )
            simulator.run_with_batch(batch_id)
        
        elif choice == '2':
            batch_id = input("Batch ID: ").strip()
            simulator.run_with_batch(batch_id)
        
        elif choice == '3':
            batches = simulator.batch_manager.list_all_batches()
            print(f"\nTotal batches: {len(batches)}")
            for bid, bdata in batches.items():
                print(f"  {bid}: {bdata['medicine_name']} - {bdata['status']}")

if __name__ == "__main__":
    main()

