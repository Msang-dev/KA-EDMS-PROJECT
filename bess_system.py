# src/bess_system.py
import numpy as np
from datetime import datetime, timedelta

class BatteryEnergyStorage:
    def __init__(self):
        self.batteries = self.initialize_batteries()
        self.frequency_setpoint = 50.0  # Hz
        self.frequency_deadband = 0.05  # Hz
        self.blackstart_capacity = 0.1  # 10% reserved for blackstart
        
    def initialize_batteries(self):
        """Initialize battery systems across regions"""
        return {
            'nairobi': {
                'capacity_mw': 40,
                'capacity_mwh': 160,
                'soc': 0.5,  # State of Charge (0-1)
                'max_charge_rate': 40,  # MW
                'max_discharge_rate': 40,  # MW
                'efficiency': 0.95,
                'location_bus': 1,
                'status': 'standby',  # standby, charging, discharging, blackstart
                'reserved_blackstart': 16,  # MWh
                'available_capacity': 40  # MW available now
            },
            'mombasa': {
                'capacity_mw': 35,
                'capacity_mwh': 140,
                'soc': 0.6,
                'max_charge_rate': 35,
                'max_discharge_rate': 35,
                'efficiency': 0.95,
                'location_bus': 2,
                'status': 'standby',
                'reserved_blackstart': 14,  # MWh
                'available_capacity': 35
            },
            'kisumu': {
                'capacity_mw': 25,
                'capacity_mwh': 100,
                'soc': 0.55,
                'max_charge_rate': 25,
                'max_discharge_rate': 25,
                'efficiency': 0.95,
                'location_bus': 3,
                'status': 'standby',
                'reserved_blackstart': 10,  # MWh
                'available_capacity': 25
            }
        }
    
    def update_state_of_charge(self, battery_id, power_mw, duration_hours):
        """Update battery state of charge based on power flow"""
        battery = self.batteries[battery_id]
        
        if power_mw > 0:  # Discharging
            energy_mwh = power_mw * duration_hours
            battery['soc'] -= energy_mwh / battery['capacity_mwh']
            # Ensure we don't use blackstart reserve
            available_energy = (battery['soc'] - self.blackstart_capacity) * battery['capacity_mwh']
            if available_energy < energy_mwh:
                actual_power = available_energy / duration_hours
                battery['soc'] = self.blackstart_capacity
                return actual_power
            
        elif power_mw < 0:  # Charging
            energy_mwh = abs(power_mw) * duration_hours * battery['efficiency']
            battery['soc'] += energy_mwh / battery['capacity_mwh']
        
        # Keep SOC within bounds
        battery['soc'] = max(self.blackstart_capacity, min(1.0, battery['soc']))
        
        # Update available capacity based on SOC
        available_energy = (battery['soc'] - self.blackstart_capacity) * battery['capacity_mwh']
        battery['available_capacity'] = min(
            battery['max_discharge_rate'],
            available_energy / 0.25  # Assuming 15-minute response
        )
        
        return power_mw
    
    def frequency_regulation(self, current_frequency, time_interval=4/3600):  # 4 seconds in hours
        """Provide frequency regulation services"""
        frequency_error = current_frequency - self.frequency_setpoint
        
        if abs(frequency_error) < self.frequency_deadband:
            return 0  # No action needed
        
        # Calculate required regulation power
        # 100 MW for 1 Hz deviation (simplified)
        required_power = -frequency_error * 100  # Negative for under-frequency
        
        # Distribute among batteries based on available capacity
        total_available = sum(b['available_capacity'] for b in self.batteries.values())
        
        if total_available == 0:
            return 0
        
        regulation_power = {}
        for battery_id, battery in self.batteries.items():
            share = battery['available_capacity'] / total_available
            battery_power = required_power * share
            
            # Limit to battery capabilities
            if battery_power > 0:  # Discharging
                battery_power = min(battery_power, battery['available_capacity'])
            else:  # Charging
                battery_power = max(battery_power, -battery['max_charge_rate'])
            
            # Update battery state
            actual_power = self.update_state_of_charge(battery_id, battery_power, time_interval)
            regulation_power[battery_id] = actual_power
            
            # Update battery status
            if abs(actual_power) > 0.1:
                battery['status'] = 'discharging' if actual_power > 0 else 'charging'
            else:
                battery['status'] = 'standby'
        
        return sum(regulation_power.values())
    
    def generation_loss_compensation(self, lost_generation_mw, duration_hours=1.0):
        """Compensate for lost generation"""
        total_available = sum(b['available_capacity'] for b in self.batteries.values())
        support_power = min(lost_generation_mw, total_available)
        
        if support_power <= 0:
            return 0
        
        # Distribute among batteries
        compensation = {}
        for battery_id, battery in self.batteries.items():
            share = battery['available_capacity'] / total_available
            battery_power = support_power * share
            
            actual_power = self.update_state_of_charge(battery_id, battery_power, duration_hours)
            compensation[battery_id] = actual_power
            
            battery['status'] = 'discharging'
        
        return sum(compensation.values())
    
    def blackstart_assistance(self, blacked_out_buses, required_power_mw):
        """Provide black start assistance"""
        # Sort batteries by capacity and proximity to blacked-out areas
        available_batteries = []
        for battery_id, battery in self.batteries.items():
            if battery['soc'] > self.blackstart_capacity + 0.1:  # At least 10% above reserve
                available_batteries.append((battery_id, battery))
        
        if not available_batteries:
            return 0
        
        # Use largest battery first
        available_batteries.sort(key=lambda x: x[1]['available_capacity'], reverse=True)
        
        blackstart_power = 0
        for battery_id, battery in available_batteries:
            if blackstart_power >= required_power_mw:
                break
                
            available_power = min(
                battery['available_capacity'],
                required_power_mw - blackstart_power
            )
            
            if available_power > 0:
                self.update_state_of_charge(battery_id, available_power, 1.0)
                blackstart_power += available_power
                battery['status'] = 'blackstart'
        
        return blackstart_power
    
    def get_battery_summary(self):
        """Get summary of all battery systems"""
        summary = {
            'total_capacity_mw': 0,
            'total_available_mw': 0,
            'total_energy_mwh': 0,
            'total_available_energy_mwh': 0,
            'average_soc': 0,
            'batteries': {}
        }
        
        for battery_id, battery in self.batteries.items():
            summary['total_capacity_mw'] += battery['capacity_mw']
            summary['total_available_mw'] += battery['available_capacity']
            summary['total_energy_mwh'] += battery['capacity_mwh']
            available_energy = (battery['soc'] - self.blackstart_capacity) * battery['capacity_mwh']
            summary['total_available_energy_mwh'] += max(0, available_energy)
        
        summary['average_soc'] = np.mean([b['soc'] for b in self.batteries.values()])
        summary['batteries'] = self.batteries.copy()
        
        return summary