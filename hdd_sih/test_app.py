#!/usr/bin/env python3
"""
Test script for Secure Data Wiper application.
"""

import sys
import os
from pathlib import Path

def test_imports():
    """Test that all modules can be imported."""
    print("Testing imports...")
    
    try:
        from src.core.config import Config
        print("✓ Config module imported successfully")
    except Exception as e:
        print(f"✗ Config module import failed: {e}")
        return False
    
    try:
        from src.core.logger import setup_logging
        print("✓ Logger module imported successfully")
    except Exception as e:
        print(f"✗ Logger module import failed: {e}")
        return False
    
    try:
        from src.wiper.device_detector import DeviceDetector
        print("✓ DeviceDetector module imported successfully")
    except Exception as e:
        print(f"✗ DeviceDetector module import failed: {e}")
        return False
    
    try:
        from src.wiper.secure_wiper import SecureWiper
        print("✓ SecureWiper module imported successfully")
    except Exception as e:
        print(f"✗ SecureWiper module import failed: {e}")
        return False
    
    try:
        from src.certificates.certificate_generator import CertificateGenerator
        print("✓ CertificateGenerator module imported successfully")
    except Exception as e:
        print(f"✗ CertificateGenerator module import failed: {e}")
        return False
    
    try:
        from src.utils.verification import CertificateVerifier
        print("✓ CertificateVerifier module imported successfully")
    except Exception as e:
        print(f"✗ CertificateVerifier module import failed: {e}")
        return False
    
    try:
        from src.utils.security import SecurityValidator
        print("✓ SecurityValidator module imported successfully")
    except Exception as e:
        print(f"✗ SecurityValidator module import failed: {e}")
        return False
    
    return True

def test_config():
    """Test configuration system."""
    print("\nTesting configuration...")
    
    try:
        from src.core.config import Config
        config = Config()
        
        # Test getting wipe methods
        methods = config.get_available_wipe_methods()
        print(f"✓ Available wipe methods: {list(methods.keys())}")
        
        # Test getting specific method
        method = config.get_wipe_method("single_pass")
        if method:
            print("✓ Single pass method configuration retrieved")
        else:
            print("✗ Failed to retrieve single pass method")
            return False
        
        return True
    except Exception as e:
        print(f"✗ Configuration test failed: {e}")
        return False

def test_logging():
    """Test logging system."""
    print("\nTesting logging...")
    
    try:
        from src.core.logger import setup_logging, get_audit_logger
        logger = setup_logging()
        audit_logger = get_audit_logger()
        
        logger.info("Test log message")
        audit_logger.info("Test audit message")
        
        print("✓ Logging system working")
        return True
    except Exception as e:
        print(f"✗ Logging test failed: {e}")
        return False

def test_device_detection():
    """Test device detection."""
    print("\nTesting device detection...")
    
    try:
        from src.wiper.device_detector import DeviceDetector
        detector = DeviceDetector()
        
        # This might not work without actual devices, but should not crash
        devices = detector.get_all_storage_devices()
        print(f"✓ Device detection completed, found {len(devices)} devices")
        
        return True
    except Exception as e:
        print(f"✗ Device detection test failed: {e}")
        return False

def test_security_validation():
    """Test security validation."""
    print("\nTesting security validation...")
    
    try:
        from src.utils.security import SecurityValidator, InputValidator
        
        validator = SecurityValidator()
        
        # Test admin privileges check
        is_admin = validator.check_admin_privileges()
        print(f"✓ Admin privileges check: {'Yes' if is_admin else 'No'}")
        
        # Test system requirements
        requirements = validator.check_system_requirements()
        print(f"✓ System requirements check completed")
        
        # Test input validation
        result = InputValidator.validate_operator_info("Test User", "Test Org")
        if result["valid"]:
            print("✓ Input validation working")
        else:
            print(f"✗ Input validation failed: {result['errors']}")
            return False
        
        return True
    except Exception as e:
        print(f"✗ Security validation test failed: {e}")
        return False

def test_certificate_system():
    """Test certificate generation system."""
    print("\nTesting certificate system...")
    
    try:
        from src.certificates.certificate_generator import CertificateGenerator
        
        # This will create keys if they don't exist
        generator = CertificateGenerator()
        print("✓ Certificate generator initialized")
        
        # Test certificate data creation (without actual generation)
        from src.certificates.certificate_generator import WipeCertificate
        
        cert = WipeCertificate(
            certificate_id="TEST123",
            device_path="/dev/test",
            device_info={"model": "Test Device"},
            wipe_method="single_pass",
            wipe_result={"success": True},
            timestamp="2024-01-01T00:00:00Z",
            operator_info={"name": "Test User"},
            verification_hash="test_hash",
            digital_signature="test_signature"
        )
        
        print("✓ Certificate data structure working")
        return True
    except Exception as e:
        print(f"✗ Certificate system test failed: {e}")
        return False

def test_gui_import():
    """Test GUI import (without actually creating the window)."""
    print("\nTesting GUI import...")
    
    try:
        # Test if PyQt6 is available
        from PyQt6.QtWidgets import QApplication
        from PyQt6.QtCore import Qt
        
        print("✓ PyQt6 modules imported successfully")
        
        # Test if our GUI module can be imported
        from src.gui.main_window import MainWindow
        print("✓ MainWindow class imported successfully")
        
        return True
    except ImportError as e:
        print(f"✗ GUI import failed (PyQt6 not installed): {e}")
        return False
    except Exception as e:
        print(f"✗ GUI import failed: {e}")
        return False

def main():
    """Run all tests."""
    print("=" * 60)
    print("Secure Data Wiper - Application Test")
    print("=" * 60)
    
    tests = [
        test_imports,
        test_config,
        test_logging,
        test_device_detection,
        test_security_validation,
        test_certificate_system,
        test_gui_import
    ]
    
    passed = 0
    total = len(tests)
    
    for test in tests:
        try:
            if test():
                passed += 1
        except Exception as e:
            print(f"✗ Test {test.__name__} crashed: {e}")
    
    print("\n" + "=" * 60)
    print(f"Test Results: {passed}/{total} tests passed")
    print("=" * 60)
    
    if passed == total:
        print("✓ All tests passed! Application is ready to use.")
        return True
    else:
        print("✗ Some tests failed. Please check the errors above.")
        return False

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
