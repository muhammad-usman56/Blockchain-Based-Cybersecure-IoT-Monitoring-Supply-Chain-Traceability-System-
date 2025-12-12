"""
Temperature Sensor Simulation
Simulates medical storage temperature (2-8°C with occasional drift)
"""

import random
import time

class TemperatureSensor:
    def __init__(self, device_id="TEMP-001", base_temp=5.0):
        self.device_id = device_id
        self.base_temp = base_temp  # Ideal: 5°C (middle of 2-8 range)
        self.current_temp = base_temp
        self.drift = 0.0
        
    def read(self):
        """
        Simulate realistic temperature reading with gradual drift
        Returns temperature in Celsius
        """
        # Gradual drift simulation (thermal inertia)
        self.drift += random.uniform(-0.3, 0.3)
        self.drift = max(-2.5, min(2.5, self.drift))  # Limit drift
        
        # Add small random noise
        noise = random.uniform(-0.2, 0.2)
        
        # Calculate current temperature
        self.current_temp = self.base_temp + self.drift + noise
        
        # Occasionally simulate door opening (spike)
        if random.random() < 0.05:  # 5% chance
            self.current_temp += random.uniform(1.0, 3.0)
        
        # Occasionally simulate malfunction (out of range)
        if random.random() < 0.02:  # 2% chance
            self.current_temp += random.uniform(-3.0, 5.0)
        
        return round(self.current_temp, 2)
    
    def get_scaled_value(self):
        """Return temperature scaled for smart contract (multiply by 10)"""
        return int(self.read() * 10)
    
    def reset(self):
        """Reset to base temperature"""
        self.current_temp = self.base_temp
        self.drift = 0.0

