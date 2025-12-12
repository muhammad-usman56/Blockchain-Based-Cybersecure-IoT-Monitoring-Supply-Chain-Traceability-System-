#!/usr/bin/env python3
"""
Flask Dashboard for IoT Blockchain Monitoring
Real-time display of sensor data and blockchain transactions
"""

import sys
import os
import json
from pathlib import Path
from datetime import datetime
from flask import Flask, render_template, jsonify
from flask_cors import CORS

# Add parent directory to path
sys.path.append(str(Path(__file__).parent.parent))

app = Flask(__name__)
CORS(app)

# Paths
DATA_DIR = Path(__file__).parent.parent / "iot-sim" / "data"
REPORTS_DIR = Path(__file__).parent.parent / "reports"

def load_latest_data():
    """Load latest sensor data from JSON file"""
    json_file = DATA_DIR / "sensor_readings.json"
    if json_file.exists():
        with open(json_file, 'r') as f:
            data = json.load(f)
            return data[-20:] if len(data) > 20 else data  # Latest 20
    return []

def check_alerts(readings):
    """Check for threshold violations"""
    alerts = []
    
    if not readings:
        return alerts
    
    latest = readings[-1] if readings else None
    
    if latest:
        # Temperature alerts
        temp = latest.get('temperature', 0)
        if temp < 2:
            alerts.append({
                'type': 'danger',
                'message': f'⚠️ Temperature too LOW: {temp}°C (safe range: 2-8°C)'
            })
        elif temp > 8:
            alerts.append({
                'type': 'danger',
                'message': f'⚠️ Temperature too HIGH: {temp}°C (safe range: 2-8°C)'
            })
        
        # Humidity alerts
        hum = latest.get('humidity', 0)
        if hum < 30:
            alerts.append({
                'type': 'warning',
                'message': f'⚠️ Humidity too LOW: {hum}% (safe range: 30-60%)'
            })
        elif hum > 60:
            alerts.append({
                'type': 'warning',
                'message': f'⚠️ Humidity too HIGH: {hum}% (safe range: 30-60%)'
            })
        
        # Vibration alerts
        vib = latest.get('vibration', 0)
        if vib > 50:
            alerts.append({
                'type': 'danger',
                'message': f'⚠️ SHOCK DETECTED: Vibration level {vib}'
            })
        
        # Door open alert
        light = latest.get('light', 0)
        if light == 1:
            alerts.append({
                'type': 'info',
                'message': '🚪 Storage door is OPEN'
            })
    
    return alerts

def calculate_statistics(readings):
    """Calculate summary statistics"""
    if not readings:
        return {}
    
    temps = [r.get('temperature', 0) for r in readings]
    hums = [r.get('humidity', 0) for r in readings]
    
    violations = sum(1 for r in readings if r.get('temperature', 0) < 2 or r.get('temperature', 0) > 8)
    
    return {
        'total_readings': len(readings),
        'avg_temp': round(sum(temps) / len(temps), 2) if temps else 0,
        'avg_humidity': round(sum(hums) / len(hums), 2) if hums else 0,
        'violations': violations
    }

@app.route('/')
def index():
    """Main dashboard page"""
    return render_template('index.html')

@app.route('/api/latest')
def api_latest():
    """API endpoint for latest readings"""
    readings = load_latest_data()
    alerts = check_alerts(readings)
    stats = calculate_statistics(readings)
    
    return jsonify({
        'readings': readings,
        'alerts': alerts,
        'stats': stats,
        'timestamp': datetime.now().isoformat()
    })

@app.route('/api/stats')
def api_stats():
    """API endpoint for statistics"""
    readings = load_latest_data()
    return jsonify(calculate_statistics(readings))

if __name__ == '__main__':
    print("\n" + "="*70)
    print("🌐 BLOCKCHAIN IoT MONITORING DASHBOARD")
    print("="*70)
    print(f"\n📊 Dashboard URL: http://localhost:5001")
    print(f"📁 Data directory: {DATA_DIR}")
    print("\nPress Ctrl+C to stop\n")
    
    app.run(debug=True, host='0.0.0.0', port=5001)

