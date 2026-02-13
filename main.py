#!/usr/bin/env python3
"""
Smart Sales & Inventory Management System
A mini ERP system for business analytics and inventory tracking
"""

import sys
import argparse
from src.database.db_manager import DatabaseManager
from src.database.sample_data import generate_sample_data
from src.analytics.reports import SalesAnalyzer

def main():
    parser = argparse.ArgumentParser(
        description="Smart Sales & Inventory Management System"
    )
    parser.add_argument(
        '--setup', 
        action='store_true',
        help="Initialize database and generate sample data"
    )
    parser.add_argument(
        '--dashboard', 
        action='store_true',
        help="Launch the Streamlit dashboard"
    )
    
    args = parser.parse_args()
    
    if args.setup:
        print("🚀 Setting up Smart Inventory System...")
        generate_sample_data()
        print("✨ Setup complete! Run with --dashboard to start the app.")
    
    elif args.dashboard:
        print("📊 Launching dashboard...")
        import streamlit.web.cli as stcli
        import os
        sys.argv = ["streamlit", "run", "src/dashboard/app.py"]
        sys.exit(stcli.main())
    
    else:
        parser.print_help()

if __name__ == "__main__":
    main()