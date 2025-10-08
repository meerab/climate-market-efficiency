#!/usr/bin/env python3
"""
NOAA Data Extraction Script
===========================

This script extracts the compressed NOAA data files when needed for analysis.
The original 1.3GB NOAA data has been compressed to 247MB to optimize repository size.

Usage:
    python extract_noaa_data.py

Author: Research Assistant
Date: January 2025
"""

import os
import subprocess
import sys
import tarfile


def extract_noaa_data():
    """Extract the compressed NOAA data files."""
    print("NOAA Data Extraction")
    print("=" * 30)

    # Check if compressed file exists
    compressed_file = "noaa_data_compressed.tar.gz"
    if not os.path.exists(compressed_file):
        print(f"❌ Error: {compressed_file} not found!")
        print("Please ensure the compressed NOAA data file is in the project root.")
        return False

    # Check if noaa_data directory already exists
    if os.path.exists("noaa_data"):
        print("⚠️  Warning: noaa_data directory already exists.")
        response = input("Do you want to overwrite it? (y/N): ")
        if response.lower() != "y":
            print("Extraction cancelled.")
            return False
        print("Removing existing noaa_data directory...")
        subprocess.run(["rm", "-rf", "noaa_data"], check=True)

    # Extract the compressed file
    print(f"Extracting {compressed_file}...")
    try:
        with tarfile.open(compressed_file, "r:gz") as tar:
            tar.extractall()
        print("✅ NOAA data extracted successfully!")

        # Verify extraction
        if os.path.exists("noaa_data"):
            file_count = len([f for f in os.listdir("noaa_data") if f.endswith(".csv")])
            print(f"✅ Extracted {file_count} CSV files to noaa_data/ directory")
            return True
        else:
            print("❌ Error: Extraction failed - noaa_data directory not created")
            return False

    except Exception as e:
        print(f"❌ Error extracting data: {e}")
        return False


def check_disk_space():
    """Check available disk space before extraction."""
    try:
        result = subprocess.run(["df", "-h", "."], capture_output=True, text=True)
        lines = result.stdout.strip().split("\n")
        if len(lines) > 1:
            available_space = lines[1].split()[3]
            print(f"Available disk space: {available_space}")
            return True
    except:
        print("Could not check disk space")
    return True


def main():
    """Main function."""
    print("This script will extract the compressed NOAA data files.")
    print("The compressed file is 247MB and will extract to ~1.3GB.")
    print()

    # Check disk space
    check_disk_space()
    print()

    # Ask for confirmation
    response = input("Do you want to proceed with extraction? (y/N): ")
    if response.lower() != "y":
        print("Extraction cancelled.")
        return

    # Extract data
    success = extract_noaa_data()

    if success:
        print("\n" + "=" * 30)
        print("✅ NOAA data extraction completed successfully!")
        print("You can now run analysis scripts that require NOAA data.")
        print("\nTo compress the data again (to save space):")
        print("  tar -czf noaa_data_compressed.tar.gz noaa_data/")
        print("  rm -rf noaa_data/")
    else:
        print("\n❌ NOAA data extraction failed!")
        sys.exit(1)


if __name__ == "__main__":
    main()
