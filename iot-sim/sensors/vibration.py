"""
Vibration/Shock Sensor Simulation
Simulates vibration/shock levels during transport
"""

import random

class VibrationSensor:
    def __init__(self, device_id="VIB-001", base_level=5):
        self.device_id = device_id
        self.base_level = base_level  # Normal: 0-10, Alert: >50
        self.current_level = base_level
        
    def read(self):
        """
        Simulate vibration/shock sensor
        Returns vibration level (0-100)
        Normal operation: 0-10
        Transport/movement: 10-30
        Shock event: 50-100
        """
        # Most of the time, low vibration
        if random.random() < 0.85:  # 85% normal
            self.current_level = random.uniform(0, 10)
        elif random.random() < 0.9:  # 5% moderate (transport)
            self.current_level = random.uniform(10, 30)
        else:  # 10% chance of shock event
            self.current_level = random.uniform(50, 100)
        
        return round(self.current_level, 2)
    
    def get_scaled_value(self):
        """Return vibration as integer"""
        return int(self.read())

