# main.py
#!/usr/bin/env python3
"""
KA-EDMS - Kenya Advanced Electricity Dispatch Management System
Main Entry Point for Student Project
"""

import argparse
import sys
import os

# Add src to Python path
sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))

def main():
    print("""
    ╔══════════════════════════════════════════════╗
    ║           KA-EDMS SYSTEM STARTING           ║
    ║    Kenya Advanced Electricity Dispatch      ║
    ║          Management System v1.0             ║
    ║              Student Edition                ║
    ╚══════════════════════════════════════════════╝
    """)
    
    parser = argparse.ArgumentParser(description='KA-EDMS Student Project')
    parser.add_argument('--single', action='store_true', help='Run single cycle')
    parser.add_argument('--continuous', action='store_true', help='Run continuously')
    parser.add_argument('--interval', type=int, default=300, help='Simulation interval in seconds')
    parser.add_argument('--bess-test', action='store_true', help='Test BESS functionality')
    args = parser.parse_args()
    
    try:
        from main_controller import KAEDMSController
        controller = KAEDMSController()
        
        if args.single:
            # Run one cycle
            controller.run_single_cycle()
            controller.show_visualization()
        elif args.continuous:
            # Run continuously
            controller.run_continuous(interval=args.interval)
        else:
            # Default: run one cycle
            print("💡 Tip: Use --continuous for continuous operation")
            controller.run_single_cycle()
            controller.show_visualization()
            
    except KeyboardInterrupt:
        print("\n👋 KA-EDMS stopped by user")
    except Exception as e:
        print(f"❌ Error: {e}")
        print("💡 Make sure you activated the virtual environment!")
        sys.exit(1)

if __name__ == "__main__":
    main()