#!/usr/bin/env python3
"""
Certificate verification tool for Secure Data Wiper certificates.
"""

import sys
import json
from pathlib import Path

def verify_certificate(cert_file_path: str):
    """Verify a certificate and show detailed results."""
    
    cert_file = Path(cert_file_path)
    if not cert_file.exists():
        print(f"Certificate file not found: {cert_file}")
        return False
    
    try:
        from src.utils.verification import CertificateVerifier
        
        print(f"Verifying certificate: {cert_file.name}")
        print("=" * 60)
        
        # Load and display certificate content
        with open(cert_file, 'r') as f:
            cert_data = json.load(f)
        
        print("CERTIFICATE INFORMATION:")
        print(f"  ID: {cert_data.get('certificate_id', 'Unknown')}")
        print(f"  Device: {cert_data.get('device_path', 'Unknown')}")
        print(f"  Method: {cert_data.get('wipe_method', 'Unknown')}")
        print(f"  Timestamp: {cert_data.get('timestamp', 'Unknown')}")
        print(f"  Operator: {cert_data.get('operator_info', {}).get('name', 'Unknown')}")
        print()
        
        # Verify the certificate
        verifier = CertificateVerifier()
        result = verifier.verify_certificate(str(cert_file))
        
        print("VERIFICATION RESULTS:")
        print(f"  Overall Valid: {'YES' if result.get('valid') else 'NO'}")
        print(f"  Hash Valid: {'YES' if result.get('hash_valid') else 'NO'}")
        print(f"  Signature Valid: {'YES' if result.get('signature_valid') else 'NO'}")
        print(f"  Public Key Available: {'YES' if result.get('public_key_available') else 'NO'}")
        print()
        
        if result.get('signature_error'):
            print(f"SIGNATURE ISSUE: {result['signature_error']}")
            print()
        
        if result.get('error'):
            print(f"ERROR: {result['error']}")
            print()
        
        # Show verification details
        details = result.get('verification_details', {})
        if details:
            print("DETAILED VERIFICATION:")
            print(f"  Calculated Hash: {details.get('calculated_hash', 'N/A')}")
            print(f"  Stored Hash: {details.get('stored_hash', 'N/A')}")
            print(f"  Hash Match: {'YES' if details.get('hash_match') else 'NO'}")
            print(f"  Signature Verified: {'YES' if details.get('signature_verified') else 'NO'}")
            print()
        
        # Final assessment
        print("ASSESSMENT:")
        if result.get('valid'):
            print("  ✅ Certificate is VALID and can be trusted")
        elif result.get('hash_valid'):
            print("  ⚠️  Certificate content is valid (hash verified)")
            print("     Signature verification failed, but data integrity is confirmed")
        else:
            print("  ❌ Certificate is INVALID - do not trust this certificate")
        
        return result.get('valid', False)
        
    except Exception as e:
        print(f"Error verifying certificate: {e}")
        return False

def main():
    """Main function."""
    if len(sys.argv) != 2:
        print("Usage: python verify_certificate.py <certificate_file>")
        print("\nExample:")
        print("  python verify_certificate.py ~/.secure_data_wiper/certificates/wipe_certificate_*.json")
        return
    
    cert_file = sys.argv[1]
    success = verify_certificate(cert_file)
    
    if success:
        print("\n🎉 Certificate verification completed successfully!")
    else:
        print("\n⚠️  Certificate verification completed with issues.")

if __name__ == "__main__":
    main()
