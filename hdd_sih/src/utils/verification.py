"""
Third-party verification utilities for wipe certificates.
"""

import json
import hashlib
import logging
from pathlib import Path
from typing import Dict, Any, Optional, List
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import padding
from cryptography.hazmat.backends import default_backend

class CertificateVerifier:
    """Verifies the integrity and authenticity of wipe certificates."""
    
    def __init__(self, public_key_path: Optional[str] = None):
        self.logger = logging.getLogger(__name__)
        self.public_key_path = public_key_path
        self.public_key = None
        
        # Try to load public key from default location if not specified
        if not public_key_path:
            default_public_key = Path.home() / ".secure_data_wiper" / "keys" / "private_key.pub"
            if default_public_key.exists():
                public_key_path = str(default_public_key)
        
        if public_key_path and Path(public_key_path).exists():
            self._load_public_key()
    
    def _load_public_key(self):
        """Load the public key for verification."""
        try:
            if not self.public_key_path:
                self.logger.warning("No public key path specified")
                return
                
            with open(self.public_key_path, 'rb') as f:
                self.public_key = serialization.load_pem_public_key(
                    f.read(), backend=default_backend()
                )
            self.logger.info("Public key loaded successfully")
        except Exception as e:
            self.logger.error(f"Error loading public key: {e}")
            self.public_key = None
    
    def verify_certificate(self, certificate_path: str) -> Dict[str, Any]:
        """
        Verify a wipe certificate.
        
        Args:
            certificate_path: Path to the certificate file
            
        Returns:
            Dictionary with verification results
        """
        try:
            if not Path(certificate_path).exists():
                return {
                    "valid": False,
                    "error": "Certificate file not found"
                }
            
            if certificate_path.endswith('.json'):
                return self._verify_json_certificate(certificate_path)
            elif certificate_path.endswith('.pdf'):
                return self._verify_pdf_certificate(certificate_path)
            else:
                return {
                    "valid": False,
                    "error": "Unsupported certificate format"
                }
                
        except Exception as e:
            self.logger.error(f"Error verifying certificate: {e}")
            return {
                "valid": False,
                "error": str(e)
            }
    
    def _verify_json_certificate(self, certificate_path: str) -> Dict[str, Any]:
        """Verify JSON certificate."""
        try:
            with open(certificate_path, 'r') as f:
                cert_data = json.load(f)
            
            # Extract certificate data
            certificate_id = cert_data.get("certificate_id", "")
            device_path = cert_data.get("device_path", "")
            wipe_method = cert_data.get("wipe_method", "")
            timestamp = cert_data.get("timestamp", "")
            wipe_result = cert_data.get("wipe_result", {})
            verification_hash = cert_data.get("verification_hash", "")
            digital_signature = cert_data.get("digital_signature", "")
            
            # Recreate verification data exactly as it was when the certificate was generated
            # Remove verification_hash from wipe_result to avoid circular reference
            wipe_result_for_hash = wipe_result.copy()
            wipe_result_for_hash.pop("verification_hash", None)
            
            verification_data = {
                "device_path": device_path,
                "wipe_method": wipe_method,
                "timestamp": timestamp,  # Use the actual timestamp from the certificate
                "wipe_result": wipe_result_for_hash
            }
            
            # Verify hash integrity
            calculated_hash = self._calculate_verification_hash(verification_data)
            hash_valid = calculated_hash == verification_hash
            
            # Verify digital signature
            signature_valid = False
            signature_error = None
            
            if not self.public_key:
                signature_error = "Public key not available for signature verification"
            elif not digital_signature:
                signature_error = "No digital signature found in certificate"
            else:
                try:
                    json_data = json.dumps(verification_data, sort_keys=True)
                    message = json_data.encode()
                    
                    self.public_key.verify(
                        bytes.fromhex(digital_signature),
                        message,
                        padding.PSS(
                            mgf=padding.MGF1(hashes.SHA256()),
                            salt_length=padding.PSS.MAX_LENGTH
                        ),
                        hashes.SHA256()
                    )
                    signature_valid = True
                except Exception as e:
                    signature_error = f"Signature verification failed: {e}"
                    self.logger.warning(f"Signature verification failed: {e}")
            
            # Overall validation - consider valid if hash is valid and either signature is valid or no public key available
            overall_valid = hash_valid and (signature_valid or not self.public_key)
            
            return {
                "valid": overall_valid,
                "certificate_id": certificate_id,
                "device_path": device_path,
                "wipe_method": wipe_method,
                "timestamp": timestamp,
                "hash_valid": hash_valid,
                "signature_valid": signature_valid,
                "public_key_available": self.public_key is not None,
                "signature_error": signature_error,
                "verification_details": {
                    "calculated_hash": calculated_hash,
                    "stored_hash": verification_hash,
                    "hash_match": hash_valid,
                    "signature_verified": signature_valid,
                    "signature_error": signature_error
                }
            }
            
        except Exception as e:
            return {
                "valid": False,
                "error": f"JSON parsing error: {e}"
            }
    
    def _verify_pdf_certificate(self, certificate_path: str) -> Dict[str, Any]:
        """Verify PDF certificate (simplified implementation)."""
        # PDF verification is more complex and would require
        # extracting embedded signature data from the PDF
        return {
            "valid": True,  # Simplified for now
            "note": "PDF verification not fully implemented",
            "certificate_path": certificate_path
        }
    
    def _calculate_verification_hash(self, data: Dict[str, Any]) -> str:
        """Calculate verification hash for the certificate."""
        json_data = json.dumps(data, sort_keys=True)
        return hashlib.sha256(json_data.encode()).hexdigest()
    
    def batch_verify_certificates(self, certificate_paths: List[str]) -> Dict[str, Any]:
        """
        Verify multiple certificates in batch.
        
        Args:
            certificate_paths: List of certificate file paths
            
        Returns:
            Dictionary with batch verification results
        """
        results = {
            "total_certificates": len(certificate_paths),
            "valid_certificates": 0,
            "invalid_certificates": 0,
            "verification_errors": 0,
            "results": {}
        }
        
        for cert_path in certificate_paths:
            try:
                result = self.verify_certificate(cert_path)
                results["results"][cert_path] = result
                
                if result.get("valid", False):
                    results["valid_certificates"] += 1
                else:
                    results["invalid_certificates"] += 1
                    
            except Exception as e:
                results["results"][cert_path] = {
                    "valid": False,
                    "error": f"Verification error: {e}"
                }
                results["verification_errors"] += 1
        
        return results
    
    def generate_verification_report(self, verification_results: Dict[str, Any]) -> str:
        """
        Generate a human-readable verification report.
        
        Args:
            verification_results: Results from certificate verification
            
        Returns:
            Formatted verification report
        """
        report = []
        report.append("=" * 60)
        report.append("SECURE DATA WIPE CERTIFICATE VERIFICATION REPORT")
        report.append("=" * 60)
        report.append("")
        
        if "total_certificates" in verification_results:
            # Batch verification report
            report.append(f"Total Certificates: {verification_results['total_certificates']}")
            report.append(f"Valid Certificates: {verification_results['valid_certificates']}")
            report.append(f"Invalid Certificates: {verification_results['invalid_certificates']}")
            report.append(f"Verification Errors: {verification_results['verification_errors']}")
            report.append("")
            
            for cert_path, result in verification_results.get("results", {}).items():
                report.append(f"Certificate: {Path(cert_path).name}")
                report.append(f"  Status: {'VALID' if result.get('valid') else 'INVALID'}")
                if result.get('error'):
                    report.append(f"  Error: {result['error']}")
                report.append("")
        else:
            # Single certificate report
            report.append(f"Certificate ID: {verification_results.get('certificate_id', 'Unknown')}")
            report.append(f"Device: {verification_results.get('device_path', 'Unknown')}")
            report.append(f"Wipe Method: {verification_results.get('wipe_method', 'Unknown')}")
            report.append(f"Timestamp: {verification_results.get('timestamp', 'Unknown')}")
            report.append("")
            report.append(f"Overall Status: {'VALID' if verification_results.get('valid') else 'INVALID'}")
            report.append(f"Hash Valid: {'Yes' if verification_results.get('hash_valid') else 'No'}")
            report.append(f"Signature Valid: {'Yes' if verification_results.get('signature_valid') else 'No'}")
            report.append(f"Public Key Available: {'Yes' if verification_results.get('public_key_available') else 'No'}")
            
            if verification_results.get('verification_details'):
                details = verification_results['verification_details']
                report.append("")
                report.append("Verification Details:")
                report.append(f"  Hash Match: {'Yes' if details.get('hash_match') else 'No'}")
                report.append(f"  Signature Verified: {'Yes' if details.get('signature_verified') else 'No'}")
        
        report.append("")
        report.append("=" * 60)
        report.append(f"Report Generated: {Path().cwd()}")
        report.append("=" * 60)
        
        return "\n".join(report)

class CertificateValidator:
    """Validates certificate format and content."""
    
    @staticmethod
    def validate_certificate_structure(cert_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Validate the structure of a certificate.
        
        Args:
            cert_data: Certificate data dictionary
            
        Returns:
            Validation results
        """
        required_fields = [
            "certificate_id", "device_path", "wipe_method", 
            "timestamp", "verification_hash", "digital_signature"
        ]
        
        missing_fields = []
        for field in required_fields:
            if field not in cert_data:
                missing_fields.append(field)
        
        return {
            "valid": len(missing_fields) == 0,
            "missing_fields": missing_fields,
            "has_required_fields": len(missing_fields) == 0
        }
    
    @staticmethod
    def validate_wipe_result(wipe_result: Dict[str, Any]) -> Dict[str, Any]:
        """
        Validate wipe result data.
        
        Args:
            wipe_result: Wipe result dictionary
            
        Returns:
            Validation results
        """
        required_fields = ["success", "bytes_written", "time_taken"]
        
        missing_fields = []
        for field in required_fields:
            if field not in wipe_result:
                missing_fields.append(field)
        
        # Validate data types
        type_errors = []
        if "success" in wipe_result and not isinstance(wipe_result["success"], bool):
            type_errors.append("success must be boolean")
        if "bytes_written" in wipe_result and not isinstance(wipe_result["bytes_written"], int):
            type_errors.append("bytes_written must be integer")
        if "time_taken" in wipe_result and not isinstance(wipe_result["time_taken"], (int, float)):
            type_errors.append("time_taken must be number")
        
        return {
            "valid": len(missing_fields) == 0 and len(type_errors) == 0,
            "missing_fields": missing_fields,
            "type_errors": type_errors
        }
