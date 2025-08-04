#!/usr/bin/env python3
"""
Mobile Pro - Local Setup Script for macOS
This script helps set up the Mobile Pro system locally on your Mac
"""

import os
import sys
import subprocess
import shutil
from pathlib import Path

def run_command(cmd, description=""):
    """Run a command and handle errors"""
    print(f"📋 {description}")
    print(f"🔧 Running: {cmd}")
    try:
        result = subprocess.run(cmd, shell=True, check=True, capture_output=True, text=True)
        print(f"✅ Success: {description}")
        return result.stdout
    except subprocess.CalledProcessError as e:
        print(f"❌ Error: {description}")
        print(f"Error output: {e.stderr}")
        return None

def check_prerequisites():
    """Check if required tools are installed"""
    print("🔍 Checking prerequisites...")
    
    # Check Python
    python_version = run_command("python3 --version", "Checking Python 3")
    if not python_version:
        print("❌ Python 3 is required. Install from https://python.org")
        return False
    
    # Check if pip is available
    pip_version = run_command("python3 -m pip --version", "Checking pip")
    if not pip_version:
        print("❌ pip is required. Please install pip")
        return False
    
    print("✅ All prerequisites met!")
    return True

def setup_virtual_environment():
    """Create and setup virtual environment"""
    print("🔧 Setting up virtual environment...")
    
    venv_path = Path("mobile_pro_env")
    
    if venv_path.exists():
        print("📁 Virtual environment already exists")
    else:
        run_command("python3 -m venv mobile_pro_env", "Creating virtual environment")
    
    # Install Flask in virtual environment
    activate_cmd = "source mobile_pro_env/bin/activate && "
    run_command(f"{activate_cmd}pip install flask", "Installing Flask")
    
    return True

def create_run_script():
    """Create a script to easily run the system"""
    run_script_content = '''#!/bin/bash
echo "🚀 Starting Mobile Pro System..."
echo "📱 Cellphone Retail Store Management"
echo ""

# Activate virtual environment
source mobile_pro_env/bin/activate

# Run the demo server
python3 demo_server.py
'''
    
    with open("run_mobile_pro.sh", "w") as f:
        f.write(run_script_content)
    
    # Make it executable
    os.chmod("run_mobile_pro.sh", 0o755)
    print("✅ Created run script: run_mobile_pro.sh")

def create_readme():
    """Create a README for local setup"""
    readme_content = '''# Mobile Pro - Local Setup

## 🚀 Quick Start

1. **Run the system:**
   ```bash
   ./run_mobile_pro.sh
   ```

2. **Open your browser:**
   - Main Interface: http://localhost:5000
   - Data Models: http://localhost:5000/doctypes
   - API Stats: http://localhost:5000/api/stats

## 📋 What's Included

### ✅ Completed Modules
- **POS System** - Advanced point of sale with inventory tracking
- **Device Repair** - Complete repair lifecycle management
- **Device Rental** - Equipment rental with contracts and deposits
- **Subscription Management** - Recurring service plans with usage tracking
- **Customer Support** - Ticketing system with escalation (in progress)

### 🚧 In Development
- Internal Task Management
- Sales Agent Portal
- Customer Portal
- Business Intelligence Dashboards

## 🛠 Manual Setup (if needed)

If the automated setup doesn't work:

```bash
# Create virtual environment
python3 -m venv mobile_pro_env

# Activate it
source mobile_pro_env/bin/activate

# Install Flask
pip install flask

# Run the server
python3 demo_server.py
```

## 📊 System Architecture

The system is built using the Frappe framework structure with:
- **8 Custom DocTypes** for data management
- **Advanced Business Logic** in Python controllers
- **API Endpoints** for integration
- **Role-based Permissions** for security

## 🔧 Features

### POS System
- Real-time inventory updates
- Serial number tracking
- Commission calculations
- Multiple payment methods

### Device Repair
- Repair status tracking
- Technician assignment
- Cost estimation
- Customer notifications

### Device Rental
- Rental agreements
- Security deposits
- Late fee calculations
- Condition monitoring

### Subscription Management
- Service plan management
- Usage tracking
- Auto-renewals
- Plan upgrades

## 📞 Support

This is a demonstration system showing the complete data structure and business logic for a cellphone retail store management system.

Built with ❤️ using Frappe Framework principles.
'''
    
    with open("README_LOCAL.md", "w") as f:
        f.write(readme_content)
    print("✅ Created README_LOCAL.md")

def main():
    print("🏗️  Mobile Pro - Local Setup for macOS")
    print("="*50)
    
    if not check_prerequisites():
        sys.exit(1)
    
    print("\n🔧 Setting up Mobile Pro locally...")
    
    # Setup virtual environment
    if not setup_virtual_environment():
        print("❌ Failed to setup virtual environment")
        sys.exit(1)
    
    # Create run script
    create_run_script()
    
    # Create README
    create_readme()
    
    print("\n🎉 Setup Complete!")
    print("="*50)
    print("📋 To run Mobile Pro:")
    print("   ./run_mobile_pro.sh")
    print("")
    print("🌐 Then open: http://localhost:5000")
    print("")
    print("📖 See README_LOCAL.md for more details")

if __name__ == "__main__":
    main()