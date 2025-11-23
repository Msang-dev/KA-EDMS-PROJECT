# src/main_controller.py (Updated with BESS)
import time
from datetime import datetime

class KAEDMSController:
    def __init__(self):
        print("🚀 Initializing KA-EDMS System with BESS...")
        
        # Import our modules
        from grid_model import KenyaGrid
        from data_handler import KenyaPowerData
        from visualization import GridVisualizer
        from bess_system import BatteryEnergyStorage
        
        # Initialize components
        self.grid = KenyaGrid()
        self.data_handler = KenyaPowerData()
        self.visualizer = GridVisualizer(self.grid)
        self.bess = BatteryEnergyStorage()
        
        self.cycle_count = 0
        self.results_history = []
        self.generation_outage = False
        self.outage_magnitude = 0
        self.blackstart_scenario = False
        
        print("✅ KA-EDMS System with 100MW BESS Ready!")
    
    def run_single_cycle(self):
        """Run one complete operational cycle with BESS"""
        self.cycle_count += 1
        print(f"\n🔄 Cycle {self.cycle_count} - {datetime.now()}")
        
        # Step 1: Get real-time data
        print("📡 Fetching real-time data...")
        real_time_data = self.data_handler.get_real_time_data()
        
        # Step 2: Update grid model
        print("🔄 Updating grid model...")
        self.update_grid_with_real_data(real_time_data)
        
        # Step 3: Check for special scenarios
        self.check_special_scenarios()
        
        # Step 4: BESS Frequency Regulation
        print("🔋 BESS Frequency Regulation...")
        bess_power = self.run_bess_frequency_regulation()
        
        # Step 5: Run power flow with BESS
        print("⚡ Running power flow analysis with BESS...")
        analysis = self.grid.run_power_flow(bess_power)
        
        if analysis:
            # Step 6: BESS State Update
            self.update_bess_state(analysis, bess_power)
            
            # Step 7: Display results
            self.display_results(analysis, real_time_data, bess_power)
            
            # Step 8: Save to history
            self.results_history.append({
                'cycle': self.cycle_count,
                'timestamp': datetime.now(),
                'analysis': analysis,
                'load_data': real_time_data,
                'bess_power': bess_power,
                'bess_summary': self.bess.get_battery_summary()
            })
            
            return True
        else:
            print("❌ Cycle failed")
            return False
    
    def run_bess_frequency_regulation(self):
        """Run BESS frequency regulation"""
        # Get current frequency (from previous cycle or estimate)
        current_frequency = getattr(self.grid, 'system_frequency', 50.0)
        
        # Run frequency regulation
        total_bess_power = self.bess.frequency_regulation(current_frequency)
        
        # Distribute power among BESS units
        bess_power = {}
        bess_summary = self.bess.get_battery_summary()
        
        for battery_id, battery in bess_summary['batteries'].items():
            # Simple proportional distribution based on available capacity
            if battery['available_capacity'] > 0:
                share = battery['available_capacity'] / bess_summary['total_available_mw']
                bess_power[battery_id] = total_bess_power * share
            else:
                bess_power[battery_id] = 0
        
        return bess_power
    
    def check_special_scenarios(self):
        """Check for generation outages or blackstart scenarios"""
        # Simulate random generation outage (5% chance each cycle)
        if np.random.random() < 0.05 and not self.generation_outage:
            self.generation_outage = True
            self.outage_magnitude = np.random.uniform(50, 200)  # 50-200 MW outage
            print(f"🚨 GENERATION OUTAGE: {self.outage_magnitude:.1f} MW lost!")
            
            # Activate BESS compensation
            compensation = self.bess.generation_loss_compensation(self.outage_magnitude)
            print(f"🔋 BESS Compensation: {compensation:.1f} MW")
        
        # Reset outage after some time (20% chance each cycle)
        if self.generation_outage and np.random.random() < 0.2:
            self.generation_outage = False
            self.outage_magnitude = 0
            print("✅ Generation restored - BESS returning to normal operation")
        
        # Blackstart scenario (2% chance)
        if np.random.random() < 0.02 and not self.blackstart_scenario:
            self.blackstart_scenario = True
            print("⚫ BLACKSTART SCENARIO: Simulating grid blackout...")
            
            # Simulate blackstart assistance
            blackstart_power = self.bess.blackstart_assistance(
                blacked_out_buses=[1, 2, 3],  # Main load buses
                required_power_mw=30
            )
            print(f"🔦 BESS Blackstart Power: {blackstart_power:.1f} MW")
        
        # Reset blackstart scenario
        if self.blackstart_scenario and np.random.random() < 0.3:
            self.blackstart_scenario = False
            print("💡 Blackstart scenario complete - Grid restored")
    
    def update_bess_state(self, analysis, bess_power):
        """Update BESS state based on actual power flow"""
        # This would normally use actual measurements
        # For simulation, we'll use the scheduled power
        time_interval = 300 / 3600  # 5 minutes in hours
        
        for battery_id, power in bess_power.items():
            self.bess.update_state_of_charge(battery_id, power, time_interval)
    
    def update_grid_with_real_data(self, load_data):
        """Update grid with real-time load data"""
        # Update Nairobi load (bus 1)
        self.grid.ppc['bus'][0, 2] = load_data['nairobi']
        self.grid.ppc['bus'][0, 3] = load_data['nairobi'] * 0.3
        
        # Update Mombasa load (bus 2)
        self.grid.ppc['bus'][1, 2] = load_data['mombasa']
        self.grid.ppc['bus'][1, 3] = load_data['mombasa'] * 0.3
        
        # Update Kisumu load (bus 3)
        self.grid.ppc['bus'][2, 2] = load_data['kisumu'] 
        self.grid.ppc['bus'][2, 3] = load_data['kisumu'] * 0.3
        
        # Apply generation outage if active
        if self.generation_outage:
            # Reduce generation (simplified - reduce Olkaria)
            original_gen = self.grid.ppc['gen'][0, 1]
            self.grid.ppc['gen'][0, 1] = max(0, original_gen - self.outage_magnitude)
    
    def display_results(self, analysis, load_data, bess_power):
        """Display analysis results with BESS information"""
        bess_summary = self.bess.get_battery_summary()
        
        print("\n📊 SYSTEM ANALYSIS RESULTS:")
        print("=" * 50)
        print(f"National Load: {load_data['national']:.1f} MW")
        print(f"Total Generation: {analysis['total_generation']:.1f} MW")
        print(f"BESS Contribution: {analysis['bess_generation']:+.1f} MW")
        print(f"System Losses: {analysis['losses']:.1f} MW")
        print(f"System Frequency: {analysis['frequency']:.2f} Hz")
        print(f"Power Balance: {analysis['power_balance']:+.1f} MW")
        
        # BESS Status
        print(f"\n🔋 BESS STATUS:")
        print(f"Total Available: {bess_summary['total_available_mw']:.1f} MW")
        print(f"Average SOC: {bess_summary['average_soc']:.1%}")
        
        for battery_id, battery in bess_summary['batteries'].items():
            status_icon = "🟢" if battery['status'] == 'standby' else "🔵" if battery['status'] == 'charging' else "🔴"
            print(f"  {battery_id.title()}: {battery['available_capacity']:.1f} MW "
                  f"({battery['soc']:.1%} SOC) {status_icon} {battery['status']}")
        
        # Check for violations
        if analysis['violations']['voltage']:
            print(f"🚨 Voltage violations at buses: {[i+1 for i in analysis['violations']['voltage']]}")
        else:
            print("✅ All voltages within limits")
        
        # Special scenarios
        if self.generation_outage:
            print(f"🚨 ACTIVE: Generation Outage ({self.outage_magnitude:.1f} MW)")
        if self.blackstart_scenario:
            print("⚫ ACTIVE: Blackstart Scenario")
    
    def run_continuous(self, interval=300):
        """Run continuous simulation with BESS"""
        print(f"\n🎯 Starting continuous simulation with BESS ({interval}s intervals)")
        print("Press Ctrl+C to stop")
        
        try:
            while True:
                success = self.run_single_cycle()
                if success and self.cycle_count == 1:
                    # Show visualization after first successful cycle
                    self.show_visualization()
                
                print(f"\n⏰ Next cycle in {interval} seconds...")
                time.sleep(interval)
                
        except KeyboardInterrupt:
            print("\n🛑 Simulation stopped by user")
    
    def show_visualization(self):
        """Show visualization of latest results"""
        if self.results_history:
            latest = self.results_history[-1]
            
            # Show enhanced visualization with BESS
            fig1 = self.visualizer.plot_voltage_profile(latest['analysis'])
            fig2 = self.visualizer.plot_system_summary(latest['analysis'])
            fig3 = self.visualizer.plot_bess_status(latest['bess_summary'])
            
            print("\n📈 Visualization displayed. Close plots to continue...")
            plt.show()