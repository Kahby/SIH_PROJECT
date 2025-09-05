"""
Bootable ISO/USB creation utilities for offline data wiping.
"""

import os
import sys
import shutil
import subprocess
import logging
from pathlib import Path
from typing import Dict, Any, Optional, List

class BootableCreator:
    """Creates bootable ISO/USB images for offline data wiping."""
    
    def __init__(self):
        self.logger = logging.getLogger(__name__)
        self.temp_dir = Path.home() / ".secure_data_wiper" / "bootable_temp"
        self.output_dir = Path.home() / ".secure_data_wiper" / "bootable_output"
        
        # Create directories
        self.temp_dir.mkdir(parents=True, exist_ok=True)
        self.output_dir.mkdir(parents=True, exist_ok=True)
    
    def create_bootable_iso(self, output_path: Optional[str] = None) -> Dict[str, Any]:
        """
        Create a bootable ISO image for offline data wiping.
        
        Args:
            output_path: Optional custom output path for the ISO
            
        Returns:
            Dictionary with creation results
        """
        try:
            self.logger.info("Starting bootable ISO creation...")
            
            # Set default output path
            if not output_path:
                timestamp = self._get_timestamp()
                output_path = self.output_dir / f"secure_data_wiper_{timestamp}.iso"
            
            # Create ISO structure
            iso_structure = self._create_iso_structure()
            
            # Copy application files
            self._copy_application_files(iso_structure)
            
            # Create boot configuration
            self._create_boot_config(iso_structure)
            
            # Create ISO image
            success = self._build_iso_image(iso_structure, output_path)
            
            if success:
                self.logger.info(f"Bootable ISO created successfully: {output_path}")
                return {
                    "success": True,
                    "output_path": str(output_path),
                    "size": os.path.getsize(output_path),
                    "type": "iso"
                }
            else:
                return {
                    "success": False,
                    "error": "Failed to build ISO image"
                }
                
        except Exception as e:
            self.logger.error(f"Error creating bootable ISO: {e}")
            return {
                "success": False,
                "error": str(e)
            }
        finally:
            # Cleanup temporary files
            self._cleanup_temp_files()
    
    def create_bootable_usb(self, usb_device: str, 
                           confirm_overwrite: bool = False) -> Dict[str, Any]:
        """
        Create a bootable USB drive for offline data wiping.
        
        Args:
            usb_device: Path to the USB device
            confirm_overwrite: Whether to confirm overwriting the USB device
            
        Returns:
            Dictionary with creation results
        """
        try:
            self.logger.info(f"Starting bootable USB creation on {usb_device}...")
            
            # Validate USB device
            if not self._validate_usb_device(usb_device):
                return {
                    "success": False,
                    "error": "Invalid USB device path"
                }
            
            # Create USB structure
            usb_structure = self._create_usb_structure()
            
            # Copy application files
            self._copy_application_files(usb_structure)
            
            # Create boot configuration
            self._create_boot_config(usb_structure)
            
            # Write to USB device
            success = self._write_to_usb(usb_structure, usb_device, confirm_overwrite)
            
            if success:
                self.logger.info(f"Bootable USB created successfully on {usb_device}")
                return {
                    "success": True,
                    "usb_device": usb_device,
                    "type": "usb"
                }
            else:
                return {
                    "success": False,
                    "error": "Failed to write to USB device"
                }
                
        except Exception as e:
            self.logger.error(f"Error creating bootable USB: {e}")
            return {
                "success": False,
                "error": str(e)
            }
        finally:
            # Cleanup temporary files
            self._cleanup_temp_files()
    
    def _create_iso_structure(self) -> Path:
        """Create the directory structure for the ISO."""
        iso_root = self.temp_dir / "iso_root"
        iso_root.mkdir(exist_ok=True)
        
        # Create standard ISO directories
        directories = [
            "boot", "boot/grub", "secure_data_wiper", "certificates", "logs"
        ]
        
        for directory in directories:
            (iso_root / directory).mkdir(parents=True, exist_ok=True)
        
        return iso_root
    
    def _create_usb_structure(self) -> Path:
        """Create the directory structure for the USB."""
        usb_root = self.temp_dir / "usb_root"
        usb_root.mkdir(exist_ok=True)
        
        # Create USB directories
        directories = [
            "boot", "boot/grub", "secure_data_wiper", "certificates", "logs"
        ]
        
        for directory in directories:
            (usb_root / directory).mkdir(parents=True, exist_ok=True)
        
        return usb_root
    
    def _copy_application_files(self, target_dir: Path):
        """Copy application files to the bootable media."""
        try:
            # Copy main application
            app_dir = target_dir / "secure_data_wiper"
            
            # Copy Python source files
            src_dir = Path(__file__).parent.parent
            if src_dir.exists():
                shutil.copytree(src_dir, app_dir / "src", dirs_exist_ok=True)
            
            # Copy main.py
            main_py = Path(__file__).parent.parent.parent / "main.py"
            if main_py.exists():
                shutil.copy2(main_py, app_dir / "main.py")
            
            # Copy requirements.txt
            requirements = Path(__file__).parent.parent.parent / "requirements.txt"
            if requirements.exists():
                shutil.copy2(requirements, app_dir / "requirements.txt")
            
            # Create startup script
            self._create_startup_script(app_dir)
            
        except Exception as e:
            self.logger.error(f"Error copying application files: {e}")
            raise
    
    def _create_boot_config(self, target_dir: Path):
        """Create boot configuration files."""
        try:
            # Create GRUB configuration
            grub_config = target_dir / "boot" / "grub" / "grub.cfg"
            
            grub_content = """
set timeout=10
set default=0

menuentry "Secure Data Wiper" {
    linux /secure_data_wiper/vmlinuz quiet
    initrd /secure_data_wiper/initrd.img
}

menuentry "Secure Data Wiper (Safe Mode)" {
    linux /secure_data_wiper/vmlinuz quiet safe_mode
    initrd /secure_data_wiper/initrd.img
}
"""
            
            with open(grub_config, 'w') as f:
                f.write(grub_content.strip())
            
            # Create systemd service file
            service_file = target_dir / "secure_data_wiper" / "secure-data-wiper.service"
            
            service_content = """
[Unit]
Description=Secure Data Wiper
After=multi-user.target

[Service]
Type=simple
ExecStart=/usr/bin/python3 /secure_data_wiper/main.py
Restart=always
User=root

[Install]
WantedBy=multi-user.target
"""
            
            with open(service_file, 'w') as f:
                f.write(service_content.strip())
            
        except Exception as e:
            self.logger.error(f"Error creating boot configuration: {e}")
            raise
    
    def _create_startup_script(self, app_dir: Path):
        """Create startup script for the bootable media."""
        startup_script = app_dir / "start.sh"
        
        script_content = """#!/bin/bash
# Secure Data Wiper Startup Script

echo "Starting Secure Data Wiper..."

# Check if running from bootable media
if [ ! -f "/secure_data_wiper/main.py" ]; then
    echo "Error: Application files not found"
    exit 1
fi

# Install Python dependencies if needed
if [ ! -f "/secure_data_wiper/.dependencies_installed" ]; then
    echo "Installing dependencies..."
    pip3 install -r /secure_data_wiper/requirements.txt
    touch /secure_data_wiper/.dependencies_installed
fi

# Start the application
cd /secure_data_wiper
python3 main.py

echo "Secure Data Wiper finished."
"""
        
        with open(startup_script, 'w') as f:
            f.write(script_content.strip())
        
        # Make script executable
        os.chmod(startup_script, 0o755)
    
    def _build_iso_image(self, iso_structure: Path, output_path: str) -> bool:
        """Build the ISO image using mkisofs or genisoimage."""
        try:
            # Try different ISO creation tools
            tools = ["mkisofs", "genisoimage", "xorriso"]
            
            for tool in tools:
                if shutil.which(tool):
                    self.logger.info(f"Using {tool} to create ISO image")
                    
                    cmd = [
                        tool,
                        "-o", str(output_path),
                        "-b", "boot/grub/stage2_eltorito",
                        "-c", "boot/grub/boot.cat",
                        "-no-emul-boot",
                        "-boot-load-size", "4",
                        "-boot-info-table",
                        "-J", "-R",
                        str(iso_structure)
                    ]
                    
                    result = subprocess.run(cmd, capture_output=True, text=True)
                    
                    if result.returncode == 0:
                        return True
                    else:
                        self.logger.warning(f"{tool} failed: {result.stderr}")
            
            self.logger.error("No working ISO creation tool found")
            return False
            
        except Exception as e:
            self.logger.error(f"Error building ISO image: {e}")
            return False
    
    def _write_to_usb(self, usb_structure: Path, usb_device: str, 
                     confirm_overwrite: bool) -> bool:
        """Write bootable files to USB device."""
        try:
            # First create an ISO image
            temp_iso = self.temp_dir / "temp.iso"
            if not self._build_iso_image(usb_structure, str(temp_iso)):
                return False
            
            # Write ISO to USB device
            if sys.platform == "win32":
                return self._write_to_usb_windows(temp_iso, usb_device, confirm_overwrite)
            else:
                return self._write_to_usb_unix(temp_iso, usb_device, confirm_overwrite)
                
        except Exception as e:
            self.logger.error(f"Error writing to USB: {e}")
            return False
    
    def _write_to_usb_windows(self, iso_path: Path, usb_device: str, 
                             confirm_overwrite: bool) -> bool:
        """Write to USB device on Windows."""
        try:
            # Use dd for Windows or similar tool
            tools = ["dd", "rufus", "win32diskimager"]
            
            for tool in tools:
                if shutil.which(tool):
                    if tool == "dd":
                        cmd = [tool, f"if={iso_path}", f"of={usb_device}", "bs=4M"]
                    else:
                        # For GUI tools, we'd need to provide instructions
                        self.logger.info(f"Please use {tool} to write {iso_path} to {usb_device}")
                        return True
                    
                    result = subprocess.run(cmd, capture_output=True, text=True)
                    return result.returncode == 0
            
            return False
            
        except Exception as e:
            self.logger.error(f"Error writing to USB on Windows: {e}")
            return False
    
    def _write_to_usb_unix(self, iso_path: Path, usb_device: str, 
                          confirm_overwrite: bool) -> bool:
        """Write to USB device on Unix-like systems."""
        try:
            # Use dd to write ISO to USB
            cmd = ["dd", f"if={iso_path}", f"of={usb_device}", "bs=4M", "status=progress"]
            
            result = subprocess.run(cmd, capture_output=True, text=True)
            return result.returncode == 0
            
        except Exception as e:
            self.logger.error(f"Error writing to USB on Unix: {e}")
            return False
    
    def _validate_usb_device(self, usb_device: str) -> bool:
        """Validate that the USB device path is valid."""
        try:
            if not os.path.exists(usb_device):
                return False
            
            # Additional validation could be added here
            # (e.g., check if it's actually a USB device)
            return True
            
        except Exception:
            return False
    
    def _get_timestamp(self) -> str:
        """Get a timestamp string for file naming."""
        from datetime import datetime
        return datetime.now().strftime("%Y%m%d_%H%M%S")
    
    def _cleanup_temp_files(self):
        """Clean up temporary files."""
        try:
            if self.temp_dir.exists():
                shutil.rmtree(self.temp_dir)
        except Exception as e:
            self.logger.warning(f"Error cleaning up temp files: {e}")
    
    def list_available_usb_devices(self) -> List[Dict[str, Any]]:
        """
        List available USB devices that can be used for bootable creation.
        
        Returns:
            List of USB device information
        """
        devices = []
        
        try:
            if sys.platform == "win32":
                devices = self._list_usb_devices_windows()
            else:
                devices = self._list_usb_devices_unix()
                
        except Exception as e:
            self.logger.error(f"Error listing USB devices: {e}")
        
        return devices
    
    def _list_usb_devices_windows(self) -> List[Dict[str, Any]]:
        """List USB devices on Windows."""
        devices = []
        
        try:
            import wmi
            c = wmi.WMI()
            
            for disk in c.Win32_DiskDrive():
                if "USB" in (disk.InterfaceType or ""):
                    devices.append({
                        "device_path": f"\\\\.\\PhysicalDrive{disk.Index}",
                        "model": disk.Model or "Unknown",
                        "size": int(disk.Size) if disk.Size else 0,
                        "interface": disk.InterfaceType or "Unknown"
                    })
                    
        except ImportError:
            self.logger.warning("WMI not available for USB device detection")
        
        return devices
    
    def _list_usb_devices_unix(self) -> List[Dict[str, Any]]:
        """List USB devices on Unix-like systems."""
        devices = []
        
        try:
            # Check /dev for USB devices
            for device_path in Path("/dev").glob("sd*"):
                if device_path.is_block_device():
                    # Check if it's a USB device
                    sys_path = Path(f"/sys/block/{device_path.name}")
                    if sys_path.exists():
                        removable_path = sys_path / "removable"
                        if removable_path.exists():
                            with open(removable_path, 'r') as f:
                                if f.read().strip() == "1":
                                    devices.append({
                                        "device_path": str(device_path),
                                        "model": "USB Device",
                                        "size": self._get_device_size(device_path),
                                        "interface": "USB"
                                    })
                                    
        except Exception as e:
            self.logger.error(f"Error listing USB devices on Unix: {e}")
        
        return devices
    
    def _get_device_size(self, device_path: Path) -> int:
        """Get device size in bytes."""
        try:
            with open(device_path, 'rb') as f:
                f.seek(0, 2)  # Seek to end
                return f.tell()
        except Exception:
            return 0
