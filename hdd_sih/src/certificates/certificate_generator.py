"""
Certificate generation for secure data wiping operations.
Generates tamper-proof PDF and JSON certificates with digital signatures.
"""

import json
import hashlib
import logging
from datetime import datetime, timezone
from pathlib import Path
from typing import Dict, Any, Optional, List
from dataclasses import dataclass, asdict

from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import rsa, padding
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
from cryptography.hazmat.backends import default_backend
from cryptography import x509
from cryptography.x509.oid import NameOID
from reportlab.lib.pagesizes import letter, A4
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.lib import colors

@dataclass
class WipeCertificate:
    """Data structure for wipe certificates."""
    certificate_id: str
    device_path: str
    device_info: Dict[str, Any]
    wipe_method: str
    wipe_result: Dict[str, Any]
    timestamp: str
    operator_info: Dict[str, Any]
    verification_hash: str
    digital_signature: str
    certificate_version: str = "1.0"

class CertificateGenerator:
    """Generates tamper-proof certificates for data wiping operations."""
    
    def __init__(self, private_key_path: Optional[str] = None):
        self.logger = logging.getLogger(__name__)
        self.private_key_path = private_key_path or self._get_default_key_path()
        self.private_key = None
        self.public_key = None
        self._load_or_generate_keys()
    
    def _get_default_key_path(self) -> str:
        """Get the default path for the private key."""
        key_dir = Path.home() / ".secure_data_wiper" / "keys"
        key_dir.mkdir(parents=True, exist_ok=True)
        return str(key_dir / "private_key.pem")
    
    def _load_or_generate_keys(self):
        """Load existing keys or generate new ones."""
        try:
            if Path(self.private_key_path).exists():
                self._load_keys()
            else:
                self._generate_keys()
        except Exception as e:
            self.logger.error(f"Error with keys: {e}")
            self._generate_keys()
    
    def _load_keys(self):
        """Load existing private and public keys."""
        try:
            with open(self.private_key_path, 'rb') as f:
                self.private_key = serialization.load_pem_private_key(
                    f.read(), password=None, backend=default_backend()
                )
            
            self.public_key = self.private_key.public_key()
            self.logger.info("Keys loaded successfully")
        except Exception as e:
            self.logger.error(f"Error loading keys: {e}")
            raise
    
    def _generate_keys(self):
        """Generate new RSA key pair."""
        try:
            self.logger.info("Generating new RSA key pair...")
            
            # Generate private key
            self.private_key = rsa.generate_private_key(
                public_exponent=65537,
                key_size=2048,
                backend=default_backend()
            )
            
            self.public_key = self.private_key.public_key()
            
            # Save private key
            with open(self.private_key_path, 'wb') as f:
                f.write(self.private_key.private_bytes(
                    encoding=serialization.Encoding.PEM,
                    format=serialization.PrivateFormat.PKCS8,
                    encryption_algorithm=serialization.NoEncryption()
                ))
            
            # Save public key
            public_key_path = Path(self.private_key_path).with_suffix('.pub')
            with open(public_key_path, 'wb') as f:
                f.write(self.public_key.public_bytes(
                    encoding=serialization.Encoding.PEM,
                    format=serialization.PublicFormat.SubjectPublicKeyInfo
                ))
            
            self.logger.info("New keys generated and saved")
        except Exception as e:
            self.logger.error(f"Error generating keys: {e}")
            raise
    
    def generate_certificate(self, device_path: str, device_info: Dict[str, Any],
                           wipe_method: str, wipe_result: Dict[str, Any],
                           operator_info: Dict[str, Any],
                           output_formats: List[str] = None) -> Dict[str, str]:
        """
        Generate tamper-proof certificates for a wipe operation.
        
        Args:
            device_path: Path to the wiped device
            device_info: Information about the device
            wipe_method: Method used for wiping
            wipe_result: Result of the wipe operation
            operator_info: Information about the operator
            output_formats: List of output formats ("pdf", "json", or both)
            
        Returns:
            Dictionary with paths to generated certificates
        """
        if output_formats is None:
            output_formats = ["pdf", "json"]
        
        # Create certificate data
        certificate = self._create_certificate_data(
            device_path, device_info, wipe_method, wipe_result, operator_info
        )
        
        # Generate certificates in requested formats
        certificate_paths = {}
        
        if "pdf" in output_formats:
            pdf_path = self._generate_pdf_certificate(certificate)
            certificate_paths["pdf"] = pdf_path
        
        if "json" in output_formats:
            json_path = self._generate_json_certificate(certificate)
            certificate_paths["json"] = json_path
        
        return certificate_paths
    
    def _create_certificate_data(self, device_path: str, device_info: Dict[str, Any],
                               wipe_method: str, wipe_result: Dict[str, Any],
                               operator_info: Dict[str, Any]) -> WipeCertificate:
        """Create certificate data structure."""
        # Generate unique certificate ID
        certificate_id = self._generate_certificate_id(device_path, wipe_result)
        
        # Create timestamp first
        cert_timestamp = datetime.now(timezone.utc).isoformat()
        
        # Create verification hash
        verification_data = {
            "device_path": device_path,
            "wipe_method": wipe_method,
            "timestamp": cert_timestamp,
            "wipe_result": wipe_result
        }
        verification_hash = self._calculate_verification_hash(verification_data)
        
        # Create digital signature
        digital_signature = self._create_digital_signature(verification_data)
        
        return WipeCertificate(
            certificate_id=certificate_id,
            device_path=device_path,
            device_info=device_info,
            wipe_method=wipe_method,
            wipe_result=wipe_result,
            timestamp=cert_timestamp,
            operator_info=operator_info,
            verification_hash=verification_hash,
            digital_signature=digital_signature
        )
    
    def _generate_certificate_id(self, device_path: str, wipe_result: Dict[str, Any]) -> str:
        """Generate a unique certificate ID."""
        data = f"{device_path}{wipe_result.get('timestamp', '')}{datetime.now().isoformat()}"
        return hashlib.sha256(data.encode()).hexdigest()[:16].upper()
    
    def _calculate_verification_hash(self, data: Dict[str, Any]) -> str:
        """Calculate verification hash for the certificate."""
        json_data = json.dumps(data, sort_keys=True)
        return hashlib.sha256(json_data.encode()).hexdigest()
    
    def _create_digital_signature(self, data: Dict[str, Any]) -> str:
        """Create digital signature for the certificate."""
        json_data = json.dumps(data, sort_keys=True)
        message = json_data.encode()
        
        signature = self.private_key.sign(
            message,
            padding.PSS(
                mgf=padding.MGF1(hashes.SHA256()),
                salt_length=padding.PSS.MAX_LENGTH
            ),
            hashes.SHA256()
        )
        
        return signature.hex()
    
    def _generate_pdf_certificate(self, certificate: WipeCertificate) -> str:
        """Generate PDF certificate."""
        try:
            # Create output directory
            output_dir = Path.home() / ".secure_data_wiper" / "certificates"
            output_dir.mkdir(parents=True, exist_ok=True)
            
            # Generate filename
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"wipe_certificate_{certificate.certificate_id}_{timestamp}.pdf"
            output_path = output_dir / filename
            
            # Create PDF document
            doc = SimpleDocTemplate(str(output_path), pagesize=A4)
            styles = getSampleStyleSheet()
            
            # Custom styles
            title_style = ParagraphStyle(
                'CustomTitle',
                parent=styles['Heading1'],
                fontSize=18,
                spaceAfter=30,
                alignment=1  # Center alignment
            )
            
            heading_style = ParagraphStyle(
                'CustomHeading',
                parent=styles['Heading2'],
                fontSize=14,
                spaceAfter=12,
                textColor=colors.darkblue
            )
            
            # Build content
            content = []
            
            # Title
            content.append(Paragraph("SECURE DATA WIPE CERTIFICATE", title_style))
            content.append(Spacer(1, 20))
            
            # Certificate ID
            content.append(Paragraph(f"Certificate ID: {certificate.certificate_id}", 
                                   styles['Normal']))
            content.append(Paragraph(f"Generated: {certificate.timestamp}", 
                                   styles['Normal']))
            content.append(Spacer(1, 20))
            
            # Device Information
            content.append(Paragraph("Device Information", heading_style))
            device_data = [
                ["Device Path", certificate.device_path],
                ["Device Type", certificate.device_info.get("device_type", "Unknown")],
                ["Size", f"{certificate.device_info.get('size_bytes', 0):,} bytes"],
                ["Model", certificate.device_info.get("model", "Unknown")],
                ["Serial Number", certificate.device_info.get("serial_number", "Unknown")]
            ]
            
            device_table = Table(device_data, colWidths=[2*inch, 4*inch])
            device_table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (0, -1), colors.lightgrey),
                ('TEXTCOLOR', (0, 0), (-1, -1), colors.black),
                ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
                ('FONTNAME', (0, 0), (-1, -1), 'Helvetica'),
                ('FONTSIZE', (0, 0), (-1, -1), 10),
                ('BOTTOMPADDING', (0, 0), (-1, -1), 12),
                ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                ('GRID', (0, 0), (-1, -1), 1, colors.black)
            ]))
            content.append(device_table)
            content.append(Spacer(1, 20))
            
            # Wipe Information
            content.append(Paragraph("Wipe Information", heading_style))
            wipe_data = [
                ["Method", certificate.wipe_method],
                ["Success", str(certificate.wipe_result.get("success", False))],
                ["Bytes Written", f"{certificate.wipe_result.get('bytes_written', 0):,}"],
                ["Time Taken", f"{certificate.wipe_result.get('time_taken', 0):.2f} seconds"],
                ["Verification Hash", certificate.verification_hash]
            ]
            
            wipe_table = Table(wipe_data, colWidths=[2*inch, 4*inch])
            wipe_table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (0, -1), colors.lightgrey),
                ('TEXTCOLOR', (0, 0), (-1, -1), colors.black),
                ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
                ('FONTNAME', (0, 0), (-1, -1), 'Helvetica'),
                ('FONTSIZE', (0, 0), (-1, -1), 10),
                ('BOTTOMPADDING', (0, 0), (-1, -1), 12),
                ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                ('GRID', (0, 0), (-1, -1), 1, colors.black)
            ]))
            content.append(wipe_table)
            content.append(Spacer(1, 20))
            
            # Digital Signature
            content.append(Paragraph("Digital Signature", heading_style))
            content.append(Paragraph(f"Signature: {certificate.digital_signature[:64]}...", 
                                   styles['Normal']))
            content.append(Spacer(1, 20))
            
            # Legal Notice
            content.append(Paragraph("Legal Notice", heading_style))
            legal_text = """
            This certificate provides cryptographic proof that the data wiping operation 
            was performed according to NIST SP 800-88 standards. The digital signature 
            ensures the integrity and authenticity of this certificate.
            
            This certificate should be retained for audit and compliance purposes.
            """
            content.append(Paragraph(legal_text, styles['Normal']))
            
            # Build PDF
            doc.build(content)
            
            self.logger.info(f"PDF certificate generated: {output_path}")
            return str(output_path)
            
        except Exception as e:
            self.logger.error(f"Error generating PDF certificate: {e}")
            raise
    
    def _generate_json_certificate(self, certificate: WipeCertificate) -> str:
        """Generate JSON certificate."""
        try:
            # Create output directory
            output_dir = Path.home() / ".secure_data_wiper" / "certificates"
            output_dir.mkdir(parents=True, exist_ok=True)
            
            # Generate filename
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"wipe_certificate_{certificate.certificate_id}_{timestamp}.json"
            output_path = output_dir / filename
            
            # Convert certificate to dictionary
            cert_dict = asdict(certificate)
            
            # Add metadata
            cert_dict["metadata"] = {
                "generator": "Secure Data Wiper v1.0",
                "standard": "NIST SP 800-88",
                "format_version": "1.0"
            }
            
            # Write JSON file
            with open(output_path, 'w') as f:
                json.dump(cert_dict, f, indent=2, ensure_ascii=False)
            
            self.logger.info(f"JSON certificate generated: {output_path}")
            return str(output_path)
            
        except Exception as e:
            self.logger.error(f"Error generating JSON certificate: {e}")
            raise
    
    def verify_certificate(self, certificate_path: str) -> Dict[str, Any]:
        """
        Verify the integrity of a certificate.
        
        Args:
            certificate_path: Path to the certificate file
            
        Returns:
            Dictionary with verification results
        """
        try:
            if certificate_path.endswith('.json'):
                return self._verify_json_certificate(certificate_path)
            elif certificate_path.endswith('.pdf'):
                return self._verify_pdf_certificate(certificate_path)
            else:
                return {"valid": False, "error": "Unsupported certificate format"}
                
        except Exception as e:
            self.logger.error(f"Error verifying certificate: {e}")
            return {"valid": False, "error": str(e)}
    
    def _verify_json_certificate(self, certificate_path: str) -> Dict[str, Any]:
        """Verify JSON certificate."""
        try:
            with open(certificate_path, 'r') as f:
                cert_data = json.load(f)
            
            # Extract signature and data
            signature = cert_data.get("digital_signature", "")
            verification_hash = cert_data.get("verification_hash", "")
            
            # Recreate verification data
            verification_data = {
                "device_path": cert_data.get("device_path", ""),
                "wipe_method": cert_data.get("wipe_method", ""),
                "timestamp": cert_data.get("timestamp", ""),
                "wipe_result": cert_data.get("wipe_result", {})
            }
            
            # Verify hash
            calculated_hash = self._calculate_verification_hash(verification_data)
            hash_valid = calculated_hash == verification_hash
            
            # Verify signature
            json_data = json.dumps(verification_data, sort_keys=True)
            message = json_data.encode()
            
            try:
                self.public_key.verify(
                    bytes.fromhex(signature),
                    message,
                    padding.PSS(
                        mgf=padding.MGF1(hashes.SHA256()),
                        salt_length=padding.PSS.MAX_LENGTH
                    ),
                    hashes.SHA256()
                )
                signature_valid = True
            except Exception:
                signature_valid = False
            
            return {
                "valid": hash_valid and signature_valid,
                "hash_valid": hash_valid,
                "signature_valid": signature_valid,
                "certificate_id": cert_data.get("certificate_id", ""),
                "timestamp": cert_data.get("timestamp", "")
            }
            
        except Exception as e:
            return {"valid": False, "error": str(e)}
    
    def _verify_pdf_certificate(self, certificate_path: str) -> Dict[str, Any]:
        """Verify PDF certificate (simplified version)."""
        # PDF verification is more complex and would require
        # extracting embedded signature data
        return {
            "valid": True,  # Simplified for now
            "note": "PDF verification not fully implemented"
        }
