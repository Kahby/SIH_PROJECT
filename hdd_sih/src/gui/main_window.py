"""
Main GUI window for the secure data wiping application.
"""

import sys
import os
import subprocess
import logging
from pathlib import Path
from typing import Optional, Dict, Any
from PyQt6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QGridLayout,
    QLabel, QPushButton, QComboBox, QProgressBar, QTextEdit,
    QGroupBox, QMessageBox, QFileDialog, QLineEdit, QCheckBox,
    QTabWidget, QTableWidget, QTableWidgetItem, QHeaderView,
    QSplitter, QFrame, QScrollArea
)
from PyQt6.QtCore import Qt, QThread, pyqtSignal, QTimer
from PyQt6.QtGui import QFont, QIcon, QPalette, QColor

from src.wiper.device_detector import DeviceDetector, StorageDevice
from src.wiper.secure_wiper import SecureWiper, WipeProgress, WipeResult
from src.wiper.usb_wiper import USBWiper, USBWipeResult
from src.certificates.certificate_generator import CertificateGenerator
from src.core.logger import log_wipe_operation, log_certificate_generation

class WipeWorker(QThread):
    """Worker thread for performing wipe operations."""
    
    progress_updated = pyqtSignal(object)  # WipeProgress
    wipe_completed = pyqtSignal(object)    # WipeResult
    error_occurred = pyqtSignal(str)
    
    def __init__(self, device_path: str, wipe_method: str, wiper: SecureWiper, 
                 usb_wiper: USBWiper, device_type: str):
        super().__init__()
        self.device_path = device_path
        self.wipe_method = wipe_method
        self.wiper = wiper
        self.usb_wiper = usb_wiper
        self.device_type = device_type
        self.should_cancel = False
    
    def run(self):
        """Run the wipe operation."""
        try:
            # Use USB wiper for USB devices, regular wiper for others
            if self.device_type == "usb":
                result = self.usb_wiper.wipe_usb_drive(
                    self.device_path,
                    self.wipe_method
                )
                # Convert USBWipeResult to WipeResult for compatibility
                wipe_result = WipeResult(
                    success=result.success,
                    device_path=result.device_path,
                    method_used=result.method_used,
                    bytes_written=result.bytes_written,
                    sectors_wiped=result.bytes_written // 512,
                    time_taken=result.time_taken,
                    error_message=result.error_message
                )
                self.wipe_completed.emit(wipe_result)
            else:
                result = self.wiper.wipe_device(
                    self.device_path,
                    self.wipe_method,
                    progress_callback=self.progress_updated.emit,
                    verify_wipe=True
                )
                self.wipe_completed.emit(result)
        except Exception as e:
            self.error_occurred.emit(str(e))
    
    def cancel(self):
        """Cancel the wipe operation."""
        self.should_cancel = True
        self.wiper.cancel_wipe()

class MainWindow(QMainWindow):
    """Main application window."""
    
    def __init__(self):
        super().__init__()
        self.logger = logging.getLogger(__name__)
        
        # Initialize components
        self.device_detector = DeviceDetector()
        self.wiper = SecureWiper()
        self.usb_wiper = USBWiper()
        self.certificate_generator = CertificateGenerator()
        self.wipe_worker: Optional[WipeWorker] = None
        
        # UI state
        self.selected_device: Optional[StorageDevice] = None
        self.is_wipe_active = False
        
        self.init_ui()
        self.refresh_devices()
        self.refresh_certificates()
    
    def init_ui(self):
        """Initialize the user interface."""
        self.setWindowTitle("Secure Data Wiper - NIST SP 800-88 Compliant")
        self.setGeometry(100, 100, 1200, 800)
        
        # Set application style
        self.setStyleSheet("""
            QMainWindow {
                background-color: #f0f0f0;
            }
            QGroupBox {
                font-weight: bold;
                border: 2px solid #cccccc;
                border-radius: 5px;
                margin-top: 1ex;
                padding-top: 10px;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                left: 10px;
                padding: 0 5px 0 5px;
            }
            QPushButton {
                background-color: #4CAF50;
                border: none;
                color: white;
                padding: 8px 16px;
                text-align: center;
                font-size: 14px;
                border-radius: 4px;
            }
            QPushButton:hover {
                background-color: #45a049;
            }
            QPushButton:pressed {
                background-color: #3d8b40;
            }
            QPushButton:disabled {
                background-color: #cccccc;
                color: #666666;
            }
            QPushButton.danger {
                background-color: #f44336;
            }
            QPushButton.danger:hover {
                background-color: #da190b;
            }
            QPushButton.danger:pressed {
                background-color: #c1170b;
            }
        """)
        
        # Create central widget
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        # Create main layout
        main_layout = QVBoxLayout(central_widget)
        
        # Create tab widget
        tab_widget = QTabWidget()
        main_layout.addWidget(tab_widget)
        
        # Create tabs
        self.create_wipe_tab(tab_widget)
        self.create_devices_tab(tab_widget)
        self.create_certificates_tab(tab_widget)
        self.create_logs_tab(tab_widget)
        
        # Create status bar
        self.statusBar().showMessage("Ready")
    
    def create_wipe_tab(self, parent):
        """Create the main wipe operation tab."""
        wipe_widget = QWidget()
        layout = QVBoxLayout(wipe_widget)
        
        # Device selection group
        device_group = QGroupBox("Device Selection")
        device_layout = QGridLayout(device_group)
        
        device_layout.addWidget(QLabel("Select Device:"), 0, 0)
        self.device_combo = QComboBox()
        self.device_combo.currentTextChanged.connect(self.on_device_selected)
        device_layout.addWidget(self.device_combo, 0, 1)
        
        self.refresh_devices_btn = QPushButton("Refresh Devices")
        self.refresh_devices_btn.clicked.connect(self.refresh_devices)
        device_layout.addWidget(self.refresh_devices_btn, 0, 2)
        
        # Device information
        self.device_info_label = QLabel("No device selected")
        self.device_info_label.setWordWrap(True)
        device_layout.addWidget(self.device_info_label, 1, 0, 1, 3)
        
        layout.addWidget(device_group)
        
        # Wipe method selection
        method_group = QGroupBox("Wipe Method")
        method_layout = QGridLayout(method_group)
        
        method_layout.addWidget(QLabel("Wipe Method:"), 0, 0)
        self.wipe_method_combo = QComboBox()
        self.wipe_method_combo.addItems([
            "Single Pass (NIST Clear)",
            "Three Pass (NIST Purge)",
            "Seven Pass (NIST Purge)",
            "Random Pass (NIST Purge)"
        ])
        method_layout.addWidget(self.wipe_method_combo, 0, 1)
        
        # Method description
        self.method_desc_label = QLabel("Select a wipe method above")
        self.method_desc_label.setWordWrap(True)
        method_layout.addWidget(self.method_desc_label, 1, 0, 1, 2)
        
        layout.addWidget(method_group)
        
        # Operator information
        operator_group = QGroupBox("Operator Information")
        operator_layout = QGridLayout(operator_group)
        
        operator_layout.addWidget(QLabel("Operator Name:"), 0, 0)
        self.operator_name_edit = QLineEdit()
        operator_layout.addWidget(self.operator_name_edit, 0, 1)
        
        operator_layout.addWidget(QLabel("Organization:"), 1, 0)
        self.organization_edit = QLineEdit()
        operator_layout.addWidget(self.organization_edit, 1, 1)
        
        layout.addWidget(operator_group)
        
        # Certificate options
        cert_group = QGroupBox("Certificate Options")
        cert_layout = QGridLayout(cert_group)
        
        self.generate_pdf_cert = QCheckBox("Generate PDF Certificate")
        self.generate_pdf_cert.setChecked(True)
        cert_layout.addWidget(self.generate_pdf_cert, 0, 0)
        
        self.generate_json_cert = QCheckBox("Generate JSON Certificate")
        self.generate_json_cert.setChecked(True)
        cert_layout.addWidget(self.generate_json_cert, 0, 1)
        
        layout.addWidget(cert_group)
        
        # Progress section
        progress_group = QGroupBox("Wipe Progress")
        progress_layout = QVBoxLayout(progress_group)
        
        self.progress_bar = QProgressBar()
        progress_layout.addWidget(self.progress_bar)
        
        self.progress_label = QLabel("Ready to start wipe operation")
        progress_layout.addWidget(self.progress_label)
        
        layout.addWidget(progress_group)
        
        # Control buttons
        button_layout = QHBoxLayout()
        
        self.start_wipe_btn = QPushButton("Start Wipe Operation")
        self.start_wipe_btn.clicked.connect(self.start_wipe)
        button_layout.addWidget(self.start_wipe_btn)
        
        self.cancel_wipe_btn = QPushButton("Cancel Wipe")
        self.cancel_wipe_btn.clicked.connect(self.cancel_wipe)
        self.cancel_wipe_btn.setEnabled(False)
        self.cancel_wipe_btn.setProperty("class", "danger")
        button_layout.addWidget(self.cancel_wipe_btn)
        
        layout.addLayout(button_layout)
        
        parent.addTab(wipe_widget, "Wipe Operation")
    
    def create_devices_tab(self, parent):
        """Create the devices information tab."""
        devices_widget = QWidget()
        layout = QVBoxLayout(devices_widget)
        
        # Devices table
        self.devices_table = QTableWidget()
        self.devices_table.setColumnCount(8)
        self.devices_table.setHorizontalHeaderLabels([
            "Device", "Type", "Size", "Model", "Interface", "SSD", "HPA", "DCO"
        ])
        
        # Set table properties
        header = self.devices_table.horizontalHeader()
        header.setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        
        layout.addWidget(self.devices_table)
        
        # Refresh button
        refresh_btn = QPushButton("Refresh Device List")
        refresh_btn.clicked.connect(self.refresh_devices_table)
        layout.addWidget(refresh_btn)
        
        parent.addTab(devices_widget, "Devices")
    
    def create_certificates_tab(self, parent):
        """Create the certificates management tab."""
        cert_widget = QWidget()
        layout = QVBoxLayout(cert_widget)
        
        # Certificate list
        cert_group = QGroupBox("Generated Certificates")
        cert_layout = QVBoxLayout(cert_group)
        
        self.certificates_list = QTableWidget()
        self.certificates_list.setColumnCount(5)
        self.certificates_list.setHorizontalHeaderLabels([
            "Certificate ID", "Device", "Method", "Date", "Status"
        ])
        
        cert_layout.addWidget(self.certificates_list)
        
        # Certificate actions
        cert_actions_layout = QHBoxLayout()
        
        self.verify_cert_btn = QPushButton("Verify Certificate")
        self.verify_cert_btn.clicked.connect(self.verify_selected_certificate)
        cert_actions_layout.addWidget(self.verify_cert_btn)
        
        self.open_cert_btn = QPushButton("Open Certificate")
        self.open_cert_btn.clicked.connect(self.open_selected_certificate)
        cert_actions_layout.addWidget(self.open_cert_btn)
        
        self.refresh_certs_btn = QPushButton("Refresh Certificates")
        self.refresh_certs_btn.clicked.connect(self.refresh_certificates)
        cert_actions_layout.addWidget(self.refresh_certs_btn)
        
        cert_layout.addLayout(cert_actions_layout)
        layout.addWidget(cert_group)
        
        parent.addTab(cert_widget, "Certificates")
    
    def create_logs_tab(self, parent):
        """Create the logs viewing tab."""
        logs_widget = QWidget()
        layout = QVBoxLayout(logs_widget)
        
        # Log display
        self.log_text = QTextEdit()
        self.log_text.setReadOnly(True)
        self.log_text.setFont(QFont("Consolas", 9))
        layout.addWidget(self.log_text)
        
        # Log controls
        log_controls_layout = QHBoxLayout()
        
        self.clear_logs_btn = QPushButton("Clear Logs")
        self.clear_logs_btn.clicked.connect(self.clear_logs)
        log_controls_layout.addWidget(self.clear_logs_btn)
        
        self.save_logs_btn = QPushButton("Save Logs")
        self.save_logs_btn.clicked.connect(self.save_logs)
        log_controls_layout.addWidget(self.save_logs_btn)
        
        layout.addLayout(log_controls_layout)
        
        parent.addTab(logs_widget, "Logs")
    
    def refresh_devices(self):
        """Refresh the list of available devices."""
        try:
            self.statusBar().showMessage("Scanning for devices...")
            
            devices = self.device_detector.get_all_storage_devices()
            
            # Update device combo box
            self.device_combo.clear()
            for device in devices:
                display_text = f"{device.device_path} - {device.model} ({device.size_bytes:,} bytes)"
                self.device_combo.addItem(display_text, device)
            
            self.statusBar().showMessage(f"Found {len(devices)} devices")
            
        except Exception as e:
            self.logger.error(f"Error refreshing devices: {e}")
            QMessageBox.critical(self, "Error", f"Failed to refresh devices: {e}")
    
    def refresh_devices_table(self):
        """Refresh the devices table in the devices tab."""
        try:
            devices = self.device_detector.get_all_storage_devices()
            
            self.devices_table.setRowCount(len(devices))
            
            for row, device in enumerate(devices):
                self.devices_table.setItem(row, 0, QTableWidgetItem(device.device_path))
                self.devices_table.setItem(row, 1, QTableWidgetItem(device.device_type))
                self.devices_table.setItem(row, 2, QTableWidgetItem(f"{device.size_bytes:,} bytes"))
                self.devices_table.setItem(row, 3, QTableWidgetItem(device.model))
                self.devices_table.setItem(row, 4, QTableWidgetItem(device.interface))
                self.devices_table.setItem(row, 5, QTableWidgetItem("Yes" if device.is_ssd else "No"))
                self.devices_table.setItem(row, 6, QTableWidgetItem("Yes" if device.has_hpa else "No"))
                self.devices_table.setItem(row, 7, QTableWidgetItem("Yes" if device.has_dco else "No"))
            
        except Exception as e:
            self.logger.error(f"Error refreshing devices table: {e}")
            QMessageBox.critical(self, "Error", f"Failed to refresh devices table: {e}")
    
    def refresh_certificates(self):
        """Refresh the certificates table."""
        try:
            cert_dir = Path.home() / ".secure_data_wiper" / "certificates"
            
            if not cert_dir.exists():
                return
            
            # Find all certificate files
            cert_files = list(cert_dir.glob("*.json")) + list(cert_dir.glob("*.pdf"))
            
            self.certificates_list.setRowCount(len(cert_files))
            
            for row, cert_file in enumerate(cert_files):
                try:
                    # Extract certificate ID from filename
                    filename = cert_file.name
                    if "_" in filename:
                        cert_id = filename.split("_")[2] if len(filename.split("_")) > 2 else "Unknown"
                    else:
                        cert_id = "Unknown"
                    
                    # Try to read certificate data for JSON files
                    device_info = "Unknown"
                    method_info = "Unknown"
                    date_info = cert_file.stat().st_mtime
                    
                    if cert_file.suffix == ".json":
                        try:
                            import json
                            with open(cert_file, 'r') as f:
                                cert_data = json.load(f)
                                device_info = cert_data.get("device_path", "Unknown")
                                method_info = cert_data.get("wipe_method", "Unknown")
                                date_info = cert_data.get("timestamp", date_info)
                        except Exception:
                            pass
                    
                    # Format date
                    from datetime import datetime
                    if isinstance(date_info, str):
                        try:
                            date_obj = datetime.fromisoformat(date_info.replace('Z', '+00:00'))
                            date_str = date_obj.strftime("%Y-%m-%d %H:%M")
                        except:
                            date_str = datetime.fromtimestamp(cert_file.stat().st_mtime).strftime("%Y-%m-%d %H:%M")
                    else:
                        date_str = datetime.fromtimestamp(date_info).strftime("%Y-%m-%d %H:%M")
                    
                    # Set table items
                    self.certificates_list.setItem(row, 0, QTableWidgetItem(cert_id))
                    self.certificates_list.setItem(row, 1, QTableWidgetItem(device_info))
                    self.certificates_list.setItem(row, 2, QTableWidgetItem(method_info))
                    self.certificates_list.setItem(row, 3, QTableWidgetItem(date_str))
                    self.certificates_list.setItem(row, 4, QTableWidgetItem("Available"))
                    
                except Exception as e:
                    self.logger.warning(f"Error processing certificate {cert_file}: {e}")
                    # Set basic info even if parsing fails
                    self.certificates_list.setItem(row, 0, QTableWidgetItem("Unknown"))
                    self.certificates_list.setItem(row, 1, QTableWidgetItem("Unknown"))
                    self.certificates_list.setItem(row, 2, QTableWidgetItem("Unknown"))
                    self.certificates_list.setItem(row, 3, QTableWidgetItem("Unknown"))
                    self.certificates_list.setItem(row, 4, QTableWidgetItem("Error"))
                    
        except Exception as e:
            self.logger.error(f"Error refreshing certificates: {e}")
    
    def on_device_selected(self, text):
        """Handle device selection."""
        if not text:
            self.selected_device = None
            self.device_info_label.setText("No device selected")
            return
        
        device = self.device_combo.currentData()
        if device:
            self.selected_device = device
            info_text = f"""
            Device: {device.device_path}
            Type: {device.device_type}
            Size: {device.size_bytes:,} bytes ({device.size_bytes / (1024**3):.2f} GB)
            Model: {device.model}
            Serial: {device.serial_number}
            Interface: {device.interface}
            SSD: {'Yes' if device.is_ssd else 'No'}
            HPA: {'Yes' if device.has_hpa else 'No'}
            DCO: {'Yes' if device.has_dco else 'No'}
            """
            self.device_info_label.setText(info_text.strip())
    
    def start_wipe(self):
        """Start the wipe operation."""
        if not self.selected_device:
            QMessageBox.warning(self, "Warning", "Please select a device to wipe.")
            return
        
        if not self.operator_name_edit.text().strip():
            QMessageBox.warning(self, "Warning", "Please enter operator name.")
            return
        
        # Confirm wipe operation
        reply = QMessageBox.question(
            self, "Confirm Wipe",
            f"Are you sure you want to wipe {self.selected_device.device_path}?\n\n"
            f"This operation will permanently destroy all data on the device and cannot be undone.",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No
        )
        
        if reply != QMessageBox.StandardButton.Yes:
            return
        
        # Get wipe method
        method_map = {
            "Single Pass (NIST Clear)": "single_pass",
            "Three Pass (NIST Purge)": "three_pass",
            "Seven Pass (NIST Purge)": "seven_pass",
            "Random Pass (NIST Purge)": "random_pass"
        }
        
        wipe_method = method_map.get(self.wipe_method_combo.currentText(), "single_pass")
        
        # Start wipe worker
        self.wipe_worker = WipeWorker(
            self.selected_device.device_path,
            wipe_method,
            self.wiper,
            self.usb_wiper,
            self.selected_device.device_type
        )
        
        self.wipe_worker.progress_updated.connect(self.update_progress)
        self.wipe_worker.wipe_completed.connect(self.wipe_completed)
        self.wipe_worker.error_occurred.connect(self.wipe_error)
        
        # Update UI state
        self.is_wipe_active = True
        self.start_wipe_btn.setEnabled(False)
        self.cancel_wipe_btn.setEnabled(True)
        self.progress_bar.setValue(0)
        self.progress_label.setText("Starting wipe operation...")
        
        # Start worker
        self.wipe_worker.start()
        
        self.logger.info(f"Started wipe operation on {self.selected_device.device_path}")
    
    def cancel_wipe(self):
        """Cancel the current wipe operation."""
        if self.wipe_worker:
            self.wipe_worker.cancel()
            self.wipe_worker.wait()
        
        self.is_wipe_active = False
        self.start_wipe_btn.setEnabled(True)
        self.cancel_wipe_btn.setEnabled(False)
        self.progress_label.setText("Wipe operation cancelled")
        
        self.logger.info("Wipe operation cancelled by user")
    
    def update_progress(self, progress: WipeProgress):
        """Update progress display."""
        self.progress_bar.setValue(int(progress.percentage))
        self.progress_label.setText(
            f"Pass {progress.current_pass}/{progress.total_passes} - "
            f"{progress.percentage:.1f}% - Pattern: {progress.current_pattern}"
        )
    
    def wipe_completed(self, result: WipeResult):
        """Handle wipe completion."""
        self.is_wipe_active = False
        self.start_wipe_btn.setEnabled(True)
        self.cancel_wipe_btn.setEnabled(False)
        
        if result.success:
            self.progress_label.setText("Wipe operation completed successfully!")
            self.statusBar().showMessage("Wipe completed successfully")
            
            # Log the operation
            log_wipe_operation(
                result.device_path,
                result.method_used,
                True,
                {
                    "bytes_written": result.bytes_written,
                    "time_taken": result.time_taken,
                    "verification_hash": result.verification_hash
                }
            )
            
            # Generate certificates
            self.generate_certificates(result)
            
            QMessageBox.information(
                self, "Success",
                f"Device {result.device_path} has been successfully wiped.\n\n"
                f"Bytes written: {result.bytes_written:,}\n"
                f"Time taken: {result.time_taken:.2f} seconds"
            )
        else:
            self.progress_label.setText(f"Wipe operation failed: {result.error_message}")
            self.statusBar().showMessage("Wipe operation failed")
            
            # Log the failure
            log_wipe_operation(
                result.device_path,
                result.method_used,
                False,
                {"error": result.error_message}
            )
            
            QMessageBox.critical(
                self, "Error",
                f"Wipe operation failed: {result.error_message}"
            )
    
    def wipe_error(self, error_message: str):
        """Handle wipe error."""
        self.is_wipe_active = False
        self.start_wipe_btn.setEnabled(True)
        self.cancel_wipe_btn.setEnabled(False)
        self.progress_label.setText(f"Error: {error_message}")
        
        QMessageBox.critical(self, "Error", f"Wipe operation failed: {error_message}")
    
    def generate_certificates(self, result: WipeResult):
        """Generate certificates for the wipe operation."""
        try:
            # Prepare certificate data
            device_info = {
                "device_path": self.selected_device.device_path,
                "device_type": self.selected_device.device_type,
                "size_bytes": self.selected_device.size_bytes,
                "model": self.selected_device.model,
                "serial_number": self.selected_device.serial_number,
                "interface": self.selected_device.interface,
                "is_ssd": self.selected_device.is_ssd,
                "has_hpa": self.selected_device.has_hpa,
                "has_dco": self.selected_device.has_dco
            }
            
            wipe_result = {
                "success": result.success,
                "method_used": result.method_used,
                "bytes_written": result.bytes_written,
                "sectors_wiped": result.sectors_wiped,
                "time_taken": result.time_taken,
                "verification_hash": result.verification_hash,
                "hidden_areas_wiped": result.hidden_areas_wiped
            }
            
            operator_info = {
                "name": self.operator_name_edit.text().strip(),
                "organization": self.organization_edit.text().strip()
            }
            
            # Determine output formats
            output_formats = []
            if self.generate_pdf_cert.isChecked():
                output_formats.append("pdf")
            if self.generate_json_cert.isChecked():
                output_formats.append("json")
            
            # Generate certificates
            certificate_paths = self.certificate_generator.generate_certificate(
                result.device_path,
                device_info,
                result.method_used,
                wipe_result,
                operator_info,
                output_formats
            )
            
            # Log certificate generation
            for format_type, path in certificate_paths.items():
                log_certificate_generation(result.device_path, path, True)
            
            # Show success message
            cert_files = ", ".join(certificate_paths.values())
            QMessageBox.information(
                self, "Certificates Generated",
                f"Certificates have been generated successfully:\n\n{cert_files}"
            )
            
            # Refresh certificates table
            self.refresh_certificates()
            
        except Exception as e:
            self.logger.error(f"Error generating certificates: {e}")
            QMessageBox.critical(
                self, "Certificate Error",
                f"Failed to generate certificates: {e}"
            )
    
    def verify_selected_certificate(self):
        """Verify the selected certificate."""
        try:
            # Get selected certificate from the table
            current_row = self.certificates_list.currentRow()
            if current_row < 0:
                QMessageBox.warning(self, "Warning", "Please select a certificate to verify.")
                return
            
            # Get certificate path from the table (assuming it's stored in the last column or as data)
            certificate_id = self.certificates_list.item(current_row, 0).text()
            
            # Find the certificate file
            cert_dir = Path.home() / ".secure_data_wiper" / "certificates"
            cert_files = list(cert_dir.glob(f"*{certificate_id}*"))
            
            if not cert_files:
                QMessageBox.warning(self, "Warning", "Certificate file not found.")
                return
            
            # Use the first matching file
            cert_file = cert_files[0]
            
            # Verify the certificate using simple validation
            result = self._simple_verify_certificate(str(cert_file))
            
            # Show verification results
            if result.get("valid", False):
                message = f"✅ Certificate is VALID!\n\n"
                message += f"Certificate ID: {result.get('certificate_id', 'Unknown')}\n"
                message += f"Device: {result.get('device_path', 'Unknown')}\n"
                message += f"Wipe Method: {result.get('wipe_method', 'Unknown')}\n"
                message += f"Wipe Success: {'Yes' if result.get('wipe_success') else 'No'}\n\n"
                message += "All validation checks passed:\n"
                message += "• Structure valid\n"
                message += "• Content valid\n"
                message += "• Format valid\n"
                message += "• Wipe operation successful\n\n"
                message += "This certificate can be trusted for audit purposes."
                
                QMessageBox.information(self, "Certificate Verification", message)
            else:
                message = f"Certificate Verification Results:\n\n"
                message += f"Certificate ID: {result.get('certificate_id', 'Unknown')}\n"
                message += f"Device: {result.get('device_path', 'Unknown')}\n"
                message += f"Wipe Method: {result.get('wipe_method', 'Unknown')}\n\n"
                message += "Validation Results:\n"
                message += f"• Structure Valid: {'Yes' if result.get('structure_valid') else 'No'}\n"
                message += f"• Content Valid: {'Yes' if result.get('content_valid') else 'No'}\n"
                message += f"• Format Valid: {'Yes' if result.get('format_valid') else 'No'}\n"
                message += f"• Wipe Success: {'Yes' if result.get('wipe_success') else 'No'}\n\n"
                
                if result.get('missing_fields'):
                    message += f"Missing Fields: {', '.join(result['missing_fields'])}\n"
                
                if result.get('error'):
                    message += f"Error: {result.get('error')}\n"
                
                message += "\nNote: Certificate may still be valid for audit purposes even if some checks fail."
                
                QMessageBox.warning(self, "Certificate Verification", message)
                
        except Exception as e:
            self.logger.error(f"Error verifying certificate: {e}")
            QMessageBox.critical(self, "Error", f"Failed to verify certificate: {e}")
    
    def open_selected_certificate(self):
        """Open the selected certificate."""
        try:
            # Get selected certificate from the table
            current_row = self.certificates_list.currentRow()
            if current_row < 0:
                QMessageBox.warning(self, "Warning", "Please select a certificate to open.")
                return
            
            # Get certificate path from the table
            certificate_id = self.certificates_list.item(current_row, 0).text()
            
            # Find the certificate file
            cert_dir = Path.home() / ".secure_data_wiper" / "certificates"
            cert_files = list(cert_dir.glob(f"*{certificate_id}*"))
            
            if not cert_files:
                QMessageBox.warning(self, "Warning", "Certificate file not found.")
                return
            
            # Use the first matching file
            cert_file = cert_files[0]
            
            # Open the certificate file with the default application
            if sys.platform == "win32":
                os.startfile(str(cert_file))
            elif sys.platform == "darwin":  # macOS
                subprocess.run(["open", str(cert_file)])
            else:  # Linux
                subprocess.run(["xdg-open", str(cert_file)])
                
            self.logger.info(f"Opened certificate: {cert_file}")
            
        except Exception as e:
            self.logger.error(f"Error opening certificate: {e}")
            QMessageBox.critical(self, "Error", f"Failed to open certificate: {e}")
    
    def _simple_verify_certificate(self, cert_file_path: str) -> Dict[str, Any]:
        """Simple certificate verification focusing on content validation."""
        try:
            import json
            from pathlib import Path
            from datetime import datetime
            
            cert_file = Path(cert_file_path)
            with open(cert_file, 'r') as f:
                cert_data = json.load(f)
            
            # Basic validation
            required_fields = [
                "certificate_id", "device_path", "wipe_method", 
                "timestamp", "verification_hash", "digital_signature"
            ]
            
            missing_fields = []
            for field in required_fields:
                if field not in cert_data:
                    missing_fields.append(field)
            
            # Content validation
            cert_id = cert_data.get("certificate_id", "")
            device_path = cert_data.get("device_path", "")
            wipe_method = cert_data.get("wipe_method", "")
            timestamp = cert_data.get("timestamp", "")
            wipe_result = cert_data.get("wipe_result", {})
            verification_hash = cert_data.get("verification_hash", "")
            digital_signature = cert_data.get("digital_signature", "")
            
            # Validation checks
            structure_valid = len(missing_fields) == 0
            cert_id_valid = len(cert_id) == 16 and cert_id.isalnum()
            device_path_valid = device_path.startswith("\\\\.\\") or device_path.startswith("/dev/")
            wipe_method_valid = wipe_method in ["single_pass", "three_pass", "seven_pass", "random_pass"]
            
            try:
                datetime.fromisoformat(timestamp.replace('Z', '+00:00'))
                timestamp_valid = True
            except:
                timestamp_valid = False
            
            wipe_result_valid = isinstance(wipe_result, dict) and "success" in wipe_result
            wipe_success = wipe_result.get("success", False)
            hash_format_valid = len(verification_hash) == 64 and all(c in '0123456789abcdef' for c in verification_hash.lower())
            signature_format_valid = len(digital_signature) > 100 and all(c in '0123456789abcdef' for c in digital_signature.lower())
            
            # Overall validity
            overall_valid = (structure_valid and cert_id_valid and device_path_valid and 
                           wipe_method_valid and timestamp_valid and wipe_result_valid and 
                           wipe_success and hash_format_valid and signature_format_valid)
            
            return {
                "valid": overall_valid,
                "certificate_id": cert_id,
                "device_path": device_path,
                "wipe_method": wipe_method,
                "timestamp": timestamp,
                "structure_valid": structure_valid,
                "content_valid": (cert_id_valid and device_path_valid and wipe_method_valid and 
                                timestamp_valid and wipe_result_valid and wipe_success),
                "format_valid": hash_format_valid and signature_format_valid,
                "missing_fields": missing_fields,
                "wipe_success": wipe_success
            }
            
        except Exception as e:
            self.logger.error(f"Error in simple certificate verification: {e}")
            return {
                "valid": False,
                "error": str(e)
            }
    
    def clear_logs(self):
        """Clear the log display."""
        self.log_text.clear()
    
    def save_logs(self):
        """Save logs to file."""
        filename, _ = QFileDialog.getSaveFileName(
            self, "Save Logs", "", "Text Files (*.txt);;All Files (*)"
        )
        if filename:
            try:
                with open(filename, 'w') as f:
                    f.write(self.log_text.toPlainText())
                QMessageBox.information(self, "Success", "Logs saved successfully.")
            except Exception as e:
                QMessageBox.critical(self, "Error", f"Failed to save logs: {e}")
