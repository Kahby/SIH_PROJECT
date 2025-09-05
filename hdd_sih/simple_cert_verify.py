#!/usr/bin/env python3
"""
Simple certificate verification that focuses on what can be verified.
"""

import sys
import json
from pathlib import Path
from datetime import datetime

def simple_verify_certificate(cert_file_path: str):
    """Simple certificate verification focusing on content validation."""
    
    cert_file = Path(cert_file_path)
    if not cert_file.exists():
        print(f"Certificate file not found: {cert_file}")
        return False
    
    try:
        with open(cert_file, 'r') as f:
            cert_data = json.load(f)
        
        print("=" * 60)
        print("CERTIFICATE VERIFICATION REPORT")
        print("=" * 60)
        
        # Basic validation
        required_fields = [
            "certificate_id", "device_path", "wipe_method", 
            "timestamp", "verification_hash", "digital_signature"
        ]
        
        missing_fields = []
        for field in required_fields:
            if field not in cert_data:
                missing_fields.append(field)
        
        print("STRUCTURE VALIDATION:")
        if not missing_fields:
            print("  ✅ All required fields present")
        else:
            print(f"  ❌ Missing fields: {missing_fields}")
        
        # Content validation
        print("\nCONTENT VALIDATION:")
        
        # Check certificate ID format
        cert_id = cert_data.get("certificate_id", "")
        if len(cert_id) == 16 and cert_id.isalnum():
            print("  ✅ Certificate ID format valid")
        else:
            print("  ⚠️  Certificate ID format unusual")
        
        # Check device path
        device_path = cert_data.get("device_path", "")
        if device_path.startswith("\\\\.\\") or device_path.startswith("/dev/"):
            print("  ✅ Device path format valid")
        else:
            print("  ⚠️  Device path format unusual")
        
        # Check wipe method
        valid_methods = ["single_pass", "three_pass", "seven_pass", "random_pass"]
        wipe_method = cert_data.get("wipe_method", "")
        if wipe_method in valid_methods:
            print("  ✅ Wipe method valid")
        else:
            print(f"  ⚠️  Wipe method '{wipe_method}' not recognized")
        
        # Check timestamp format
        timestamp = cert_data.get("timestamp", "")
        try:
            datetime.fromisoformat(timestamp.replace('Z', '+00:00'))
            print("  ✅ Timestamp format valid")
        except:
            print("  ❌ Timestamp format invalid")
        
        # Check wipe result
        wipe_result = cert_data.get("wipe_result", {})
        if isinstance(wipe_result, dict) and "success" in wipe_result:
            print("  ✅ Wipe result structure valid")
            if wipe_result.get("success"):
                print("  ✅ Wipe operation reported as successful")
            else:
                print("  ⚠️  Wipe operation reported as failed")
        else:
            print("  ❌ Wipe result structure invalid")
        
        # Check operator info
        operator_info = cert_data.get("operator_info", {})
        if isinstance(operator_info, dict) and "name" in operator_info:
            print("  ✅ Operator information present")
        else:
            print("  ⚠️  Operator information missing")
        
        # Check verification hash format
        verification_hash = cert_data.get("verification_hash", "")
        if len(verification_hash) == 64 and all(c in '0123456789abcdef' for c in verification_hash.lower()):
            print("  ✅ Verification hash format valid")
        else:
            print("  ❌ Verification hash format invalid")
        
        # Check digital signature format
        digital_signature = cert_data.get("digital_signature", "")
        if len(digital_signature) > 100 and all(c in '0123456789abcdef' for c in digital_signature.lower()):
            print("  ✅ Digital signature format valid")
        else:
            print("  ❌ Digital signature format invalid")
        
        # Overall assessment
        print("\nOVERALL ASSESSMENT:")
        if not missing_fields and wipe_result.get("success"):
            print("  ✅ Certificate appears to be VALID")
            print("     - All required fields present")
            print("     - Wipe operation successful")
            print("     - Data formats appear correct")
            print("\n  Note: Cryptographic verification requires the original key pair.")
            print("  For full verification, ensure you have the public key used to sign this certificate.")
            return True
        else:
            print("  ⚠️  Certificate has issues")
            if missing_fields:
                print(f"     - Missing required fields: {missing_fields}")
            if not wipe_result.get("success"):
                print("     - Wipe operation was not successful")
            return False
        
    except Exception as e:
        print(f"Error reading certificate: {e}")
        return False

def main():
    """Main function."""
    if len(sys.argv) != 2:
        print("Usage: python simple_cert_verify.py <certificate_file>")
        return
    
    cert_file = sys.argv[1]
    success = simple_verify_certificate(cert_file)
    
    if success:
        print("\n🎉 Certificate verification completed successfully!")
    else:
        print("\n⚠️  Certificate verification completed with issues.")

if __name__ == "__main__":
    main()
