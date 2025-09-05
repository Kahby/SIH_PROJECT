#!/usr/bin/env python3
"""
Installation script for Secure Data Wiper application.
"""

import os
import sys
import subprocess
import shutil
from pathlib import Path

def check_python_version():
    """Check if Python version is compatible."""
    if sys.version_info < (3, 8):
        print("Error: Python 3.8 or higher is required")
        sys.exit(1)
    print(f"Python version: {sys.version}")

def install_dependencies():
    """Install required dependencies."""
    print("Installing dependencies...")
    
    try:
        subprocess.check_call([
            sys.executable, "-m", "pip", "install", "-r", "requirements.txt"
        ])
        print("Dependencies installed successfully")
    except subprocess.CalledProcessError as e:
        print(f"Error installing dependencies: {e}")
        sys.exit(1)

def create_directories():
    """Create necessary directories."""
    print("Creating application directories...")
    
    directories = [
        Path.home() / ".secure_data_wiper",
        Path.home() / ".secure_data_wiper" / "logs",
        Path.home() / ".secure_data_wiper" / "audit_logs",
        Path.home() / ".secure_data_wiper" / "certificates",
        Path.home() / ".secure_data_wiper" / "keys",
        Path.home() / ".secure_data_wiper" / "bootable_output"
    ]
    
    for directory in directories:
        directory.mkdir(parents=True, exist_ok=True)
        print(f"Created directory: {directory}")

def create_desktop_shortcut():
    """Create desktop shortcut (Windows only)."""
    if sys.platform == "win32":
        try:
            import winshell
            from win32com.client import Dispatch
            
            desktop = winshell.desktop()
            path = os.path.join(desktop, "Secure Data Wiper.lnk")
            target = os.path.join(os.getcwd(), "main.py")
            wDir = os.getcwd()
            icon = target
            
            shell = Dispatch('WScript.Shell')
            shortcut = shell.CreateShortCut(path)
            shortcut.Targetpath = sys.executable
            shortcut.Arguments = f'"{target}"'
            shortcut.WorkingDirectory = wDir
            shortcut.IconLocation = icon
            shortcut.save()
            
            print("Desktop shortcut created")
        except ImportError:
            print("Note: winshell not available, skipping desktop shortcut creation")
        except Exception as e:
            print(f"Warning: Could not create desktop shortcut: {e}")

def create_start_menu_entry():
    """Create start menu entry (Windows only)."""
    if sys.platform == "win32":
        try:
            import winshell
            
            start_menu = winshell.start_menu()
            programs_folder = os.path.join(start_menu, "Programs")
            app_folder = os.path.join(programs_folder, "Secure Data Wiper")
            
            if not os.path.exists(app_folder):
                os.makedirs(app_folder)
            
            # Create shortcut in start menu
            from win32com.client import Dispatch
            
            shortcut_path = os.path.join(app_folder, "Secure Data Wiper.lnk")
            target = os.path.join(os.getcwd(), "main.py")
            wDir = os.getcwd()
            
            shell = Dispatch('WScript.Shell')
            shortcut = shell.CreateShortCut(shortcut_path)
            shortcut.Targetpath = sys.executable
            shortcut.Arguments = f'"{target}"'
            shortcut.WorkingDirectory = wDir
            shortcut.save()
            
            print("Start menu entry created")
        except ImportError:
            print("Note: winshell not available, skipping start menu entry creation")
        except Exception as e:
            print(f"Warning: Could not create start menu entry: {e}")

def create_uninstaller():
    """Create uninstaller script."""
    print("Creating uninstaller...")
    
    uninstaller_content = '''#!/usr/bin/env python3
"""
Uninstaller for Secure Data Wiper application.
"""

import os
import sys
import shutil
from pathlib import Path

def remove_directories():
    """Remove application directories."""
    directories = [
        Path.home() / ".secure_data_wiper"
    ]
    
    for directory in directories:
        if directory.exists():
            shutil.rmtree(directory)
            print(f"Removed directory: {directory}")

def remove_shortcuts():
    """Remove desktop and start menu shortcuts."""
    if sys.platform == "win32":
        try:
            import winshell
            
            # Remove desktop shortcut
            desktop = winshell.desktop()
            shortcut_path = os.path.join(desktop, "Secure Data Wiper.lnk")
            if os.path.exists(shortcut_path):
                os.remove(shortcut_path)
                print("Removed desktop shortcut")
            
            # Remove start menu entry
            start_menu = winshell.start_menu()
            app_folder = os.path.join(start_menu, "Programs", "Secure Data Wiper")
            if os.path.exists(app_folder):
                shutil.rmtree(app_folder)
                print("Removed start menu entry")
                
        except ImportError:
            print("Note: winshell not available, skipping shortcut removal")
        except Exception as e:
            print(f"Warning: Could not remove shortcuts: {e}")

def main():
    """Main uninstaller function."""
    print("Uninstalling Secure Data Wiper...")
    
    # Confirm uninstallation
    response = input("Are you sure you want to uninstall Secure Data Wiper? (y/N): ")
    if response.lower() != 'y':
        print("Uninstallation cancelled")
        return
    
    remove_directories()
    remove_shortcuts()
    
    print("Secure Data Wiper has been uninstalled successfully")

if __name__ == "__main__":
    main()
'''
    
    with open("uninstall.py", "w") as f:
        f.write(uninstaller_content)
    
    print("Uninstaller created: uninstall.py")

def main():
    """Main installation function."""
    print("=" * 60)
    print("Secure Data Wiper Installation")
    print("=" * 60)
    
    # Check Python version
    check_python_version()
    
    # Install dependencies
    install_dependencies()
    
    # Create directories
    create_directories()
    
    # Create shortcuts (Windows only)
    if sys.platform == "win32":
        create_desktop_shortcut()
        create_start_menu_entry()
    
    # Create uninstaller
    create_uninstaller()
    
    print("\n" + "=" * 60)
    print("Installation completed successfully!")
    print("=" * 60)
    print("\nTo run the application:")
    print("  python main.py")
    print("\nTo uninstall:")
    print("  python uninstall.py")
    print("\nNote: Administrator privileges may be required for some operations.")

if __name__ == "__main__":
    main()
