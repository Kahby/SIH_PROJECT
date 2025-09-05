#!/usr/bin/env python3
"""
USB Drive Diagnostic Tool
Helps diagnose issues with USB drive detection and access.
"""

import sys
import os
import subprocess
from pathlib import Path

def check_admin_privileges():
    """Check if running with administrator privileges."""
    try:
        import ctypes
        is_admin = ctypes.windll.shell32.IsUserAnAdmin() != 0
        print(f"Administrator privileges: {'Yes' if is_admin else 'No'}")
        return is_admin
    except Exception as e:
        print(f"Error checking admin privileges: {e}")
        return False

def list_wmi_devices():
    """List devices using WMI."""
    print("\n=== WMI Device Detection ===")
    try:
        import wmi
        c = wmi.WMI()
        
        print("Physical Disks:")
        for disk in c.Win32_DiskDrive():
            print(f"  Index: {disk.Index}")
            print(f"  Model: {disk.Model}")
            print(f"  Size: {disk.Size} bytes ({int(disk.Size) / (1024**3):.2f} GB)" if disk.Size else "Size: Unknown")
            print(f"  Interface: {disk.InterfaceType}")
            print(f"  Serial: {disk.SerialNumber}")
            print(f"  Device Path: \\\\.\\PhysicalDrive{disk.Index}")
            print()
        
        print("Logical Disks:")
        for logical_disk in c.Win32_LogicalDisk():
            if logical_disk.DriveType == 3:  # Local disk
                print(f"  Drive: {logical_disk.DeviceID}")
                print(f"  Size: {logical_disk.Size} bytes ({int(logical_disk.Size) / (1024**3):.2f} GB)" if logical_disk.Size else "Size: Unknown")
                print(f"  Free: {logical_disk.FreeSpace} bytes ({int(logical_disk.FreeSpace) / (1024**3):.2f} GB)" if logical_disk.FreeSpace else "Free: Unknown")
                print()
                
    except ImportError:
        print("WMI module not available")
    except Exception as e:
        print(f"Error with WMI: {e}")

def test_device_access():
    """Test access to physical devices."""
    print("\n=== Device Access Test ===")
    
    # Test access to PhysicalDrive0, 1, 2, etc.
    for i in range(5):
        device_path = f"\\\\.\\PhysicalDrive{i}"
        print(f"Testing {device_path}...")
        
        try:
            import win32file
            handle = win32file.CreateFile(
                device_path,
                win32file.GENERIC_READ,
                win32file.FILE_SHARE_READ | win32file.FILE_SHARE_WRITE,
                None,
                win32file.OPEN_EXISTING,
                0,
                None
            )
            
            size = win32file.GetFileSize(handle)
            win32file.CloseHandle(handle)
            
            print(f"  ✓ Accessible, Size: {size} bytes ({size / (1024**3):.2f} GB)")
            
        except Exception as e:
            print(f"  ✗ Not accessible: {e}")

def run_diskpart_list():
    """Run diskpart to list disks."""
    print("\n=== Diskpart Output ===")
    try:
        result = subprocess.run(
            ["diskpart"],
            input="list disk\nexit\n",
            capture_output=True, text=True, timeout=30
        )
        
        if result.returncode == 0:
            print("Diskpart output:")
            print(result.stdout)
        else:
            print(f"Diskpart failed: {result.stderr}")
            
    except Exception as e:
        print(f"Error running diskpart: {e}")

def check_usb_devices():
    """Check for USB devices specifically."""
    print("\n=== USB Device Check ===")
    try:
        import wmi
        c = wmi.WMI()
        
        usb_devices = []
        for disk in c.Win32_DiskDrive():
            if disk.InterfaceType and "USB" in disk.InterfaceType.upper():
                usb_devices.append(disk)
        
        if usb_devices:
            print(f"Found {len(usb_devices)} USB device(s):")
            for disk in usb_devices:
                print(f"  Model: {disk.Model}")
                print(f"  Size: {disk.Size} bytes ({int(disk.Size) / (1024**3):.2f} GB)" if disk.Size else "Size: Unknown")
                print(f"  Interface: {disk.InterfaceType}")
                print(f"  Device Path: \\\\.\\PhysicalDrive{disk.Index}")
                print()
        else:
            print("No USB devices detected")
            
    except Exception as e:
        print(f"Error checking USB devices: {e}")

def test_application_detection():
    """Test the application's device detection."""
    print("\n=== Application Device Detection Test ===")
    try:
        from src.wiper.device_detector import DeviceDetector
        
        detector = DeviceDetector()
        devices = detector.get_all_storage_devices()
        
        print(f"Application detected {len(devices)} devices:")
        for device in devices:
            print(f"  Path: {device.device_path}")
            print(f"  Type: {device.device_type}")
            print(f"  Size: {device.size_bytes} bytes ({device.size_bytes / (1024**3):.2f} GB)")
            print(f"  Model: {device.model}")
            print(f"  Interface: {device.interface}")
            print()
            
    except Exception as e:
        print(f"Error testing application detection: {e}")

def main():
    """Run all diagnostic tests."""
    print("=" * 60)
    print("USB Drive Diagnostic Tool")
    print("=" * 60)
    
    # Check admin privileges
    is_admin = check_admin_privileges()
    if not is_admin:
        print("\n⚠️  WARNING: Not running as administrator!")
        print("   Some tests may fail. Run as administrator for best results.")
    
    # Run diagnostic tests
    list_wmi_devices()
    test_device_access()
    run_diskpart_list()
    check_usb_devices()
    test_application_detection()
    
    print("\n" + "=" * 60)
    print("Diagnostic Complete")
    print("=" * 60)
    
    print("\nTroubleshooting Tips:")
    print("1. Make sure you're running as administrator")
    print("2. Ensure the USB drive is properly connected")
    print("3. Try unplugging and reconnecting the USB drive")
    print("4. Check if the USB drive appears in Windows Disk Management")
    print("5. Try a different USB port")
    print("6. Check if the USB drive has any partitions that need to be removed")

if __name__ == "__main__":
    main()
