# src/visualization.py (Updated with BESS)
import matplotlib.pyplot as plt
import numpy as np

class GridVisualizer:
    def __init__(self, grid_model):
        self.grid_model = grid_model
        plt.style.use('seaborn-v0_8')
    
    def plot_voltage_profile(self, analysis):
        """Plot bus voltage profile with BESS buses highlighted"""
        fig, ax = plt.subplots(figsize=(12, 6))
        
        bus_names = [self.grid_model.bus_names[i+1] for i in range(len(analysis['voltages']))]
        voltages = analysis['voltages']
        
        # Color code based on voltage limits and bus type
        colors = []
        for i, voltage in enumerate(voltages):
            if i >= 5:  # BESS buses (index 5,6,7)
                colors.append('purple')  # Purple for BESS
            elif voltage < 0.95 or voltage > 1.05:
                colors.append('red')
            elif voltage < 0.98 or voltage > 1.02:
                colors.append('orange')
            else:
                colors.append('green')
        
        bars = ax.bar(bus_names, voltages, color=colors, alpha=0.7)
        ax.axhline(y=1.0, color='black', linestyle='-', label='Nominal')
        ax.axhline(y=0.95, color='red', linestyle='--', label='Limits')
        ax.axhline(y=1.05, color='red', linestyle='--')
        
        # Add legend for BESS buses
        from matplotlib.patches import Patch
        legend_elements = [
            Patch(facecolor='green', label='Normal'),
            Patch(facecolor='orange', label='Warning'),
            Patch(facecolor='red', label='Violation'),
            Patch(facecolor='purple', label='BESS')
        ]
        ax.legend(handles=legend_elements)
        
        ax.set_ylabel('Voltage (pu)')
        ax.set_title('Kenya Grid Voltage Profile (BESS in Purple)')
        plt.xticks(rotation=45)
        plt.tight_layout()
        
        return fig
    
    def plot_system_summary(self, analysis):
        """Plot system summary with BESS contribution"""
        fig, (ax1, ax2, ax3) = plt.subplots(1, 3, figsize=(15, 5))
        
        # Generation Breakdown
        conventional_gen = analysis['total_generation'] - analysis['bess_generation']
        if analysis['bess_generation'] > 0:
            labels = ['Conventional', 'BESS Discharge']
            values = [conventional_gen, analysis['bess_generation']]
            colors = ['blue', 'green']
        else:
            labels = ['Conventional', 'BESS Charge']
            values = [conventional_gen, abs(analysis['bess_generation'])]
            colors = ['blue', 'orange']
        
        ax1.pie(values, labels=labels, colors=colors, autopct='%1.1f%%', startangle=90)
        ax1.set_title('Generation Mix')
        
        # System Frequency
        ax2.axhline(y=50.0, color='green', linestyle='-', label='Nominal (50Hz)')
        ax2.axhline(y=49.9, color='orange', linestyle='--', label='Operational Limits')
        ax2.axhline(y=50.1, color='orange', linestyle='--')
        ax2.axhline(y=49.8, color='red', linestyle=':', label='Emergency Limits')
        ax2.axhline(y=50.2, color='red', linestyle=':')
        
        ax2.plot([0], [analysis['frequency']], 'ro', markersize=10)
        ax2.set_ylim(49.7, 50.3)
        ax2.set_ylabel('Frequency (Hz)')
        ax2.set_title(f'System Frequency: {analysis["frequency"]:.2f} Hz')
        ax2.legend()
        
        # Power Balance
        categories = ['Generation', 'Load', 'BESS', 'Losses']
        values = [
            analysis['total_generation'],
            analysis['total_load'],
            analysis['bess_generation'],
            analysis['losses']
        ]
        colors = ['green', 'red', 'blue', 'orange']
        
        bars = ax3.bar(categories, values, color=colors, alpha=0.7)
        ax3.set_ylabel('MW')
        ax3.set_title('Power Balance')
        
        # Add value labels on bars
        for bar, value in zip(bars, values):
            height = bar.get_height()
            ax3.text(bar.get_x() + bar.get_width()/2., height,
                    f'{value:.1f}', ha='center', va='bottom')
        
        plt.tight_layout()
        return fig
    
    def plot_bess_status(self, bess_summary):
        """Plot BESS status and SOC"""
        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 5))
        
        # Battery SOC
        batteries = list(bess_summary['batteries'].keys())
        soc_values = [bess_summary['batteries'][b]['soc'] * 100 for b in batteries]
        available_capacity = [bess_summary['batteries'][b]['available_capacity'] for b in batteries]
        
        # SOC bars
        bars1 = ax1.bar(batteries, soc_values, color=['blue', 'green', 'red'], alpha=0.7)
        ax1.axhline(y=100, color='red', linestyle='--', alpha=0.5)
        ax1.axhline(y=10, color='orange', linestyle='--', alpha=0.5, label='Blackstart Reserve')
        ax1.set_ylabel('State of Charge (%)')
        ax1.set_title('BESS State of Charge')
        ax1.set_ylim(0, 105)
        
        # Add value labels
        for bar, value in zip(bars1, soc_values):
            height = bar.get_height()
            ax1.text(bar.get_x() + bar.get_width()/2., height + 1,
                    f'{value:.1f}%', ha='center', va='bottom')
        
        # Available capacity
        bars2 = ax2.bar(batteries, available_capacity, color=['lightblue', 'lightgreen', 'lightcoral'], alpha=0.7)
        ax2.set_ylabel('Available Power (MW)')
        ax2.set_title('BESS Available Capacity')
        
        # Add value labels
        for bar, value in zip(bars2, available_capacity):
            height = bar.get_height()
            ax2.text(bar.get_x() + bar.get_width()/2., height + 0.5,
                    f'{value:.1f} MW', ha='center', va='bottom')
        
        # Status indicators
        status_colors = {'standby': 'green', 'charging': 'blue', 'discharging': 'red', 'blackstart': 'purple'}
        for i, battery in enumerate(batteries):
            status = bess_summary['batteries'][battery]['status']
            ax2.text(i, -5, status, ha='center', va='top', 
                    color=status_colors.get(status, 'black'), fontweight='bold')
        
        plt.tight_layout()
        return fig
    
    def plot_frequency_history(self, frequency_history):
        """Plot frequency history"""
        if not frequency_history:
            return None
            
        fig, ax = plt.subplots(figsize=(10, 6))
        
        timestamps = [entry['timestamp'] for entry in frequency_history]
        frequencies = [entry['frequency'] for entry in frequency_history]
        
        ax.plot(timestamps, frequencies, 'b-', linewidth=2, label='System Frequency')
        ax.axhline(y=50.0, color='green', linestyle='-', label='Nominal (50Hz)')
        ax.axhline(y=49.9, color='orange', linestyle='--', alpha=0.7, label='Operational Limits')
        ax.axhline(y=50.1, color='orange', linestyle='--', alpha=0.7)
        
        ax.set_ylabel('Frequency (Hz)')
        ax.set_xlabel('Time')
        ax.set_title('System Frequency History')
        ax.legend()
        ax.grid(True, alpha=0.3)
        
        plt.xticks(rotation=45)
        plt.tight_layout()
        return fig