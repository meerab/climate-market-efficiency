#!/usr/bin/env python3
"""
Startup script for Climate Events Dashboard
==========================================

This script helps start the dashboard with proper configuration.
"""

import os
import subprocess
import sys


def main():
    """Start the Streamlit dashboard."""

    print("🌍 Starting Climate Events & Market Efficiency Dashboard...")
    print("=" * 60)

    # Check if we're in the right directory
    if not os.path.exists("streamlit_app.py"):
        print("❌ Error: streamlit_app.py not found!")
        print("Please run this script from the project root directory.")
        sys.exit(1)

    # Check if requirements are installed
    try:
        import pandas
        import plotly
        import streamlit
        import yfinance

        print("✅ All required packages are installed")
    except ImportError as e:
        print(f"❌ Missing package: {e}")
        print("Please install requirements: pip install -r requirements_dashboard.txt")
        sys.exit(1)

    # Start Streamlit
    print("🚀 Starting dashboard...")
    print("📱 Dashboard will be available at: http://localhost:8501")
    print("🛑 Press Ctrl+C to stop the dashboard")
    print("=" * 60)

    try:
        subprocess.run(
            [
                sys.executable,
                "-m",
                "streamlit",
                "run",
                "streamlit_app.py",
                "--server.port",
                "8501",
                "--server.address",
                "localhost",
                "--server.headless",
                "true",
                "--browser.gatherUsageStats",
                "false",
            ]
        )
    except KeyboardInterrupt:
        print("\n🛑 Dashboard stopped by user")
    except Exception as e:
        print(f"❌ Error starting dashboard: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
