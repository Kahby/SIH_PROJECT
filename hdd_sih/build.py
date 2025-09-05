#!/usr/bin/env python3
"""
Build script for creating executable versions of Secure Data Wiper.
"""

import os
import sys
import subprocess
import shutil
from pathlib import Path

def check_pyinstaller():
    """Check if PyInstaller is available."""
    try:
        import PyInstaller
        print(f"PyInstaller version: {PyInstaller.__version__}")
        return True
    except ImportError:
        print("PyInstaller not found. Installing...")
        try:
            subprocess.check_call([
                sys.executable, "-m", "pip", "install", "pyinstaller"
            ])
            return True
        except subprocess.CalledProcessError:
            print("Error installing PyInstaller")
            return False

def create_spec_file():
    """Create PyInstaller spec file."""
    spec_content = '''# -*- mode: python ; coding: utf-8 -*-

block_cipher = None

a = Analysis(
    ['main.py'],
    pathex=[],
    binaries=[],
    datas=[
        ('src', 'src'),
        ('requirements.txt', '.'),
    ],
    hiddenimports=[
        'PyQt6.QtCore',
        'PyQt6.QtGui',
        'PyQt6.QtWidgets',
        'cryptography',
        'reportlab',
        'psutil',
        'wmi',
    ],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
    win_no_prefer_redirects=False,
    win_private_assemblies=False,
    cipher=block_cipher,
    noarchive=False,
)

pyz = PYZ(a.pure, a.zipped_data, cipher=block_cipher)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.zipfiles,
    a.datas,
    [],
    name='SecureDataWiper',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=False,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon='assets/icon.ico' if os.path.exists('assets/icon.ico') else None,
)
'''
    
    with open("SecureDataWiper.spec", "w") as f:
        f.write(spec_content)
    
    print("PyInstaller spec file created")

def build_executable():
    """Build the executable using PyInstaller."""
    print("Building executable...")
    
    try:
        # Build with PyInstaller
        cmd = [
            "pyinstaller",
            "--clean",
            "--noconfirm",
            "SecureDataWiper.spec"
        ]
        
        subprocess.check_call(cmd)
        print("Executable built successfully")
        
        # Check if executable was created
        exe_path = Path("dist") / "SecureDataWiper.exe"
        if exe_path.exists():
            print(f"Executable created: {exe_path}")
            return str(exe_path)
        else:
            print("Error: Executable not found after build")
            return None
            
    except subprocess.CalledProcessError as e:
        print(f"Error building executable: {e}")
        return None

def create_installer_script():
    """Create installer script for the executable."""
    installer_content = '''@echo off
echo Installing Secure Data Wiper...

REM Create application directory
set "APP_DIR=%PROGRAMFILES%\\Secure Data Wiper"
if not exist "%APP_DIR%" mkdir "%APP_DIR%"

REM Copy executable
copy "SecureDataWiper.exe" "%APP_DIR%\\"

REM Create desktop shortcut
set "DESKTOP=%USERPROFILE%\\Desktop"
echo Set oWS = WScript.CreateObject("WScript.Shell") > CreateShortcut.vbs
echo sLinkFile = "%DESKTOP%\\Secure Data Wiper.lnk" >> CreateShortcut.vbs
echo Set oLink = oWS.CreateShortcut(sLinkFile) >> CreateShortcut.vbs
echo oLink.TargetPath = "%APP_DIR%\\SecureDataWiper.exe" >> CreateShortcut.vbs
echo oLink.WorkingDirectory = "%APP_DIR%" >> CreateShortcut.vbs
echo oLink.Save >> CreateShortcut.vbs
cscript CreateShortcut.vbs
del CreateShortcut.vbs

REM Create start menu entry
set "START_MENU=%APPDATA%\\Microsoft\\Windows\\Start Menu\\Programs"
if not exist "%START_MENU%\\Secure Data Wiper" mkdir "%START_MENU%\\Secure Data Wiper"
echo Set oWS = WScript.CreateObject("WScript.Shell") > CreateStartMenuShortcut.vbs
echo sLinkFile = "%START_MENU%\\Secure Data Wiper\\Secure Data Wiper.lnk" >> CreateStartMenuShortcut.vbs
echo Set oLink = oWS.CreateShortcut(sLinkFile) >> CreateStartMenuShortcut.vbs
echo oLink.TargetPath = "%APP_DIR%\\SecureDataWiper.exe" >> CreateStartMenuShortcut.vbs
echo oLink.WorkingDirectory = "%APP_DIR%" >> CreateStartMenuShortcut.vbs
echo oLink.Save >> CreateStartMenuShortcut.vbs
cscript CreateStartMenuShortcut.vbs
del CreateStartMenuShortcut.vbs

echo Installation completed successfully!
pause
'''
    
    with open("install_executable.bat", "w") as f:
        f.write(installer_content)
    
    print("Installer script created: install_executable.bat")

def create_portable_package():
    """Create a portable package."""
    print("Creating portable package...")
    
    portable_dir = Path("portable")
    if portable_dir.exists():
        shutil.rmtree(portable_dir)
    
    portable_dir.mkdir()
    
    # Copy executable
    exe_path = Path("dist") / "SecureDataWiper.exe"
    if exe_path.exists():
        shutil.copy2(exe_path, portable_dir / "SecureDataWiper.exe")
    
    # Copy configuration files
    config_files = ["requirements.txt", "README.md"]
    for config_file in config_files:
        if Path(config_file).exists():
            shutil.copy2(config_file, portable_dir / config_file)
    
    # Create portable launcher
    launcher_content = '''@echo off
echo Starting Secure Data Wiper (Portable)...

REM Set portable mode
set PORTABLE_MODE=1

REM Start application
SecureDataWiper.exe

pause
'''
    
    with open(portable_dir / "run.bat", "w") as f:
        f.write(launcher_content)
    
    # Create portable README
    readme_content = '''# Secure Data Wiper - Portable Version

This is a portable version of Secure Data Wiper that can be run from any location.

## Usage

1. Run `run.bat` to start the application
2. The application will create its configuration files in the same directory

## Requirements

- Windows 10 or later
- Administrator privileges (for device access)

## Files

- `SecureDataWiper.exe` - Main application executable
- `run.bat` - Portable launcher script
- `README.md` - This file

## Notes

- This portable version stores all data in the application directory
- No installation is required
- Can be run from USB drives or network locations
'''
    
    with open(portable_dir / "README.md", "w") as f:
        f.write(readme_content)
    
    print(f"Portable package created: {portable_dir}")

def create_bootable_iso():
    """Create bootable ISO for offline use."""
    print("Creating bootable ISO...")
    
    try:
        from src.utils.bootable_creator import BootableCreator
        
        creator = BootableCreator()
        result = creator.create_bootable_iso()
        
        if result["success"]:
            print(f"Bootable ISO created: {result['output_path']}")
        else:
            print(f"Error creating bootable ISO: {result['error']}")
            
    except Exception as e:
        print(f"Error creating bootable ISO: {e}")

def main():
    """Main build function."""
    print("=" * 60)
    print("Secure Data Wiper Build Script")
    print("=" * 60)
    
    # Check PyInstaller
    if not check_pyinstaller():
        print("Cannot proceed without PyInstaller")
        sys.exit(1)
    
    # Create spec file
    create_spec_file()
    
    # Build executable
    exe_path = build_executable()
    if not exe_path:
        print("Build failed")
        sys.exit(1)
    
    # Create installer script
    create_installer_script()
    
    # Create portable package
    create_portable_package()
    
    # Create bootable ISO (optional)
    response = input("Create bootable ISO? (y/N): ")
    if response.lower() == 'y':
        create_bootable_iso()
    
    print("\n" + "=" * 60)
    print("Build completed successfully!")
    print("=" * 60)
    print(f"Executable: {exe_path}")
    print("Installer: install_executable.bat")
    print("Portable: portable/")
    print("\nNote: Administrator privileges may be required to run the application.")

if __name__ == "__main__":
    main()
