# src/config.py
import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    # Simulation Settings
    SIMULATION_INTERVAL = 300  # 5 minutes
    BASE_MVA = 100
    VOLTAGE_LIMITS = (0.95, 1.05)
    
    # Data Settings
    DATA_DIR = 'data'
    LOGGING_LEVEL = 'INFO'
    
    # Visualization
    PLOT_STYLE = 'seaborn'
    
    @staticmethod
    def get_project_root():
        """Get the project root directory"""
        return os.path.dirname(os.path.dirname(os.path.abspath(__file__)))