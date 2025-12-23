"""
Installation script for Attendance System
"""

import os
import sys
import subprocess

def print_header(text):
    """Print formatted header"""
    print("\n" + "="*60)
    print(f" {text}")
    print("="*60)

def check_python_version():
    """Check Python version"""
    print_header("Checking Python Version")
    
    major, minor = sys.version_info[:2]
    print(f"Python version: {major}.{minor}")
    
    if major < 3 or (major == 3 and minor < 8):
        print("❌ Error: Python 3.8 or higher is required!")
        return False
    
    print("✅ Python version OK")
    return True

def create_directories():
    """Create necessary directories"""
    print_header("Creating Directories")
    
    directories = [
        'exports',
        'backups',
        'logs',
        'assets'
    ]
    
    for directory in directories:
        try:
            os.makedirs(directory, exist_ok=True)
            print(f"📁 Created: {directory}")
        except Exception as e:
            print(f"❌ Failed to create {directory}: {e}")
            return False
    
    print("✅ Directories created successfully")
    return True

def create_batch_files():
    """Create batch files for easy startup"""
    print_header("Creating Startup Files")
    
    # Windows batch file
    bat_content = """@echo off
echo Starting Attendance System v2.0...
echo.
python attendance_gui.py
pause
"""
    
    # Linux/Mac shell script
    sh_content = """#!/bin/bash
echo "Starting Attendance System v2.0..."
echo ""
python3 attendance_gui.py
"""
    
    try:
        # Create Windows batch file
        with open('start.bat', 'w') as f:
            f.write(bat_content)
        print("✅ Created start.bat (Windows)")
        
        # Create shell script
        with open('start.sh', 'w') as f:
            f.write(sh_content)
        
        # Make shell script executable
        if os.name != 'nt':  # Not Windows
            os.chmod('start.sh', 0o755)
        print("✅ Created start.sh (Linux/Mac)")
        
    except Exception as e:
        print(f"❌ Failed to create startup files: {e}")
        return False
    
    return True

def create_readme():
    """Create README file"""
    print_header("Creating Documentation")
