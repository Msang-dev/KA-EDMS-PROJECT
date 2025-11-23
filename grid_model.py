# src/grid_model.py
import numpy as np
from pypower.api import ppoption, runpf

# src/grid_model.py (Updated with BESS)
import numpy as np
from pypower.api import ppoption, runpf

class KenyaGrid:
    def __init__(self):
        self.ppc = self.create_kenya_grid()
        self.bus_names = {
            1: "Nairobi", 2: "Mombasa", 3: "Kisumu", 
            4: "Olkaria Gen", 5: "Kiambere Gen",
            6: "Nairobi BESS", 7: "Mombasa BESS", 8: "Kisumu BESS"  # New BESS buses
        }
        self.system_frequency = 50.0  # Hz
        self.frequency_history = []
    
    def create_kenya_grid(self):
        """Create Kenya grid with BESS integration"""
        ppc = {
            "version": '2',
            "baseMVA": 100,
            "bus": np.array([
                # bus_i type Pd Qd Gs Bs area Vm Va baseKV zone Vmax Vmin
                [1, 3, 650, 200, 0, 0, 1, 1, 0, 220, 1, 1.1, 0.9],  # Nairobi
                [2, 1, 320, 100, 0, 0, 1, 1, 0, 220, 1, 1.1, 0.9],  # Mombasa
                [3, 1, 180, 60,  0, 0, 1, 1, 0, 132, 1, 1.1, 0.9],  # Kisumu
                [4, 2, 0,   0,   0, 0, 1, 1, 0, 220, 1, 1.1, 0.9],  # Olkaria
                [5, 2, 0,   0,   0, 0, 1, 1, 0, 220, 1, 1.1, 0.9],  # Kiambere
                # BESS buses (connected to main buses)
                [6, 1, 0,   0,   0, 0, 1, 1, 0, 220, 1, 1.1, 0.9],  # Nairobi BESS
                [7, 1, 0,   0,   0, 0, 1, 1, 0, 220, 1, 1.1, 0.9],  # Mombasa BESS
                [8, 1, 0,   0,   0, 0, 1, 1, 0, 132, 1, 1.1, 0.9],  # Kisumu BESS
            ]),
            "gen": np.array([
                # bus Pg Qg Qmax Qmin Vg mBase status Pmax Pmin
                [4, 600, 0, 300, -300, 1.0, 100, 1, 700, 0],  # Olkaria
                [5, 450, 0, 250, -250, 1.0, 100, 1, 500, 0],  # Kiambere
                # BESS as generators (Pmin can be negative for charging)
                [6, 0, 0, 150, -150, 1.0, 100, 1, 40, -40],   # Nairobi BESS
                [7, 0, 0, 130, -130, 1.0, 100, 1, 35, -35],   # Mombasa BESS
                [8, 0, 0, 100, -100, 1.0, 100, 1, 25, -25],   # Kisumu BESS
            ]),
            "branch": np.array([
                # fbus tbus r x b rateA rateB rateC ratio angle status angmin angmax
                # Main transmission lines
                [1, 2, 0.02, 0.2, 0.0, 500, 500, 500, 0, 0, 1, -360, 360],
                [1, 3, 0.03, 0.3, 0.0, 300, 300, 300, 0, 0, 1, -360, 360],
                [4, 1, 0.01, 0.1, 0.0, 700, 700, 700, 0, 0, 1, -360, 360],
                [5, 1, 0.01, 0.1, 0.0, 500, 500, 500, 0, 0, 1, -360, 360],
                # BESS connection lines (very short)
                [1, 6, 0.001, 0.01, 0.0, 50, 50, 50, 0, 0, 1, -360, 360],
                [2, 7, 0.001, 0.01, 0.0, 40, 40, 40, 0, 0, 1, -360, 360],
                [3, 8, 0.001, 0.01, 0.0, 30, 30, 30, 0, 0, 1, -360, 360],
            ])
        }
        return ppc
    
    def update_bess_in_grid(self, bess_power):
        """Update BESS power in the grid model"""
        # bess_power should be a dictionary with power for each BESS
        # Positive = discharging, Negative = charging
        
        # Nairobi BESS (gen 2)
        if 'nairobi' in bess_power:
            self.ppc['gen'][2, 1] = bess_power['nairobi']
        
        # Mombasa BESS (gen 3)  
        if 'mombasa' in bess_power:
            self.ppc['gen'][3, 1] = bess_power['mombasa']
        
        # Kisumu BESS (gen 4)
        if 'kisumu' in bess_power:
            self.ppc['gen'][4, 1] = bess_power['kisumu']
    
    def calculate_frequency(self, power_balance):
        """Calculate system frequency based on power balance"""
        # Simplified frequency calculation
        # Assuming 1% frequency change for 1% power imbalance
        frequency_deviation = -power_balance / (self.ppc['bus'][:, 2].sum() + 100) * 0.5
        self.system_frequency = 50.0 + frequency_deviation * 50.0
        
        # Keep frequency within reasonable bounds
        self.system_frequency = max(49.0, min(51.0, self.system_frequency))
        
        self.frequency_history.append({
            'timestamp': datetime.now(),
            'frequency': self.system_frequency,
            'power_balance': power_balance
        })
        
        # Keep only last 1000 records
        if len(self.frequency_history) > 1000:
            self.frequency_history.pop(0)
        
        return self.system_frequency
    
    def run_power_flow(self, bess_power=None):
        """Run power flow analysis with optional BESS power"""
        if bess_power:
            self.update_bess_in_grid(bess_power)
        
        ppopt = ppoption(PF_ALG=2, OUT_ALL=0)
        results, success = runpf(self.ppc, ppopt)
        
        if success:
            analysis = self.analyze_results(results)
            
            # Calculate frequency
            power_balance = analysis['total_generation'] - analysis['total_load']
            analysis['frequency'] = self.calculate_frequency(power_balance)
            analysis['power_balance'] = power_balance
            
            return analysis
        else:
            print("❌ Power flow failed to converge")
            return None
    
    def analyze_results(self, results):
        """Analyze power flow results"""
        voltages = results['bus'][:, 7]
        line_flows = results['branch'][:, 13]
        losses = results['bus'][:, 13].sum()
        
        # Check violations
        voltage_violations = np.where((voltages < 0.95) | (voltages > 1.05))[0]
        line_overloads = np.where(np.abs(line_flows) > self.ppc['branch'][:, 5] * 0.9)[0]
        
        return {
            'success': True,
            'voltages': voltages,
            'line_flows': line_flows,
            'losses': losses,
            'total_load': self.ppc['bus'][:, 2].sum(),
            'total_generation': results['gen'][:, 1].sum(),
            'bess_generation': results['gen'][2:, 1].sum(),  # BESS only
            'violations': {
                'voltage': voltage_violations.tolist(),
                'line_overload': line_overloads.tolist()
            }
        }