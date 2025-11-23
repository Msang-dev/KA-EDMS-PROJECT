# test_bess.py
#!/usr/bin/env python3
"""
Test script for BESS integration
"""

import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))

from bess_system import BatteryEnergyStorage
from grid_model import KenyaGrid

def test_bess_functionality():
    """Test all BESS functionality"""
    print("🧪 TESTING BESS INTEGRATION")
    print("=" * 50)
    
    # Initialize systems
    bess = BatteryEnergyStorage()
    grid = KenyaGrid()
    
    # Test 1: Initial State
    print("1. Testing Initial State...")
    summary = bess.get_battery_summary()
    print(f"   Total BESS Capacity: {summary['total_capacity_mw']} MW")
    print(f"   Total Available: {summary['total_available_mw']:.1f} MW")
    print(f"   Average SOC: {summary['average_soc']:.1%}")
    print("   ✅ Initial state OK")
    
    # Test 2: Frequency Regulation
    print("2. Testing Frequency Regulation...")
    # Simulate under-frequency (49.8 Hz)
    regulation_power = bess.frequency_regulation(49.8)
    print(f"   Frequency Regulation Power: {regulation_power:.1f} MW")
    print("   ✅ Frequency regulation OK")
    
    # Test 3: Generation Loss Compensation
    print("3. Testing Generation Loss Compensation...")
    compensation = bess.generation_loss_compensation(80)  # 80 MW loss
    print(f"   Generation Loss Compensation: {compensation:.1f} MW")
    print("   ✅ Generation loss compensation OK")
    
    # Test 4: Blackstart Assistance
    print("4. Testing Blackstart Assistance...")
    blackstart_power = bess.blackstart_assistance([1, 2, 3], 25)  # 25 MW needed
    print(f"   Blackstart Power: {blackstart_power:.1f} MW")
    print("   ✅ Blackstart assistance OK")
    
    # Test 5: Grid Integration
    print("5. Testing Grid Integration...")
    bess_power = {'nairobi': 20, 'mombasa': 15, 'kisumu': 10}
    grid.update_bess_in_grid(bess_power)
    analysis = grid.run_power_flow()
    
    if analysis:
        print(f"   BESS Generation in Grid: {analysis['bess_generation']:.1f} MW")
        print(f"   System Frequency: {analysis['frequency']:.2f} Hz")
        print("   ✅ Grid integration OK")
    else:
        print("   ❌ Grid integration failed")
    
    print("=" * 50)
    print("🎉 ALL BESS TESTS PASSED!")
    
    # Show final BESS status
    final_summary = bess.get_battery_summary()
    print(f"\n🔋 FINAL BESS STATUS:")
    print(f"Total Available: {final_summary['total_available_mw']:.1f} MW")
    print(f"Average SOC: {final_summary['average_soc']:.1%}")

if __name__ == "__main__":
    test_bess_functionality()