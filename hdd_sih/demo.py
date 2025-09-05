#!/usr/bin/env python3
"""
Demo script for Secure Data Wiper application.
This script demonstrates the key features without actually wiping any devices.
"""

import sys
import os
from pathlib import Path

def demo_device_detection():
    """Demonstrate device detection capabilities."""
    print("=" * 60)
    print("DEVICE DETECTION DEMO")
    print("=" * 60)
    
    try:
        from src.wiper.device_detector import DeviceDetector
        
        detector = DeviceDetector()
        devices = detector.get_all_storage_devices()
        
        print(f"Found {len(devices)} storage devices:")
        print()
        
        for i, device in enumerate(devices, 1):
            print(f"Device {i}:")
            print(f"  Path: {device.device_path}")
            print(f"  Type: {device.device_type}")
            print(f"  Size: {device.size_bytes:,} bytes ({device.size_bytes / (1024**3):.2f} GB)")
            print(f"  Model: {device.model}")
            print(f"  Interface: {device.interface}")
            print(f"  SSD: {'Yes' if device.is_ssd else 'No'}")
            print(f"  HPA: {'Yes' if device.has_hpa else 'No'}")
            print(f"  DCO: {'Yes' if device.has_dco else 'No'}")
            print()
            
    except Exception as e:
        print(f"Error in device detection demo: {e}")

def demo_wipe_methods():
    """Demonstrate available wipe methods."""
    print("=" * 60)
    print("WIPE METHODS DEMO")
    print("=" * 60)
    
    try:
        from src.core.config import Config
        
        config = Config()
        methods = config.get_available_wipe_methods()
        
        print("Available wipe methods:")
        print()
        
        for method_id, method_name in methods.items():
            method_config = config.get_wipe_method(method_id)
            if method_config:
                print(f"Method: {method_name}")
                print(f"  ID: {method_id}")
                print(f"  Passes: {method_config.get('passes', 'N/A')}")
                print(f"  Description: {method_config.get('description', 'N/A')}")
                print()
                
    except Exception as e:
        print(f"Error in wipe methods demo: {e}")

def demo_certificate_generation():
    """Demonstrate certificate generation (without actual wiping)."""
    print("=" * 60)
    print("CERTIFICATE GENERATION DEMO")
    print("=" * 60)
    
    try:
        from src.certificates.certificate_generator import CertificateGenerator
        
        # Initialize certificate generator
        generator = CertificateGenerator()
        print("✓ Certificate generator initialized")
        print("✓ RSA key pair generated/loaded")
        print()
        
        # Simulate certificate data
        device_info = {
            "device_path": "/dev/sda",
            "device_type": "disk",
            "size_bytes": 1000000000,  # 1GB
            "model": "Demo Hard Drive",
            "serial_number": "DEMO123456",
            "interface": "SATA",
            "is_ssd": False,
            "has_hpa": True,
            "has_dco": True
        }
        
        wipe_result = {
            "success": True,
            "method_used": "Three Pass (NIST Purge)",
            "bytes_written": 1000000000,
            "sectors_wiped": 1953125,
            "time_taken": 120.5,
            "verification_hash": "abc123def456...",
            "hidden_areas_wiped": True
        }
        
        operator_info = {
            "name": "Demo User",
            "organization": "Demo Organization"
        }
        
        print("Simulating certificate generation...")
        print(f"Device: {device_info['model']}")
        print(f"Method: {wipe_result['method_used']}")
        print(f"Operator: {operator_info['name']}")
        print()
        
        # Note: We're not actually generating certificates in the demo
        # to avoid creating files, but this shows how it would work
        print("✓ Certificate data prepared")
        print("✓ Digital signature would be generated")
        print("✓ PDF and JSON certificates would be created")
        print()
        
    except Exception as e:
        print(f"Error in certificate generation demo: {e}")

def demo_security_features():
    """Demonstrate security features."""
    print("=" * 60)
    print("SECURITY FEATURES DEMO")
    print("=" * 60)
    
    try:
        from src.utils.security import SecurityValidator, InputValidator
        
        # Test security validation
        validator = SecurityValidator()
        
        print("System Security Check:")
        is_admin = validator.check_admin_privileges()
        print(f"  Administrator privileges: {'Yes' if is_admin else 'No'}")
        
        requirements = validator.check_system_requirements()
        print(f"  System requirements met: {'Yes' if requirements['overall_ready'] else 'No'}")
        print()
        
        # Test input validation
        print("Input Validation:")
        result = InputValidator.validate_operator_info("John Doe", "ACME Corp")
        print(f"  Valid operator info: {'Yes' if result['valid'] else 'No'}")
        if result['warnings']:
            print(f"  Warnings: {result['warnings']}")
        print()
        
        # Test device path validation
        print("Device Path Validation:")
        validation_result = validator.validate_device_path("/dev/sda")
        print(f"  Path valid: {'Yes' if validation_result['valid'] else 'No'}")
        if validation_result['warnings']:
            print(f"  Warnings: {validation_result['warnings']}")
        if validation_result['errors']:
            print(f"  Errors: {validation_result['errors']}")
        print()
        
    except Exception as e:
        print(f"Error in security features demo: {e}")

def demo_verification():
    """Demonstrate certificate verification."""
    print("=" * 60)
    print("CERTIFICATE VERIFICATION DEMO")
    print("=" * 60)
    
    try:
        from src.utils.verification import CertificateVerifier, CertificateValidator
        
        # Test certificate structure validation
        print("Certificate Structure Validation:")
        
        # Valid certificate data
        valid_cert_data = {
            "certificate_id": "CERT123",
            "device_path": "/dev/sda",
            "wipe_method": "three_pass",
            "timestamp": "2024-01-01T00:00:00Z",
            "verification_hash": "abc123...",
            "digital_signature": "def456..."
        }
        
        validation_result = CertificateValidator.validate_certificate_structure(valid_cert_data)
        print(f"  Valid structure: {'Yes' if validation_result['valid'] else 'No'}")
        print()
        
        # Test wipe result validation
        print("Wipe Result Validation:")
        
        valid_wipe_result = {
            "success": True,
            "bytes_written": 1000000000,
            "time_taken": 120.5
        }
        
        wipe_validation = CertificateValidator.validate_wipe_result(valid_wipe_result)
        print(f"  Valid wipe result: {'Yes' if wipe_validation['valid'] else 'No'}")
        print()
        
        print("✓ Certificate verification system ready")
        print("✓ Third-party verification supported")
        print()
        
    except Exception as e:
        print(f"Error in verification demo: {e}")

def demo_bootable_creation():
    """Demonstrate bootable media creation capabilities."""
    print("=" * 60)
    print("BOOTABLE MEDIA CREATION DEMO")
    print("=" * 60)
    
    try:
        from src.utils.bootable_creator import BootableCreator
        
        creator = BootableCreator()
        print("✓ Bootable creator initialized")
        
        # List available USB devices (demo)
        print("USB Device Detection:")
        usb_devices = creator.list_available_usb_devices()
        print(f"  Found {len(usb_devices)} USB devices")
        
        for device in usb_devices:
            print(f"    - {device['device_path']}: {device['model']} ({device['size']:,} bytes)")
        print()
        
        print("Bootable Media Features:")
        print("  ✓ ISO image creation supported")
        print("  ✓ USB drive creation supported")
        print("  ✓ Offline operation capability")
        print("  ✓ GRUB bootloader configuration")
        print("  ✓ Automatic dependency installation")
        print()
        
    except Exception as e:
        print(f"Error in bootable creation demo: {e}")

def main():
    """Run all demos."""
    print("SECURE DATA WIPER - FEATURE DEMONSTRATION")
    print("This demo shows the key features without actually wiping any devices.")
    print()
    
    demos = [
        demo_device_detection,
        demo_wipe_methods,
        demo_certificate_generation,
        demo_security_features,
        demo_verification,
        demo_bootable_creation
    ]
    
    for demo in demos:
        try:
            demo()
        except Exception as e:
            print(f"Demo {demo.__name__} failed: {e}")
        print()
    
    print("=" * 60)
    print("DEMO COMPLETED")
    print("=" * 60)
    print("To run the actual application:")
    print("  python main.py")
    print()
    print("To install dependencies:")
    print("  python install.py")
    print()
    print("To build executable:")
    print("  python build.py")

if __name__ == "__main__":
    main()
