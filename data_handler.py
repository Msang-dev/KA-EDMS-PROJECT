# src/data_handler.py
import pandas as pd
import numpy as np
from datetime import datetime

class KenyaPowerData:
    def __init__(self):
        self.load_patterns = self.create_load_patterns()
    
    def create_load_patterns(self):
        """Create typical daily load patterns for Kenya"""
        patterns = {}
        for hour in range(24):
            # Peak at 2 PM, low at 4 AM
            peak_factor = 0.8 * np.sin((hour - 14) * np.pi / 12) + 0.2
            patterns[hour] = max(0.3, peak_factor)  # Minimum 30% load
        return patterns
    
    def get_real_time_data(self):
        """Get simulated real-time load data"""
        current_hour = datetime.now().hour
        load_factor = self.load_patterns[current_hour]
        
        base_loads = {
            'nairobi': 650,
            'mombasa': 320, 
            'kisumu': 180
        }  
        
        load_data = {}
        for region, base_load in base_loads.items():
            # Add some random variation
            variation = 1 + (np.random.random() - 0.5) * 0.1
            load_data[region] = base_load * load_factor * variation
        
        load_data['national'] = sum(load_data.values())
        load_data['timestamp'] = datetime.now()
        return load_data 

def power_flow_solver(loads, max_iterations=50, tolerance=1e-6):
    """Improved power flow solver with better convergence"""
    voltage_magnitudes = {region: 1.0 for region in loads.keys()}
    voltage_angles = {region: 0.0 for region in loads.keys()}
    
    for iteration in range(max_iterations):
        max_deviation = 0.0
        
        for region, load in loads.items():
            voltage_change = load / 1000
            max_deviation = max(max_deviation, abs(voltage_change))
        
        if max_deviation < tolerance:
            print(f"Power flow converged in {iteration + 1} iterations")
            return voltage_magnitudes, voltage_angles
    
    print(f"Power flow failed to converge in {max_iterations} iterations")
    return None, None

