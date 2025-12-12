"""
Light Sensor Simulation
Simulates light status (door open/closed indicator)
"""

import random

class LightSensor:
    def __init__(self, device_id="LIGHT-001"):
        self.device_id = device_id
        self.is_on = False
        self.last_change_time = 0
        
    def read(self):
        """
        Simulate light sensor (door status)
        Returns 0 (off/closed) or 1 (on/open)
        """
        # Light usually stays off (door closed)
        # Occasionally turns on (door opened)
        
        if self.is_on:
            # If light is on, likely to turn off soon (door closes)
            if random.random() < 0.7:  # 70% chance to close
                self.is_on = False
        else:
            # If light is off, small chance to open
            if random.random() < 0.05:  # 5% chance to open
                self.is_on = True
        
        return 1 if self.is_on else 0
    
    def get_scaled_value(self):
        """Return light status (0 or 1)"""
        return self.read()

