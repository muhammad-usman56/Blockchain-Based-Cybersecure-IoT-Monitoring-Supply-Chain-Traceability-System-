"""
Humidity Sensor Simulation
Simulates humidity levels for medical storage (30-60% RH)
"""

import random

class HumiditySensor:
    def __init__(self, device_id="HUM-001", base_humidity=45.0):
        self.device_id = device_id
        self.base_humidity = base_humidity  # Ideal: 45% (middle of 30-60 range)
        self.current_humidity = base_humidity
        self.drift = 0.0
        
    def read(self):
        """
        Simulate realistic humidity reading
        Returns humidity as percentage (0-100)
        """
        # Gradual drift
        self.drift += random.uniform(-1.0, 1.0)
        self.drift = max(-10.0, min(10.0, self.drift))  # Limit drift
        
        # Add noise
        noise = random.uniform(-0.5, 0.5)
        
        # Calculate current humidity
        self.current_humidity = self.base_humidity + self.drift + noise
        
        # Ensure within physical limits
        self.current_humidity = max(10.0, min(90.0, self.current_humidity))
        
        # Occasionally simulate ventilation change
        if random.random() < 0.03:  # 3% chance
            self.current_humidity += random.uniform(-8.0, 8.0)
        
        return round(self.current_humidity, 2)
    
    def get_scaled_value(self):
        """Return humidity scaled for smart contract (multiply by 10)"""
        return int(self.read() * 10)
    
    def reset(self):
        """Reset to base humidity"""
        self.current_humidity = self.base_humidity
        self.drift = 0.0

