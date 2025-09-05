"""
Logging configuration for the secure data wiping application.
"""

import logging
import logging.handlers
import os
from pathlib import Path
from datetime import datetime

def setup_logging(log_level: str = "INFO", log_to_file: bool = True) -> logging.Logger:
    """
    Setup logging configuration for the application.
    
    Args:
        log_level: Logging level (DEBUG, INFO, WARNING, ERROR, CRITICAL)
        log_to_file: Whether to log to file in addition to console
    
    Returns:
        Configured logger instance
    """
    # Create logs directory
    log_dir = Path.home() / ".secure_data_wiper" / "logs"
    log_dir.mkdir(parents=True, exist_ok=True)
    
    # Configure root logger
    logger = logging.getLogger()
    logger.setLevel(getattr(logging, log_level.upper()))
    
    # Clear existing handlers
    logger.handlers.clear()
    
    # Create formatter
    formatter = logging.Formatter(
        '%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S'
    )
    
    # Console handler
    console_handler = logging.StreamHandler()
    console_handler.setLevel(logging.INFO)
    console_handler.setFormatter(formatter)
    logger.addHandler(console_handler)
    
    # File handler (if enabled)
    if log_to_file:
        log_file = log_dir / f"secure_data_wiper_{datetime.now().strftime('%Y%m%d')}.log"
        file_handler = logging.handlers.RotatingFileHandler(
            log_file, maxBytes=10*1024*1024, backupCount=5
        )
        file_handler.setLevel(getattr(logging, log_level.upper()))
        file_handler.setFormatter(formatter)
        logger.addHandler(file_handler)
    
    return logger

def get_audit_logger() -> logging.Logger:
    """
    Get a specialized logger for audit trail logging.
    
    Returns:
        Audit logger instance
    """
    audit_logger = logging.getLogger("audit")
    
    if not audit_logger.handlers:
        # Create audit log directory
        log_dir = Path.home() / ".secure_data_wiper" / "audit_logs"
        log_dir.mkdir(parents=True, exist_ok=True)
        
        # Create audit log file
        audit_file = log_dir / f"audit_{datetime.now().strftime('%Y%m%d')}.log"
        
        # Create file handler for audit logs
        audit_handler = logging.handlers.RotatingFileHandler(
            audit_file, maxBytes=50*1024*1024, backupCount=10
        )
        audit_handler.setLevel(logging.INFO)
        
        # Create formatter for audit logs
        audit_formatter = logging.Formatter(
            '%(asctime)s - AUDIT - %(message)s',
            datefmt='%Y-%m-%d %H:%M:%S'
        )
        audit_handler.setFormatter(audit_formatter)
        
        audit_logger.addHandler(audit_handler)
        audit_logger.setLevel(logging.INFO)
        audit_logger.propagate = False  # Don't propagate to root logger
    
    return audit_logger

def log_wipe_operation(device_path: str, wipe_method: str, success: bool, 
                      details: dict = None) -> None:
    """
    Log a wipe operation to the audit trail.
    
    Args:
        device_path: Path to the device that was wiped
        wipe_method: Method used for wiping
        success: Whether the operation was successful
        details: Additional details about the operation
    """
    audit_logger = get_audit_logger()
    
    log_entry = {
        "operation": "data_wipe",
        "device": device_path,
        "method": wipe_method,
        "success": success,
        "timestamp": datetime.now().isoformat(),
        "details": details or {}
    }
    
    if success:
        audit_logger.info(f"WIPE_SUCCESS: {log_entry}")
    else:
        audit_logger.error(f"WIPE_FAILED: {log_entry}")

def log_certificate_generation(device_path: str, certificate_path: str, 
                              success: bool) -> None:
    """
    Log certificate generation to the audit trail.
    
    Args:
        device_path: Path to the device
        certificate_path: Path to the generated certificate
        success: Whether the operation was successful
    """
    audit_logger = get_audit_logger()
    
    log_entry = {
        "operation": "certificate_generation",
        "device": device_path,
        "certificate": certificate_path,
        "success": success,
        "timestamp": datetime.now().isoformat()
    }
    
    if success:
        audit_logger.info(f"CERT_GENERATED: {log_entry}")
    else:
        audit_logger.error(f"CERT_FAILED: {log_entry}")
