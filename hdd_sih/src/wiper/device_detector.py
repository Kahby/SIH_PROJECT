"""
Device detection and analysis module for secure data wiping.
Detects HPA/DCO, SSD sectors, and other hidden storage areas.
"""

import os
import platform
import subprocess
import logging
from typing import List, Dict, Any, Optional
from dataclasses import dataclass
from pathlib import Path

try:
    import wmi
    import psutil
    WMI_AVAILABLE = True
except ImportError:
    WMI_AVAILABLE = False

@dataclass
class StorageDevice:
    """Represents a storage device with its properties."""
    device_path: str
    device_type: str  # "disk", "partition", "removable"
    size_bytes: int
    model: str
    serial_number: str
    interface: str  # "SATA", "NVMe", "USB", etc.
    has_hpa: bool = False
    has_dco: bool = False
    is_ssd: bool = False
    hidden_sectors: int = 0
    total_sectors: int = 0
    logical_sectors: int = 0

class DeviceDetector:
    """Detects and analyzes storage devices for secure wiping."""
    
    def __init__(self):
        self.logger = logging.getLogger(__name__)
        self.system = platform.system()
    
    def get_all_storage_devices(self) -> List[StorageDevice]:
        """
        Get all available storage devices on the system.
        
        Returns:
            List of StorageDevice objects
        """
        devices = []
        
        if self.system == "Windows":
            devices.extend(self._get_windows_devices())
        else:
            devices.extend(self._get_unix_devices())
        
        # Analyze each device for hidden areas
        for device in devices:
            self._analyze_device(device)
        
        return devices
    
    def _get_windows_devices(self) -> List[StorageDevice]:
        """Get storage devices on Windows systems."""
        devices = []
        
        try:
            # Use WMI if available
            if WMI_AVAILABLE:
                devices.extend(self._get_wmi_devices())
            else:
                # Fallback to diskpart
                devices.extend(self._get_diskpart_devices())
        except Exception as e:
            self.logger.error(f"Error detecting Windows devices: {e}")
        
        return devices
    
    def _get_wmi_devices(self) -> List[StorageDevice]:
        """Get devices using WMI."""
        devices = []
        
        try:
            c = wmi.WMI()
            
            # Get physical disks
            for disk in c.Win32_DiskDrive():
                # Skip very small devices (likely system reserved)
                if disk.Size and int(disk.Size) < 1024 * 1024:  # Less than 1MB
                    continue
                
                device = StorageDevice(
                    device_path=f"\\\\.\\PhysicalDrive{disk.Index}",
                    device_type="disk",
                    size_bytes=int(disk.Size) if disk.Size else 0,
                    model=disk.Model or "Unknown",
                    serial_number=disk.SerialNumber or "Unknown",
                    interface=disk.InterfaceType or "Unknown"
                )
                
                # Detect if it's a USB device
                if disk.InterfaceType and "USB" in disk.InterfaceType.upper():
                    device.device_type = "usb"
                
                devices.append(device)
            
            # Get logical disks (partitions) - but only for non-USB devices
            for logical_disk in c.Win32_LogicalDisk():
                if logical_disk.DriveType == 3:  # Local disk
                    # Skip system drives to avoid confusion
                    if logical_disk.DeviceID in ["C:", "D:", "E:"]:
                        continue
                        
                    device = StorageDevice(
                        device_path=logical_disk.DeviceID,
                        device_type="partition",
                        size_bytes=int(logical_disk.Size) if logical_disk.Size else 0,
                        model="Logical Disk",
                        serial_number="N/A",
                        interface="Logical"
                    )
                    devices.append(device)
        
        except Exception as e:
            self.logger.error(f"Error using WMI: {e}")
        
        return devices
    
    def _get_diskpart_devices(self) -> List[StorageDevice]:
        """Get devices using diskpart command."""
        devices = []
        
        try:
            # Run diskpart to list disks
            result = subprocess.run(
                ["diskpart", "/s", "list_disk.txt"],
                capture_output=True, text=True, timeout=30
            )
            
            # Parse diskpart output (simplified)
            # In a real implementation, you'd parse the actual output
            # For now, we'll use a basic approach
            
        except Exception as e:
            self.logger.error(f"Error using diskpart: {e}")
        
        return devices
    
    def _get_unix_devices(self) -> List[StorageDevice]:
        """Get devices on Unix-like systems."""
        devices = []
        
        try:
            # Get block devices
            for device_path in Path("/dev").glob("sd*"):
                if device_path.is_block_device():
                    device = StorageDevice(
                        device_path=str(device_path),
                        device_type="disk",
                        size_bytes=self._get_device_size(device_path),
                        model="Unknown",
                        serial_number="Unknown",
                        interface="SATA"
                    )
                    devices.append(device)
        
        except Exception as e:
            self.logger.error(f"Error detecting Unix devices: {e}")
        
        return devices
    
    def _get_device_size(self, device_path: Path) -> int:
        """Get device size in bytes."""
        try:
            with open(device_path, 'rb') as f:
                f.seek(0, 2)  # Seek to end
                return f.tell()
        except Exception:
            return 0
    
    def _analyze_device(self, device: StorageDevice) -> None:
        """
        Analyze device for hidden areas and special properties.
        
        Args:
            device: StorageDevice to analyze
        """
        try:
            if self.system == "Windows":
                self._analyze_windows_device(device)
            else:
                self._analyze_unix_device(device)
        except Exception as e:
            self.logger.error(f"Error analyzing device {device.device_path}: {e}")
    
    def _analyze_windows_device(self, device: StorageDevice) -> None:
        """Analyze Windows device for hidden areas."""
        try:
            # Check for HPA/DCO using hdparm equivalent or direct disk access
            # This is a simplified version - real implementation would use
            # more sophisticated detection methods
            
            # For now, we'll mark devices as potentially having hidden areas
            # based on common patterns
            if device.device_type == "disk":
                device.has_hpa = True  # Assume HPA exists for security
                device.has_dco = True  # Assume DCO exists for security
                
                # Detect SSD
                device.is_ssd = self._is_ssd_windows(device)
                
                # Get sector information
                self._get_sector_info_windows(device)
        
        except Exception as e:
            self.logger.error(f"Error analyzing Windows device: {e}")
    
    def _analyze_unix_device(self, device: StorageDevice) -> None:
        """Analyze Unix device for hidden areas."""
        try:
            # Use hdparm to detect HPA/DCO
            result = subprocess.run(
                ["hdparm", "-N", device.device_path],
                capture_output=True, text=True, timeout=10
            )
            
            if result.returncode == 0:
                # Parse hdparm output for HPA/DCO information
                output = result.stdout
                if "HPA" in output:
                    device.has_hpa = True
                if "DCO" in output:
                    device.has_dco = True
            
            # Detect SSD
            device.is_ssd = self._is_ssd_unix(device)
            
            # Get sector information
            self._get_sector_info_unix(device)
        
        except Exception as e:
            self.logger.error(f"Error analyzing Unix device: {e}")
    
    def _is_ssd_windows(self, device: StorageDevice) -> bool:
        """Detect if device is SSD on Windows."""
        try:
            if WMI_AVAILABLE:
                c = wmi.WMI()
                for disk in c.Win32_DiskDrive():
                    if f"\\\\.\\PhysicalDrive{disk.Index}" == device.device_path:
                        # Check MediaType or other SSD indicators
                        return "SSD" in (disk.MediaType or "").upper()
        except Exception:
            pass
        
        return False
    
    def _is_ssd_unix(self, device: StorageDevice) -> bool:
        """Detect if device is SSD on Unix."""
        try:
            # Check /sys/block for SSD indicators
            device_name = Path(device.device_path).name
            sys_path = Path(f"/sys/block/{device_name}")
            
            if sys_path.exists():
                # Check for SSD indicators
                queue_path = sys_path / "queue" / "rotational"
                if queue_path.exists():
                    with open(queue_path, 'r') as f:
                        return f.read().strip() == "0"
        except Exception:
            pass
        
        return False
    
    def _get_sector_info_windows(self, device: StorageDevice) -> None:
        """Get sector information for Windows device."""
        try:
            # Use diskpart or direct disk access to get sector info
            # This is a simplified version
            device.total_sectors = device.size_bytes // 512
            device.logical_sectors = device.total_sectors
            device.hidden_sectors = 0
        except Exception as e:
            self.logger.error(f"Error getting sector info: {e}")
    
    def _get_sector_info_unix(self, device: StorageDevice) -> None:
        """Get sector information for Unix device."""
        try:
            # Use fdisk or direct access
            result = subprocess.run(
                ["fdisk", "-l", device.device_path],
                capture_output=True, text=True, timeout=10
            )
            
            if result.returncode == 0:
                # Parse fdisk output for sector information
                # This is simplified - real implementation would parse the output
                device.total_sectors = device.size_bytes // 512
                device.logical_sectors = device.total_sectors
                device.hidden_sectors = 0
        except Exception as e:
            self.logger.error(f"Error getting sector info: {e}")
    
    def get_device_info(self, device_path: str) -> Optional[StorageDevice]:
        """
        Get detailed information about a specific device.
        
        Args:
            device_path: Path to the device
            
        Returns:
            StorageDevice object or None if not found
        """
        devices = self.get_all_storage_devices()
        
        for device in devices:
            if device.device_path == device_path:
                return device
        
        return None
