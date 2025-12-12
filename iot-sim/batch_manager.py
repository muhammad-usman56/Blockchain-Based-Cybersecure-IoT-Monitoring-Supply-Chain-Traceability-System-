#!/usr/bin/env python3
"""
Medicine Batch Manager
Tracks medicine batches from warehouse entry to exit
Generates QR codes for traceability
"""

import json
import qrcode
from datetime import datetime
from pathlib import Path
import hashlib

class MedicineBatch:
    def __init__(self, batch_id, medicine_name, quantity, manufacturer, expiry_date):
        self.batch_id = batch_id
        self.medicine_name = medicine_name
        self.quantity = quantity
        self.manufacturer = manufacturer
        self.expiry_date = expiry_date
        self.entry_time = datetime.now().isoformat()
        self.exit_time = None
        self.status = "IN_WAREHOUSE"
        self.readings = []
        self.alerts = []
        
    def add_reading(self, reading_data):
        """Add a sensor reading to this batch"""
        self.readings.append(reading_data)
        
    def add_alert(self, alert_data):
        """Add an alert/violation to this batch"""
        self.alerts.append(alert_data)
    
    def mark_exit(self):
        """Mark batch as exited from warehouse"""
        self.exit_time = datetime.now().isoformat()
        self.status = "EXITED"
    
    def to_dict(self):
        """Convert batch to dictionary"""
        return {
            'batch_id': self.batch_id,
            'medicine_name': self.medicine_name,
            'quantity': self.quantity,
            'manufacturer': self.manufacturer,
            'expiry_date': self.expiry_date,
            'entry_time': self.entry_time,
            'exit_time': self.exit_time,
            'status': self.status,
            'total_readings': len(self.readings),
            'total_alerts': len(self.alerts),
            'readings': self.readings,
            'alerts': self.alerts
        }

class BatchManager:
    def __init__(self):
        self.data_dir = Path(__file__).parent / "data"
        self.data_dir.mkdir(exist_ok=True)
        
        self.qr_dir = self.data_dir / "qr_codes"
        self.qr_dir.mkdir(exist_ok=True)
        
        self.batches_file = self.data_dir / "medicine_batches.json"
        self.active_batch = None
        self.batches = self.load_batches()
    
    def load_batches(self):
        """Load existing batches from file"""
        if self.batches_file.exists():
            with open(self.batches_file, 'r') as f:
                return json.load(f)
        return {}
    
    def save_batches(self):
        """Save all batches to file"""
        with open(self.batches_file, 'w') as f:
            json.dump(self.batches, f, indent=2)
    
    def create_batch(self, medicine_name, quantity, manufacturer, expiry_date):
        """Create a new medicine batch"""
        # Generate unique batch ID
        timestamp = datetime.now().strftime("%Y%m%d%H%M%S")
        batch_id = f"MED-{medicine_name[:3].upper()}-{timestamp}"
        
        batch = MedicineBatch(batch_id, medicine_name, quantity, manufacturer, expiry_date)
        self.batches[batch_id] = batch.to_dict()
        self.active_batch = batch_id
        self.save_batches()
        
        print(f"\n{'='*70}")
        print(f"📦 NEW MEDICINE BATCH CREATED")
        print(f"{'='*70}")
        print(f"Batch ID:      {batch_id}")
        print(f"Medicine:      {medicine_name}")
        print(f"Quantity:      {quantity} units")
        print(f"Manufacturer:  {manufacturer}")
        print(f"Expiry Date:   {expiry_date}")
        print(f"Entry Time:    {batch.entry_time}")
        print(f"Status:        IN WAREHOUSE ✅")
        print(f"{'='*70}\n")
        
        return batch_id
    
    def add_reading_to_batch(self, batch_id, reading_data):
        """Add sensor reading to batch"""
        if batch_id in self.batches:
            self.batches[batch_id]['readings'].append(reading_data)
            self.batches[batch_id]['total_readings'] = len(self.batches[batch_id]['readings'])
            
            # Check for threshold violations
            temp = reading_data.get('temperature', 0)
            hum = reading_data.get('humidity', 0)
            
            if temp < 2 or temp > 8:
                alert = {
                    'type': 'TEMPERATURE_VIOLATION',
                    'timestamp': reading_data.get('timestamp'),
                    'value': temp,
                    'message': f'Temperature out of range: {temp}°C'
                }
                self.batches[batch_id]['alerts'].append(alert)
                self.batches[batch_id]['total_alerts'] = len(self.batches[batch_id]['alerts'])
            
            if hum < 30 or hum > 60:
                alert = {
                    'type': 'HUMIDITY_VIOLATION',
                    'timestamp': reading_data.get('timestamp'),
                    'value': hum,
                    'message': f'Humidity out of range: {hum}%'
                }
                self.batches[batch_id]['alerts'].append(alert)
                self.batches[batch_id]['total_alerts'] = len(self.batches[batch_id]['alerts'])
            
            self.save_batches()
    
    def exit_batch(self, batch_id):
        """Mark batch as exited and generate QR code"""
        if batch_id not in self.batches:
            print(f"❌ Batch {batch_id} not found!")
            return None
        
        self.batches[batch_id]['exit_time'] = datetime.now().isoformat()
        self.batches[batch_id]['status'] = 'EXITED'
        self.save_batches()
        
        # Generate QR code
        qr_path = self.generate_qr_code(batch_id)
        
        batch = self.batches[batch_id]
        print(f"\n{'='*70}")
        print(f"📤 BATCH EXITED FROM WAREHOUSE")
        print(f"{'='*70}")
        print(f"Batch ID:        {batch_id}")
        print(f"Medicine:        {batch['medicine_name']}")
        print(f"Entry Time:      {batch['entry_time']}")
        print(f"Exit Time:       {batch['exit_time']}")
        print(f"Total Readings:  {batch['total_readings']}")
        print(f"Total Alerts:    {batch['total_alerts']}")
        print(f"QR Code:         {qr_path}")
        print(f"Status:          EXITED ✅")
        print(f"{'='*70}\n")
        
        if self.active_batch == batch_id:
            self.active_batch = None
        
        return qr_path
    
    def generate_qr_code(self, batch_id):
        """Generate QR code for batch traceability"""
        if batch_id not in self.batches:
            return None
        
        batch = self.batches[batch_id]
        
        # Create QR code data with comprehensive info
        qr_data = {
            'batch_id': batch_id,
            'medicine': batch['medicine_name'],
            'manufacturer': batch['manufacturer'],
            'entry_time': batch['entry_time'],
            'exit_time': batch['exit_time'],
            'total_readings': batch['total_readings'],
            'total_alerts': batch['total_alerts'],
            'status': batch['status'],
            'verification_url': f'http://localhost:5001/verify/{batch_id}'
        }
        
        # Convert to JSON string
        qr_string = json.dumps(qr_data, indent=2)
        
        # Generate QR code
        qr = qrcode.QRCode(
            version=1,
            error_correction=qrcode.constants.ERROR_CORRECT_H,
            box_size=10,
            border=4,
        )
        qr.add_data(qr_string)
        qr.make(fit=True)
        
        # Create image
        img = qr.make_image(fill_color="black", back_color="white")
        
        # Save QR code
        qr_path = self.qr_dir / f"QR_{batch_id}.png"
        img.save(qr_path)
        
        print(f"✅ QR Code generated: {qr_path}")
        
        return str(qr_path)
    
    def get_batch_info(self, batch_id):
        """Get batch information"""
        return self.batches.get(batch_id)
    
    def get_active_batch(self):
        """Get currently active batch"""
        if self.active_batch:
            return self.batches.get(self.active_batch)
        return None
    
    def list_all_batches(self):
        """List all batches"""
        return self.batches
    
    def get_batch_statistics(self, batch_id):
        """Calculate statistics for a batch"""
        if batch_id not in self.batches:
            return None
        
        batch = self.batches[batch_id]
        readings = batch['readings']
        
        if not readings:
            return {
                'batch_id': batch_id,
                'total_readings': 0,
                'avg_temp': 0,
                'avg_humidity': 0,
                'violations': 0
            }
        
        temps = [r.get('temperature', 0) for r in readings]
        hums = [r.get('humidity', 0) for r in readings]
        
        return {
            'batch_id': batch_id,
            'medicine': batch['medicine_name'],
            'total_readings': len(readings),
            'avg_temp': sum(temps) / len(temps) if temps else 0,
            'min_temp': min(temps) if temps else 0,
            'max_temp': max(temps) if temps else 0,
            'avg_humidity': sum(hums) / len(hums) if hums else 0,
            'min_humidity': min(hums) if hums else 0,
            'max_humidity': max(hums) if hums else 0,
            'violations': batch['total_alerts'],
            'status': batch['status']
        }

def main():
    """Interactive batch management"""
    manager = BatchManager()
    
    print("\n" + "="*70)
    print("MEDICINE BATCH MANAGER")
    print("="*70)
    print("\nCommands:")
    print("  1 - Create new batch")
    print("  2 - Exit current batch")
    print("  3 - View batch info")
    print("  4 - List all batches")
    print("  5 - Generate QR code")
    print("  q - Quit")
    print()
    
    while True:
        cmd = input("Enter command: ").strip()
        
        if cmd == '1':
            name = input("Medicine name: ")
            qty = input("Quantity: ")
            mfg = input("Manufacturer: ")
            expiry = input("Expiry date (YYYY-MM-DD): ")
            manager.create_batch(name, qty, mfg, expiry)
        
        elif cmd == '2':
            batch_id = input("Batch ID (or press Enter for active): ").strip()
            if not batch_id:
                batch_id = manager.active_batch
            if batch_id:
                manager.exit_batch(batch_id)
            else:
                print("❌ No active batch")
        
        elif cmd == '3':
            batch_id = input("Batch ID: ").strip()
            info = manager.get_batch_info(batch_id)
            if info:
                print(json.dumps(info, indent=2))
            else:
                print("❌ Batch not found")
        
        elif cmd == '4':
            batches = manager.list_all_batches()
            print(f"\nTotal batches: {len(batches)}")
            for bid, bdata in batches.items():
                print(f"  {bid}: {bdata['medicine_name']} - {bdata['status']}")
        
        elif cmd == '5':
            batch_id = input("Batch ID: ").strip()
            manager.generate_qr_code(batch_id)
        
        elif cmd.lower() == 'q':
            break

if __name__ == "__main__":
    main()

