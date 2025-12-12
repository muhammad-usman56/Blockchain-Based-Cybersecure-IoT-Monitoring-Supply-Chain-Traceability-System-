"""
Gateway Utility Functions
Helper functions for blockchain interaction and data processing
"""

import hashlib
import json
from datetime import datetime

def create_data_hash(reading):
    """
    Create SHA-256 hash of sensor reading
    Ensures data integrity on blockchain
    """
    # Create consistent string representation
    data_string = f"{reading['device_id']}|{reading['timestamp']}|{reading['temperature']}|{reading['humidity']}|{reading['light']}|{reading['vibration']}"
    
    # Generate SHA-256 hash
    hash_object = hashlib.sha256(data_string.encode())
    return hash_object.hexdigest()

def format_reading(reading):
    """
    Format reading for smart contract
    Convert to proper types and scales
    """
    return {
        'temperature': int(reading['temperature'] * 10),  # Scale to int (25 = 2.5°C)
        'humidity': int(reading['humidity'] * 10),        # Scale to int (450 = 45%)
        'light': int(reading['light']),
        'vibration': int(reading['vibration']),
        'timestamp': reading['timestamp'],
        'hash': reading['hash']
    }

def validate_reading(reading):
    """
    Validate sensor reading data
    Returns (is_valid, error_message)
    """
    required_fields = ['device_id', 'timestamp', 'temperature', 'humidity', 'light', 'vibration']
    
    # Check required fields
    for field in required_fields:
        if field not in reading:
            return False, f"Missing required field: {field}"
    
    # Validate ranges
    if not -50 <= reading['temperature'] <= 50:
        return False, f"Temperature out of valid range: {reading['temperature']}"
    
    if not 0 <= reading['humidity'] <= 100:
        return False, f"Humidity out of valid range: {reading['humidity']}"
    
    if reading['light'] not in [0, 1]:
        return False, f"Light status must be 0 or 1: {reading['light']}"
    
    if not 0 <= reading['vibration'] <= 1000:
        return False, f"Vibration out of valid range: {reading['vibration']}"
    
    return True, "Valid"

def check_thresholds(reading):
    """
    Check if reading violates safety thresholds
    Returns list of alerts
    """
    alerts = []
    
    # Temperature: 2-8°C for medical storage
    if reading['temperature'] < 2:
        alerts.append({
            'type': 'TEMPERATURE_LOW',
            'message': f"Temperature too low: {reading['temperature']}°C (min: 2°C)",
            'severity': 'HIGH'
        })
    elif reading['temperature'] > 8:
        alerts.append({
            'type': 'TEMPERATURE_HIGH',
            'message': f"Temperature too high: {reading['temperature']}°C (max: 8°C)",
            'severity': 'HIGH'
        })
    
    # Humidity: 30-60%
    if reading['humidity'] < 30:
        alerts.append({
            'type': 'HUMIDITY_LOW',
            'message': f"Humidity too low: {reading['humidity']}% (min: 30%)",
            'severity': 'MEDIUM'
        })
    elif reading['humidity'] > 60:
        alerts.append({
            'type': 'HUMIDITY_HIGH',
            'message': f"Humidity too high: {reading['humidity']}% (max: 60%)",
            'severity': 'MEDIUM'
        })
    
    # Vibration/Shock
    if reading['vibration'] > 50:
        alerts.append({
            'type': 'SHOCK_DETECTED',
            'message': f"Excessive vibration detected: {reading['vibration']}",
            'severity': 'HIGH'
        })
    
    # Door open (light on)
    if reading['light'] == 1:
        alerts.append({
            'type': 'DOOR_OPEN',
            'message': "Storage door is open",
            'severity': 'LOW'
        })
    
    return alerts

def calculate_stats(readings):
    """
    Calculate statistics from readings list
    """
    if not readings:
        return {}
    
    temps = [r['temperature'] for r in readings if 'temperature' in r]
    hums = [r['humidity'] for r in readings if 'humidity' in r]
    
    stats = {
        'total_readings': len(readings),
        'temperature': {
            'avg': sum(temps) / len(temps) if temps else 0,
            'min': min(temps) if temps else 0,
            'max': max(temps) if temps else 0
        },
        'humidity': {
            'avg': sum(hums) / len(hums) if hums else 0,
            'min': min(hums) if hums else 0,
            'max': max(hums) if hums else 0
        }
    }
    
    return stats

def format_timestamp(iso_timestamp):
    """Format ISO timestamp for display"""
    dt = datetime.fromisoformat(iso_timestamp)
    return dt.strftime("%Y-%m-%d %H:%M:%S")

