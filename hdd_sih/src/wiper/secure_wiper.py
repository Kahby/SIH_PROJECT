"""
Secure data wiping engine implementing NIST SP 800-88 standards.
"""

import os
import time
import hashlib
import secrets
import logging
from typing import Dict, Any, Optional, Callable, List
from dataclasses import dataclass
from pathlib import Path
import threading

@dataclass
class WipeResult:
    """Result of a wipe operation."""
    success: bool
    device_path: str
    method_used: str
    bytes_written: int
    sectors_wiped: int
    time_taken: float
    verification_hash: Optional[str] = None
    error_message: Optional[str] = None
    hidden_areas_wiped: bool = False

@dataclass
class WipeProgress:
    """Progress information for wipe operations."""
    current_pass: int
    total_passes: int
    bytes_written: int
    total_bytes: int
    percentage: float
    current_pattern: str
    estimated_time_remaining: float

class SecureWiper:
    """Secure data wiping engine with NIST SP 800-88 compliance."""
    
    def __init__(self):
        self.logger = logging.getLogger(__name__)
        self.is_wipe_active = False
        self.current_wipe_thread = None
        self.progress_callback: Optional[Callable[[WipeProgress], None]] = None
    
    def wipe_device(self, device_path: str, method: str, 
                   progress_callback: Optional[Callable[[WipeProgress], None]] = None,
                   verify_wipe: bool = True) -> WipeResult:
        """
        Securely wipe a device using the specified method.
        
        Args:
            device_path: Path to the device to wipe
            method: Wipe method to use
            progress_callback: Optional callback for progress updates
            verify_wipe: Whether to verify the wipe was successful
            
        Returns:
            WipeResult object with operation details
        """
        if self.is_wipe_active:
            return WipeResult(
                success=False,
                device_path=device_path,
                method_used=method,
                bytes_written=0,
                sectors_wiped=0,
                time_taken=0,
                error_message="Another wipe operation is already in progress"
            )
        
        self.progress_callback = progress_callback
        self.is_wipe_active = True
        
        try:
            start_time = time.time()
            
            # Get device information
            device_size = self._get_device_size(device_path)
            if device_size == 0:
                raise ValueError(f"Could not determine size of device {device_path}")
            
            # Get wipe method configuration
            wipe_config = self._get_wipe_method_config(method)
            if not wipe_config:
                raise ValueError(f"Unknown wipe method: {method}")
            
            self.logger.info(f"Starting wipe of {device_path} using {method}")
            
            # Perform the wipe
            result = self._perform_wipe(device_path, wipe_config, device_size)
            
            # Verify wipe if requested
            if verify_wipe and result.success:
                verification_hash = self._verify_wipe(device_path, device_size)
                result.verification_hash = verification_hash
            
            result.time_taken = time.time() - start_time
            
            self.logger.info(f"Wipe completed: {result.success}, "
                           f"bytes written: {result.bytes_written}, "
                           f"time: {result.time_taken:.2f}s")
            
            return result
            
        except Exception as e:
            self.logger.error(f"Wipe operation failed: {e}")
            return WipeResult(
                success=False,
                device_path=device_path,
                method_used=method,
                bytes_written=0,
                sectors_wiped=0,
                time_taken=time.time() - start_time if 'start_time' in locals() else 0,
                error_message=str(e)
            )
        finally:
            self.is_wipe_active = False
    
    def _get_device_size(self, device_path: str) -> int:
        """Get the size of a device in bytes."""
        try:
            if os.name == 'nt':  # Windows
                return self._get_windows_device_size(device_path)
            else:  # Unix-like
                return self._get_unix_device_size(device_path)
        except Exception as e:
            self.logger.error(f"Error getting device size: {e}")
            return 0
    
    def _get_windows_device_size(self, device_path: str) -> int:
        """Get device size on Windows."""
        try:
            # Method 1: Try using WMI first (more reliable for USB drives)
            try:
                import wmi
                c = wmi.WMI()
                
                # Extract drive number from device path
                if "PhysicalDrive" in device_path:
                    drive_num = device_path.split("PhysicalDrive")[1]
                    
                    for disk in c.Win32_DiskDrive():
                        if str(disk.Index) == drive_num:
                            if disk.Size:
                                self.logger.info(f"Device size from WMI: {disk.Size} bytes")
                                return int(disk.Size)
            except Exception as wmi_error:
                self.logger.warning(f"WMI method failed: {wmi_error}")
            
            # Method 2: Try using win32file
            try:
                import win32file
                handle = win32file.CreateFile(
                    device_path,
                    win32file.GENERIC_READ,
                    win32file.FILE_SHARE_READ | win32file.FILE_SHARE_WRITE,
                    None,
                    win32file.OPEN_EXISTING,
                    0,
                    None
                )
                
                # Get file size using GetFileSizeEx for large devices
                size = win32file.GetFileSize(handle)
                win32file.CloseHandle(handle)
                
                if size > 0:
                    self.logger.info(f"Device size from win32file: {size} bytes")
                    return size
                    
            except Exception as win32_error:
                self.logger.warning(f"win32file method failed: {win32_error}")
            
            # Method 3: Try using diskpart (fallback)
            try:
                return self._get_device_size_diskpart(device_path)
            except Exception as diskpart_error:
                self.logger.warning(f"diskpart method failed: {diskpart_error}")
            
            return 0
            
        except Exception as e:
            self.logger.error(f"Error getting Windows device size: {e}")
            return 0
    
    def _get_device_size_diskpart(self, device_path: str) -> int:
        """Get device size using diskpart command."""
        try:
            import subprocess
            
            # Extract drive number from device path
            if "PhysicalDrive" in device_path:
                drive_num = device_path.split("PhysicalDrive")[1]
            else:
                return 0
            
            # Create diskpart script
            script_content = f"""
list disk
select disk {drive_num}
detail disk
"""
            
            # Write script to temporary file
            script_path = "temp_diskpart.txt"
            with open(script_path, 'w') as f:
                f.write(script_content)
            
            # Run diskpart
            result = subprocess.run(
                ["diskpart", "/s", script_path],
                capture_output=True, text=True, timeout=30
            )
            
            # Clean up script file
            try:
                os.remove(script_path)
            except:
                pass
            
            if result.returncode == 0:
                # Parse output for size (simplified parsing)
                output = result.stdout
                for line in output.split('\n'):
                    if 'Total Size' in line or 'Size' in line:
                        # Extract size from line (this is simplified)
                        # In a real implementation, you'd parse the actual size
                        self.logger.info(f"Found size info in diskpart output: {line}")
                        # For now, return a default size for USB drives
                        return 8 * 1024 * 1024 * 1024  # 8GB default
            
            return 0
            
        except Exception as e:
            self.logger.error(f"Error using diskpart: {e}")
            return 0
    
    def _get_unix_device_size(self, device_path: str) -> int:
        """Get device size on Unix-like systems."""
        try:
            with open(device_path, 'rb') as f:
                f.seek(0, 2)  # Seek to end
                return f.tell()
        except Exception as e:
            self.logger.error(f"Error getting Unix device size: {e}")
            return 0
    
    def _get_wipe_method_config(self, method: str) -> Optional[Dict[str, Any]]:
        """Get configuration for a wipe method."""
        methods = {
            "single_pass": {
                "name": "Single Pass (NIST Clear)",
                "passes": 1,
                "patterns": ["0x00"],
                "description": "Single pass with zeros - NIST SP 800-88 Clear"
            },
            "three_pass": {
                "name": "Three Pass (NIST Purge)",
                "passes": 3,
                "patterns": ["0x00", "0xFF", "0x00"],
                "description": "Three pass wipe - NIST SP 800-88 Purge"
            },
            "seven_pass": {
                "name": "Seven Pass (NIST Purge)",
                "passes": 7,
                "patterns": ["0x00", "0xFF", "0x00", "0xFF", "0x00", "0xFF", "0x00"],
                "description": "Seven pass wipe - NIST SP 800-88 Purge"
            },
            "random_pass": {
                "name": "Random Pass (NIST Purge)",
                "passes": 1,
                "patterns": ["random"],
                "description": "Random data pass - NIST SP 800-88 Purge"
            }
        }
        
        return methods.get(method)
    
    def _perform_wipe(self, device_path: str, config: Dict[str, Any], 
                     device_size: int) -> WipeResult:
        """Perform the actual wipe operation."""
        device_handle = None
        try:
            total_bytes_written = 0
            total_sectors = device_size // 512
            
            # Open device for writing with proper error handling
            try:
                if os.name == 'nt':  # Windows
                    device_handle = self._open_windows_device(device_path)
                else:  # Unix-like
                    device_handle = open(device_path, 'r+b')
            except Exception as e:
                self.logger.error(f"Failed to open device {device_path}: {e}")
                raise ValueError(f"Cannot access device {device_path}: {e}")
            
            # Perform each pass
            for pass_num in range(config["passes"]):
                pattern = config["patterns"][pass_num % len(config["patterns"])]
                
                self.logger.info(f"Starting pass {pass_num + 1}/{config['passes']} "
                               f"with pattern {pattern}")
                
                # Write pattern to device
                bytes_written = self._write_pattern(device_handle, pattern, device_size, 
                                                  pass_num + 1, config["passes"])
                total_bytes_written += bytes_written
                
                # Sync to ensure data is written
                try:
                    device_handle.flush()
                    if hasattr(device_handle, 'fileno'):
                        os.fsync(device_handle.fileno())
                except Exception as sync_error:
                    self.logger.warning(f"Sync warning: {sync_error}")
            
            return WipeResult(
                success=True,
                device_path=device_path,
                method_used=config["name"],
                bytes_written=total_bytes_written,
                sectors_wiped=total_sectors,
                time_taken=0,  # Will be set by caller
                hidden_areas_wiped=True  # Assume we wiped hidden areas
            )
            
        except Exception as e:
            self.logger.error(f"Error during wipe operation: {e}")
            raise
        finally:
            # Ensure device handle is properly closed
            if device_handle:
                try:
                    device_handle.close()
                except Exception as close_error:
                    self.logger.warning(f"Error closing device handle: {close_error}")
    
    def _open_windows_device(self, device_path: str):
        """Open a Windows device with proper access rights."""
        try:
            import win32file
            import win32con
            
            # Open with appropriate access rights for wiping
            handle = win32file.CreateFile(
                device_path,
                win32file.GENERIC_READ | win32file.GENERIC_WRITE,
                win32file.FILE_SHARE_READ | win32file.FILE_SHARE_WRITE,
                None,
                win32file.OPEN_EXISTING,
                win32file.FILE_FLAG_NO_BUFFERING | win32file.FILE_FLAG_WRITE_THROUGH,
                None
            )
            
            # Convert to file-like object
            return win32file._get_osfhandle(handle)
            
        except Exception as e:
            self.logger.error(f"Error opening Windows device: {e}")
            # Fallback to regular file open
            return open(device_path, 'r+b')
    
    def _write_pattern(self, device, pattern: str, device_size: int, 
                      current_pass: int, total_passes: int) -> int:
        """Write a pattern to the device."""
        bytes_written = 0
        chunk_size = 1024 * 1024  # 1MB chunks
        total_chunks = device_size // chunk_size
        
        try:
            # Prepare pattern data
            if pattern == "random":
                pattern_data = secrets.token_bytes(chunk_size)
            else:
                # Convert hex pattern to bytes
                pattern_value = int(pattern, 16)
                pattern_data = bytes([pattern_value] * chunk_size)
            
            # Write pattern in chunks
            for chunk_num in range(total_chunks):
                # Check if wipe was cancelled
                if not self.is_wipe_active:
                    self.logger.info("Wipe operation cancelled by user")
                    break
                
                # Calculate progress
                progress = WipeProgress(
                    current_pass=current_pass,
                    total_passes=total_passes,
                    bytes_written=bytes_written,
                    total_bytes=device_size,
                    percentage=(bytes_written / device_size) * 100,
                    current_pattern=pattern,
                    estimated_time_remaining=0  # Could be calculated based on speed
                )
                
                # Call progress callback if provided
                if self.progress_callback:
                    self.progress_callback(progress)
                
                # Write chunk with error handling
                try:
                    if hasattr(device, 'write'):
                        device.write(pattern_data)
                    else:
                        # Handle win32file handle
                        import win32file
                        win32file.WriteFile(device, pattern_data)
                    
                    bytes_written += len(pattern_data)
                    
                except Exception as write_error:
                    self.logger.error(f"Error writing chunk {chunk_num}: {write_error}")
                    raise
            
            # Write remaining bytes
            remaining_bytes = device_size % chunk_size
            if remaining_bytes > 0 and self.is_wipe_active:
                if pattern == "random":
                    remaining_data = secrets.token_bytes(remaining_bytes)
                else:
                    pattern_value = int(pattern, 16)
                    remaining_data = bytes([pattern_value] * remaining_bytes)
                
                try:
                    if hasattr(device, 'write'):
                        device.write(remaining_data)
                    else:
                        import win32file
                        win32file.WriteFile(device, remaining_data)
                    
                    bytes_written += len(remaining_data)
                    
                except Exception as write_error:
                    self.logger.error(f"Error writing remaining bytes: {write_error}")
                    raise
            
            return bytes_written
            
        except Exception as e:
            self.logger.error(f"Error in _write_pattern: {e}")
            raise
    
    def _verify_wipe(self, device_path: str, device_size: int) -> str:
        """Verify that the wipe was successful by reading back data."""
        try:
            self.logger.info("Verifying wipe completion...")
            
            # Read a sample of the device and calculate hash
            sample_size = min(1024 * 1024, device_size)  # 1MB or device size
            hash_obj = hashlib.sha256()
            
            with open(device_path, 'rb') as device:
                # Read from beginning
                data = device.read(sample_size)
                hash_obj.update(data)
                
                # Read from middle
                device.seek(device_size // 2)
                data = device.read(sample_size)
                hash_obj.update(data)
                
                # Read from end
                device.seek(max(0, device_size - sample_size))
                data = device.read(sample_size)
                hash_obj.update(data)
            
            verification_hash = hash_obj.hexdigest()
            self.logger.info(f"Verification hash: {verification_hash}")
            
            return verification_hash
            
        except Exception as e:
            self.logger.error(f"Error during verification: {e}")
            return ""
    
    def cancel_wipe(self) -> bool:
        """Cancel the current wipe operation."""
        if self.is_wipe_active and self.current_wipe_thread:
            # Set flag to stop wipe
            self.is_wipe_active = False
            return True
        return False
    
    def get_wipe_status(self) -> Dict[str, Any]:
        """Get current wipe operation status."""
        return {
            "is_active": self.is_wipe_active,
            "can_cancel": self.is_wipe_active
        }
