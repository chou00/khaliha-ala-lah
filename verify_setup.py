#!/usr/bin/env python3
"""
Setup Verification Script
Verifies that all components are properly installed and configured
"""

import sys
import os

def check_python_version():
    """Check Python version"""
    version = sys.version_info
    if version.major == 3 and version.minor >= 10:
        print(f"✓ Python {version.major}.{version.minor}.{version.micro} (OK)")
        return True
    else:
        print(f"✗ Python {version.major}.{version.minor}.{version.micro} (Requires 3.10+)")
        return False

def check_imports():
    """Check required Python packages"""
    required_packages = [
        ('fastapi', 'FastAPI'),
        ('uvicorn', 'Uvicorn'),
        ('pydantic', 'Pydantic'),
        ('sklearn', 'scikit-learn'),
        ('numpy', 'NumPy'),
        ('pandas', 'Pandas'),
        ('streamlit', 'Streamlit'),
        ('plotly', 'Plotly'),
        ('ryu', 'Ryu'),
        ('psutil', 'psutil'),
        ('requests', 'requests'),
    ]
    
    all_ok = True
    for module_name, display_name in required_packages:
        try:
            __import__(module_name)
            print(f"✓ {display_name} (OK)")
        except ImportError:
            print(f"✗ {display_name} (MISSING)")
            all_ok = False
    
    return all_ok

def check_directories():
    """Check required directories exist"""
    required_dirs = [
        'fog_api',
        'dashboard',
        'mininet',
        'ryu_controller',
        'logs',
        'models',
        'diagrams',
    ]
    
    all_ok = True
    for dir_name in required_dirs:
        if os.path.exists(dir_name):
            print(f"✓ {dir_name}/ (OK)")
        else:
            print(f"✗ {dir_name}/ (MISSING)")
            all_ok = False
    
    return all_ok

def check_files():
    """Check required files exist"""
    required_files = [
        'requirements.txt',
        'run.sh',
        'README.md',
        'fog_api/main.py',
        'fog_api/model.py',
        'fog_api/features.py',
        'fog_api/schemas.py',
        'dashboard/app.py',
        'mininet/topology.py',
        'ryu_controller/controller.py',
    ]
    
    all_ok = True
    for file_name in required_files:
        if os.path.exists(file_name):
            print(f"✓ {file_name} (OK)")
        else:
            print(f"✗ {file_name} (MISSING)")
            all_ok = False
    
    return all_ok

def main():
    """Main verification function"""
    print("=" * 50)
    print("Fog AI Anomaly Detection - Setup Verification")
    print("=" * 50)
    print()
    
    print("Checking Python version...")
    python_ok = check_python_version()
    print()
    
    print("Checking Python packages...")
    imports_ok = check_imports()
    print()
    
    print("Checking directories...")
    dirs_ok = check_directories()
    print()
    
    print("Checking files...")
    files_ok = check_files()
    print()
    
    print("=" * 50)
    if python_ok and imports_ok and dirs_ok and files_ok:
        print("✓ All checks passed! System is ready.")
        return 0
    else:
        print("✗ Some checks failed. Please review the output above.")
        return 1

if __name__ == '__main__':
    sys.exit(main())

