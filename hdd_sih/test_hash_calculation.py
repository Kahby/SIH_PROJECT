#!/usr/bin/env python3
"""
Test hash calculation for certificate verification.
"""

import json
import hashlib
from pathlib import Path

def test_hash_calculation():
    """Test hash calculation with the actual certificate data."""
    
    # Load the certificate
    cert_file = Path.home() / ".secure_data_wiper" / "certificates" / "wipe_certificate_ADE91A69AF6159C1_20250906_024413.json"
    
    with open(cert_file, 'r') as f:
        cert_data = json.load(f)
    
    print("Testing hash calculation...")
    print(f"Certificate ID: {cert_data.get('certificate_id')}")
    print(f"Stored Hash: {cert_data.get('verification_hash')}")
    print()
    
    # Extract data
    device_path = cert_data.get("device_path", "")
    wipe_method = cert_data.get("wipe_method", "")
    timestamp = cert_data.get("timestamp", "")
    wipe_result = cert_data.get("wipe_result", {})
    
    # Remove verification_hash from wipe_result
    wipe_result_for_hash = wipe_result.copy()
    wipe_result_for_hash.pop("verification_hash", None)
    
    # Create verification data
    verification_data = {
        "device_path": device_path,
        "wipe_method": wipe_method,
        "timestamp": timestamp,
        "wipe_result": wipe_result_for_hash
    }
    
    print("Verification data:")
    print(json.dumps(verification_data, indent=2, sort_keys=True))
    print()
    
    # Calculate hash
    json_data = json.dumps(verification_data, sort_keys=True)
    calculated_hash = hashlib.sha256(json_data.encode()).hexdigest()
    
    print(f"Calculated Hash: {calculated_hash}")
    print(f"Stored Hash:     {cert_data.get('verification_hash')}")
    print(f"Match: {'YES' if calculated_hash == cert_data.get('verification_hash') else 'NO'}")
    
    # Also test with different timestamp formats
    print("\nTesting with different timestamp formats...")
    
    # Test with Z suffix
    timestamp_z = timestamp.replace('+00:00', 'Z')
    verification_data_z = verification_data.copy()
    verification_data_z["timestamp"] = timestamp_z
    
    json_data_z = json.dumps(verification_data_z, sort_keys=True)
    calculated_hash_z = hashlib.sha256(json_data_z.encode()).hexdigest()
    
    print(f"With Z suffix: {calculated_hash_z}")
    print(f"Match: {'YES' if calculated_hash_z == cert_data.get('verification_hash') else 'NO'}")

if __name__ == "__main__":
    test_hash_calculation()
