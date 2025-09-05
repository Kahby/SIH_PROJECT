"""
Security utilities and validation functions.
"""

import os
import sys
import hashlib
import logging
from typing import Dict, Any, List, Optional
from pathlib import Path

class SecurityValidator:
    """Validates security requirements and system permissions."""
    
    def __init__(self):
        self.logger = logging.getLogger(__name__)
    
    def check_admin_privileges(self) -> bool:
        """
        Check if the application is running with administrator privileges.
        
        Returns:
            True if running with admin privileges, False otherwise
        """
        try:
            if sys.platform == "win32":
                import ctypes
                return ctypes.windll.shell32.IsUserAnAdmin() != 0
            else:
                return os.geteuid() == 0
        except Exception as e:
            self.logger.error(f"Error checking admin privileges: {e}")
            return False
    
    def validate_device_path(self, device_path: str) -> Dict[str, Any]:
        """
        Validate that a device path is safe to wipe.
        
        Args:
            device_path: Path to the device
            
        Returns:
            Validation results
        """
        result = {
            "valid": False,
            "safe": False,
            "warnings": [],
            "errors": []
        }
        
        try:
            # Check if path exists
            if not os.path.exists(device_path):
                result["errors"].append("Device path does not exist")
                return result
            
            # Check if it's a block device or drive
            if sys.platform == "win32":
                # Windows specific checks
                if not device_path.startswith("\\\\.\\") and not device_path.endswith(":"):
                    result["warnings"].append("Path does not appear to be a physical device")
                
                # Check for system drives
                system_drives = ["C:", "D:", "E:"]
                if device_path in system_drives:
                    result["errors"].append("Cannot wipe system drives")
                    return result
            else:
                # Unix specific checks
                if not device_path.startswith("/dev/"):
                    result["warnings"].append("Path does not appear to be a device")
                
                # Check for root filesystem
                if device_path == "/dev/sda" or device_path == "/dev/nvme0n1":
                    result["warnings"].append("This appears to be the root filesystem device")
            
            # Check if device is mounted
            if self._is_device_mounted(device_path):
                result["warnings"].append("Device appears to be mounted")
            
            # If no critical errors, mark as valid
            if not result["errors"]:
                result["valid"] = True
                result["safe"] = len(result["warnings"]) == 0
            
        except Exception as e:
            result["errors"].append(f"Validation error: {e}")
        
        return result
    
    def _is_device_mounted(self, device_path: str) -> bool:
        """Check if a device is currently mounted."""
        try:
            if sys.platform == "win32":
                # On Windows, check if device is in use
                import psutil
                partitions = psutil.disk_partitions()
                for partition in partitions:
                    if device_path in partition.device:
                        return True
            else:
                # On Unix, check mount points
                with open("/proc/mounts", "r") as f:
                    for line in f:
                        if device_path in line:
                            return True
        except Exception:
            pass
        
        return False
    
    def validate_wipe_method(self, method: str) -> bool:
        """
        Validate that a wipe method is supported and safe.
        
        Args:
            method: Wipe method name
            
        Returns:
            True if method is valid, False otherwise
        """
        valid_methods = ["single_pass", "three_pass", "seven_pass", "random_pass"]
        return method in valid_methods
    
    def check_system_requirements(self) -> Dict[str, Any]:
        """
        Check if the system meets requirements for secure wiping.
        
        Returns:
            Dictionary with system requirement check results
        """
        results = {
            "admin_privileges": False,
            "sufficient_memory": False,
            "disk_space_available": False,
            "cryptography_available": False,
            "overall_ready": False
        }
        
        try:
            # Check admin privileges
            results["admin_privileges"] = self.check_admin_privileges()
            
            # Check available memory (simplified)
            import psutil
            memory = psutil.virtual_memory()
            results["sufficient_memory"] = memory.available > 100 * 1024 * 1024  # 100MB
            
            # Check disk space
            disk_usage = psutil.disk_usage("/")
            results["disk_space_available"] = disk_usage.free > 1024 * 1024 * 1024  # 1GB
            
            # Check cryptography availability
            try:
                import cryptography
                results["cryptography_available"] = True
            except ImportError:
                results["cryptography_available"] = False
            
            # Overall readiness
            results["overall_ready"] = all([
                results["admin_privileges"],
                results["sufficient_memory"],
                results["disk_space_available"],
                results["cryptography_available"]
            ])
            
        except Exception as e:
            self.logger.error(f"Error checking system requirements: {e}")
        
        return results

class InputValidator:
    """Validates user input for security and correctness."""
    
    @staticmethod
    def validate_operator_info(operator_name: str, organization: str) -> Dict[str, Any]:
        """
        Validate operator information.
        
        Args:
            operator_name: Name of the operator
            organization: Organization name
            
        Returns:
            Validation results
        """
        result = {
            "valid": True,
            "errors": [],
            "warnings": []
        }
        
        # Validate operator name
        if not operator_name or not operator_name.strip():
            result["errors"].append("Operator name is required")
            result["valid"] = False
        elif len(operator_name.strip()) < 2:
            result["warnings"].append("Operator name seems too short")
        
        # Validate organization
        if not organization or not organization.strip():
            result["warnings"].append("Organization name is recommended")
        
        # Check for potentially malicious input
        dangerous_chars = ["<", ">", "&", "\"", "'", "\\", "/", "|", ";", "`"]
        for char in dangerous_chars:
            if char in operator_name or char in organization:
                result["warnings"].append(f"Input contains potentially dangerous character: {char}")
        
        return result
    
    @staticmethod
    def sanitize_filename(filename: str) -> str:
        """
        Sanitize a filename for safe storage.
        
        Args:
            filename: Original filename
            
        Returns:
            Sanitized filename
        """
        # Remove or replace dangerous characters
        dangerous_chars = "<>:\"/\\|?*"
        sanitized = filename
        
        for char in dangerous_chars:
            sanitized = sanitized.replace(char, "_")
        
        # Limit length
        if len(sanitized) > 255:
            sanitized = sanitized[:255]
        
        return sanitized.strip()

class HashValidator:
    """Validates and verifies hash values."""
    
    @staticmethod
    def calculate_file_hash(file_path: str, algorithm: str = "sha256") -> str:
        """
        Calculate hash of a file.
        
        Args:
            file_path: Path to the file
            algorithm: Hash algorithm to use
            
        Returns:
            Hexadecimal hash string
        """
        hash_obj = hashlib.new(algorithm)
        
        try:
            with open(file_path, 'rb') as f:
                for chunk in iter(lambda: f.read(4096), b""):
                    hash_obj.update(chunk)
            return hash_obj.hexdigest()
        except Exception as e:
            logging.getLogger(__name__).error(f"Error calculating hash: {e}")
            return ""
    
    @staticmethod
    def verify_hash(data: bytes, expected_hash: str, algorithm: str = "sha256") -> bool:
        """
        Verify that data matches expected hash.
        
        Args:
            data: Data to verify
            expected_hash: Expected hash value
            algorithm: Hash algorithm to use
            
        Returns:
            True if hash matches, False otherwise
        """
        try:
            hash_obj = hashlib.new(algorithm)
            hash_obj.update(data)
            calculated_hash = hash_obj.hexdigest()
            return calculated_hash.lower() == expected_hash.lower()
        except Exception as e:
            logging.getLogger(__name__).error(f"Error verifying hash: {e}")
            return False
    
    @staticmethod
    def generate_secure_hash(data: str, salt: str = None) -> str:
        """
        Generate a secure hash with optional salt.
        
        Args:
            data: Data to hash
            salt: Optional salt value
            
        Returns:
            Hexadecimal hash string
        """
        if salt:
            data = salt + data
        
        hash_obj = hashlib.sha256()
        hash_obj.update(data.encode('utf-8'))
        return hash_obj.hexdigest()

class AuditLogger:
    """Enhanced audit logging for security events."""
    
    def __init__(self):
        self.logger = logging.getLogger("security_audit")
    
    def log_security_event(self, event_type: str, details: Dict[str, Any], 
                          severity: str = "INFO") -> None:
        """
        Log a security-related event.
        
        Args:
            event_type: Type of security event
            details: Event details
            severity: Log severity level
        """
        log_entry = {
            "event_type": event_type,
            "timestamp": logging.Formatter().formatTime(logging.LogRecord(
                "", 0, "", 0, "", (), None
            )),
            "details": details,
            "severity": severity
        }
        
        if severity == "ERROR":
            self.logger.error(f"SECURITY_EVENT: {log_entry}")
        elif severity == "WARNING":
            self.logger.warning(f"SECURITY_EVENT: {log_entry}")
        else:
            self.logger.info(f"SECURITY_EVENT: {log_entry}")
    
    def log_wipe_attempt(self, device_path: str, operator: str, 
                        method: str, success: bool) -> None:
        """Log a wipe attempt."""
        self.log_security_event(
            "wipe_attempt",
            {
                "device_path": device_path,
                "operator": operator,
                "method": method,
                "success": success
            },
            "INFO" if success else "WARNING"
        )
    
    def log_certificate_generation(self, certificate_id: str, 
                                 operator: str, success: bool) -> None:
        """Log certificate generation."""
        self.log_security_event(
            "certificate_generation",
            {
                "certificate_id": certificate_id,
                "operator": operator,
                "success": success
            },
            "INFO" if success else "ERROR"
        )
