#!/usr/bin/env python3
"""
Test script for certificate verification functionality.
"""

import sys
import json
from pathlib import Path

def test_certificate_verification():
    """Test certificate verification functionality."""
    print("Testing Certificate Verification...")
    
    # Find the certificate file
    cert_dir = Path.home() / ".secure_data_wiper" / "certificates"
    cert_files = list(cert_dir.glob("*.json"))
    
    if not cert_files:
        print("No certificate files found")
        return
    
    cert_file = cert_files[0]
    print(f"Testing certificate: {cert_file.name}")
    
    # Test certificate verification
    try:
        from src.utils.verification import CertificateVerifier
        
        verifier = CertificateVerifier()
        result = verifier.verify_certificate(str(cert_file))
        
        print("\n=== Certificate Verification Results ===")
        print(f"Valid: {'Yes' if result.get('valid') else 'No'}")
        print(f"Certificate ID: {result.get('certificate_id', 'Unknown')}")
        print(f"Device: {result.get('device_path', 'Unknown')}")
        print(f"Hash Valid: {'Yes' if result.get('hash_valid') else 'No'}")
        print(f"Signature Valid: {'Yes' if result.get('signature_valid') else 'No'}")
        print(f"Public Key Available: {'Yes' if result.get('public_key_available') else 'No'}")
        
        if result.get('error'):
            print(f"Error: {result['error']}")
        
        # Test certificate structure validation
        print("\n=== Certificate Structure Validation ===")
        from src.utils.verification import CertificateValidator
        
        with open(cert_file, 'r') as f:
            cert_data = json.load(f)
        
        structure_result = CertificateValidator.validate_certificate_structure(cert_data)
        print(f"Structure Valid: {'Yes' if structure_result['valid'] else 'No'}")
        
        if structure_result['missing_fields']:
            print(f"Missing Fields: {structure_result['missing_fields']}")
        
        # Test wipe result validation
        wipe_result = CertificateValidator.validate_wipe_result(cert_data.get('wipe_result', {}))
        print(f"Wipe Result Valid: {'Yes' if wipe_result['valid'] else 'No'}")
        
        if wipe_result['missing_fields']:
            print(f"Missing Wipe Fields: {wipe_result['missing_fields']}")
        
        if wipe_result['type_errors']:
            print(f"Type Errors: {wipe_result['type_errors']}")
        
        print("\n=== Certificate Content ===")
        print(f"Certificate ID: {cert_data.get('certificate_id', 'Unknown')}")
        print(f"Device: {cert_data.get('device_path', 'Unknown')}")
        print(f"Wipe Method: {cert_data.get('wipe_method', 'Unknown')}")
        print(f"Timestamp: {cert_data.get('timestamp', 'Unknown')}")
        print(f"Operator: {cert_data.get('operator_info', {}).get('name', 'Unknown')}")
        print(f"Organization: {cert_data.get('operator_info', {}).get('organization', 'Unknown')}")
        
        wipe_result_data = cert_data.get('wipe_result', {})
        print(f"Wipe Success: {'Yes' if wipe_result_data.get('success') else 'No'}")
        print(f"Bytes Written: {wipe_result_data.get('bytes_written', 0):,}")
        print(f"Time Taken: {wipe_result_data.get('time_taken', 0):.2f} seconds")
        
        print("\n✓ Certificate verification test completed successfully!")
        
    except Exception as e:
        print(f"✗ Certificate verification test failed: {e}")

if __name__ == "__main__":
    test_certificate_verification()
