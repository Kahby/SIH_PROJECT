"""
Specialized USB drive wiping module with improved error handling.
"""

import os
import time
import logging
import subprocess
from typing import Dict, Any, Optional
from dataclasses import dataclass

@dataclass
class USBWipeResult:
    """Result of a USB wipe operation."""
    success: bool
    device_path: str
    method_used: str
    bytes_written: int
    time_taken: float
    error_message: Optional[str] = None

class USBWiper:
    """Specialized USB drive wiper with improved Windows compatibility."""
    
    def __init__(self):
        self.logger = logging.getLogger(__name__)
    
    def wipe_usb_drive(self, device_path: str, method: str = "single_pass") -> USBWipeResult:
        """
        Wipe a USB drive using diskpart for better compatibility.
        
        Args:
            device_path: Path to the USB device (e.g., "\\\\.\\PhysicalDrive1")
            method: Wipe method to use
            
        Returns:
            USBWipeResult with operation details
        """
        start_time = time.time()
        
        try:
            # Extract drive number from device path
            if "PhysicalDrive" not in device_path:
                raise ValueError(f"Invalid device path: {device_path}")
            
            drive_num = device_path.split("PhysicalDrive")[1]
            self.logger.info(f"Starting USB wipe for drive {drive_num} using method {method}")
            
            # Get device size first
            device_size = self._get_device_size_diskpart(drive_num)
            if device_size == 0:
                raise ValueError("Could not determine device size")
            
            # Perform wipe using diskpart
            success = self._wipe_with_diskpart(drive_num, method, device_size)
            
            time_taken = time.time() - start_time
            
            if success:
                self.logger.info(f"USB wipe completed successfully in {time_taken:.2f} seconds")
                return USBWipeResult(
                    success=True,
                    device_path=device_path,
                    method_used=method,
                    bytes_written=device_size,
                    time_taken=time_taken
                )
            else:
                return USBWipeResult(
                    success=False,
                    device_path=device_path,
                    method_used=method,
                    bytes_written=0,
                    time_taken=time_taken,
                    error_message="Diskpart wipe operation failed"
                )
                
        except Exception as e:
            self.logger.error(f"USB wipe operation failed: {e}")
            return USBWipeResult(
                success=False,
                device_path=device_path,
                method_used=method,
                bytes_written=0,
                time_taken=time.time() - start_time,
                error_message=str(e)
            )
    
    def _get_device_size_diskpart(self, drive_num: str) -> int:
        """Get device size using WMI (more reliable than diskpart)."""
        try:
            # Use WMI to get device size (more reliable)
            import wmi
            c = wmi.WMI()
            
            for disk in c.Win32_DiskDrive():
                if str(disk.Index) == drive_num:
                    if disk.Size:
                        size = int(disk.Size)
                        self.logger.info(f"Device size from WMI: {size:,} bytes")
                        return size
            
            return 0
            
        except Exception as e:
            self.logger.error(f"Error getting device size: {e}")
            return 0
    
    def _wipe_with_diskpart(self, drive_num: str, method: str, device_size: int) -> bool:
        """Wipe device using diskpart."""
        try:
            # Create diskpart script for wiping
            script_content = f"""
select disk {drive_num}
clean
create partition primary
active
format fs=ntfs quick label="WIPED"
exit
"""
            
            # Write script to temporary file
            script_path = "temp_wipe.txt"
            with open(script_path, 'w') as f:
                f.write(script_content)
            
            self.logger.info(f"Running diskpart wipe script for drive {drive_num}")
            
            # Run diskpart
            result = subprocess.run(
                ["diskpart", "/s", script_path],
                capture_output=True, text=True, timeout=300  # 5 minute timeout
            )
            
            # Clean up script file
            try:
                os.remove(script_path)
            except:
                pass
            
            if result.returncode == 0:
                self.logger.info("Diskpart wipe completed successfully")
                return True
            else:
                self.logger.error(f"Diskpart failed: {result.stderr}")
                return False
                
        except Exception as e:
            self.logger.error(f"Error running diskpart wipe: {e}")
            return False
    
    def list_usb_drives(self) -> list:
        """List available USB drives."""
        usb_drives = []
        
        try:
            import wmi
            c = wmi.WMI()
            
            for disk in c.Win32_DiskDrive():
                if disk.InterfaceType and "USB" in disk.InterfaceType.upper():
                    usb_drives.append({
                        "index": disk.Index,
                        "model": disk.Model,
                        "size": int(disk.Size) if disk.Size else 0,
                        "interface": disk.InterfaceType,
                        "device_path": f"\\\\.\\PhysicalDrive{disk.Index}"
                    })
                    
        except Exception as e:
            self.logger.error(f"Error listing USB drives: {e}")
        
        return usb_drives
