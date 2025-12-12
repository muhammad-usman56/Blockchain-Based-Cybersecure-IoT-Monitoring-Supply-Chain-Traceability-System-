#!/usr/bin/env python3
"""
Flask Dashboard with Medicine Batch Tracking and QR Codes
Real-time display of sensor data, batches, and blockchain transactions
"""

import sys
import os
import json
import base64
from pathlib import Path
from datetime import datetime
from flask import Flask, render_template, jsonify, send_file, request

# Add parent directory to path
sys.path.append(str(Path(__file__).parent.parent))

app = Flask(__name__)

# Paths
DATA_DIR = Path(__file__).parent.parent / "iot-sim" / "data"
BATCHES_FILE = DATA_DIR / "medicine_batches.json"
QR_DIR = DATA_DIR / "qr_codes"

def load_batches():
    """Load medicine batches"""
    if BATCHES_FILE.exists():
        with open(BATCHES_FILE, 'r') as f:
            return json.load(f)
    return {}

def get_batch_qr(batch_id):
    """Get QR code image path for batch"""
    qr_path = QR_DIR / f"QR_{batch_id}.png"
    if qr_path.exists():
        return str(qr_path)
    return None

def load_latest_data():
    """Load latest sensor data"""
    json_file = DATA_DIR / "sensor_readings.json"
    if json_file.exists():
        with open(json_file, 'r') as f:
            data = json.load(f)
            return data[-20:] if len(data) > 20 else data
    return []

@app.route('/')
def index():
    """Main dashboard"""
    return render_template('batch_dashboard.html')

@app.route('/api/batches')
def api_batches():
    """Get all medicine batches"""
    batches = load_batches()
    
    # Add QR code status
    for batch_id, batch_data in batches.items():
        qr_path = get_batch_qr(batch_id)
        batch_data['has_qr'] = qr_path is not None
        batch_data['qr_url'] = f'/api/qr/{batch_id}' if qr_path else None
    
    return jsonify({
        'batches': batches,
        'total': len(batches),
        'timestamp': datetime.now().isoformat()
    })

@app.route('/api/batch/<batch_id>')
def api_batch_detail(batch_id):
    """Get detailed information for a specific batch"""
    batches = load_batches()
    
    if batch_id not in batches:
        return jsonify({'error': 'Batch not found'}), 404
    
    batch = batches[batch_id]
    
    # Calculate statistics
    readings = batch.get('readings', [])
    if readings:
        temps = [r.get('temperature', 0) for r in readings]
        hums = [r.get('humidity', 0) for r in readings]
        
        stats = {
            'avg_temp': sum(temps) / len(temps),
            'min_temp': min(temps),
            'max_temp': max(temps),
            'avg_humidity': sum(hums) / len(hums),
            'min_humidity': min(hums),
            'max_humidity': max(hums)
        }
    else:
        stats = {}
    
    batch['statistics'] = stats
    batch['qr_url'] = f'/api/qr/{batch_id}'
    
    return jsonify(batch)

@app.route('/api/qr/<batch_id>')
def api_qr_code(batch_id):
    """Serve QR code image"""
    qr_path = get_batch_qr(batch_id)
    
    if qr_path and Path(qr_path).exists():
        return send_file(qr_path, mimetype='image/png')
    
    return jsonify({'error': 'QR code not found'}), 404

@app.route('/verify/<batch_id>')
def verify_batch(batch_id):
    """Verification page for scanned QR codes"""
    return render_template('verify_batch.html', batch_id=batch_id)

@app.route('/api/latest')
def api_latest():
    """API endpoint for latest readings"""
    readings = load_latest_data()
    return jsonify({
        'readings': readings,
        'timestamp': datetime.now().isoformat()
    })

if __name__ == '__main__':
    print("\n" + "="*70)
    print("🌐 MEDICINE BATCH TRACKING DASHBOARD")
    print("="*70)
    print(f"\n📊 Dashboard URL: http://localhost:5001")
    print(f"📦 Batch Tracking: http://localhost:5001")
    print(f"📁 Data directory: {DATA_DIR}")
    print("\nPress Ctrl+C to stop\n")
    
    app.run(debug=True, host='0.0.0.0', port=5001)

