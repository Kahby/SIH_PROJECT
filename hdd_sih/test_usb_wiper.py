#!/usr/bin/env python3
"""
Test script for USB wiper functionality.
"""

import sys
import logging
from src.wiper.usb_wiper import USBWiper

def test_usb_wiper():
    """Test the USB wiper functionality."""
    print("Testing USB Wiper...")
    
    # Setup logging
    logging.basicConfig(level=logging.INFO)
    
    # Create USB wiper
    usb_wiper = USBWiper()
    
    # List USB drives
    print("\n=== Available USB Drives ===")
    usb_drives = usb_wiper.list_usb_drives()
    
    if not usb_drives:
        print("No USB drives found")
        return
    
    for drive in usb_drives:
        print(f"Drive {drive['index']}: {drive['model']}")
        print(f"  Size: {drive['size']:,} bytes ({drive['size'] / (1024**3):.2f} GB)")
        print(f"  Device Path: {drive['device_path']}")
        print()
    
    # Test device size detection
    print("=== Testing Device Size Detection ===")
    for drive in usb_drives:
        device_path = drive['device_path']
        drive_num = device_path.split("PhysicalDrive")[1]
        
        print(f"Testing size detection for {device_path}...")
        size = usb_wiper._get_device_size_diskpart(drive_num)
        
        if size > 0:
            print(f"  ✓ Size detected: {size:,} bytes ({size / (1024**3):.2f} GB)")
        else:
            print(f"  ✗ Size detection failed")
        print()
    
    print("USB Wiper test completed!")

if __name__ == "__main__":
    test_usb_wiper()
