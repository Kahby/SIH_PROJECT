#!/usr/bin/env python3
"""
Simple certificate viewer for Secure Data Wiper certificates.
"""

import sys
import json
from pathlib import Path
from datetime import datetime

def view_certificate(cert_file_path: str = None):
    """View certificate content in a readable format."""
    
    if not cert_file_path:
        # Find the most recent certificate
        cert_dir = Path.home() / ".secure_data_wiper" / "certificates"
        cert_files = list(cert_dir.glob("*.json"))
        
        if not cert_files:
            print("No certificate files found")
            return
        
        # Get the most recent certificate
        cert_file = max(cert_files, key=lambda f: f.stat().st_mtime)
        print(f"Viewing most recent certificate: {cert_file.name}")
    else:
        cert_file = Path(cert_file_path)
        if not cert_file.exists():
            print(f"Certificate file not found: {cert_file}")
            return
    
    try:
        with open(cert_file, 'r') as f:
            cert_data = json.load(f)
        
        print("=" * 80)
        print("SECURE DATA WIPE CERTIFICATE")
        print("=" * 80)
        
        # Basic Information
        print(f"Certificate ID: {cert_data.get('certificate_id', 'Unknown')}")
        print(f"Generated: {cert_data.get('timestamp', 'Unknown')}")
        print(f"Version: {cert_data.get('certificate_version', 'Unknown')}")
        print()
        
        # Device Information
        print("DEVICE INFORMATION:")
        print("-" * 40)
        device_info = cert_data.get('device_info', {})
        print(f"Device Path: {device_info.get('device_path', 'Unknown')}")
        print(f"Device Type: {device_info.get('device_type', 'Unknown')}")
        print(f"Model: {device_info.get('model', 'Unknown')}")
        print(f"Serial Number: {device_info.get('serial_number', 'Unknown')}")
        print(f"Interface: {device_info.get('interface', 'Unknown')}")
        print(f"Size: {device_info.get('size_bytes', 0):,} bytes ({device_info.get('size_bytes', 0) / (1024**3):.2f} GB)")
        print(f"SSD: {'Yes' if device_info.get('is_ssd') else 'No'}")
        print(f"HPA: {'Yes' if device_info.get('has_hpa') else 'No'}")
        print(f"DCO: {'Yes' if device_info.get('has_dco') else 'No'}")
        print()
        
        # Wipe Information
        print("WIPE INFORMATION:")
        print("-" * 40)
        print(f"Method: {cert_data.get('wipe_method', 'Unknown')}")
        
        wipe_result = cert_data.get('wipe_result', {})
        print(f"Success: {'Yes' if wipe_result.get('success') else 'No'}")
        print(f"Bytes Written: {wipe_result.get('bytes_written', 0):,}")
        print(f"Sectors Wiped: {wipe_result.get('sectors_wiped', 0):,}")
        print(f"Time Taken: {wipe_result.get('time_taken', 0):.2f} seconds")
        print(f"Hidden Areas Wiped: {'Yes' if wipe_result.get('hidden_areas_wiped') else 'No'}")
        print()
        
        # Operator Information
        print("OPERATOR INFORMATION:")
        print("-" * 40)
        operator_info = cert_data.get('operator_info', {})
        print(f"Name: {operator_info.get('name', 'Unknown')}")
        print(f"Organization: {operator_info.get('organization', 'Unknown')}")
        print()
        
        # Verification Information
        print("VERIFICATION INFORMATION:")
        print("-" * 40)
        print(f"Verification Hash: {cert_data.get('verification_hash', 'Unknown')}")
        print(f"Digital Signature: {cert_data.get('digital_signature', 'Unknown')[:64]}...")
        print()
        
        # Metadata
        print("METADATA:")
        print("-" * 40)
        metadata = cert_data.get('metadata', {})
        print(f"Generator: {metadata.get('generator', 'Unknown')}")
        print(f"Standard: {metadata.get('standard', 'Unknown')}")
        print(f"Format Version: {metadata.get('format_version', 'Unknown')}")
        print()
        
        print("=" * 80)
        print("END OF CERTIFICATE")
        print("=" * 80)
        
    except Exception as e:
        print(f"Error reading certificate: {e}")

def main():
    """Main function."""
    if len(sys.argv) > 1:
        cert_file = sys.argv[1]
        view_certificate(cert_file)
    else:
        view_certificate()

if __name__ == "__main__":
    main()
