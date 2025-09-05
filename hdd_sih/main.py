#!/usr/bin/env python3
"""
Secure Data Wiping Application
A NIST SP 800-88 compliant, cross-platform data wiping tool with tamper-proof certificates.

Author: Data Wiping Solution Team
Version: 1.0.0
License: MIT
"""

import sys
import os
import logging
from pathlib import Path
from PyQt6.QtWidgets import QApplication
from PyQt6.QtCore import Qt
from src.gui.main_window import MainWindow
from src.core.logger import setup_logging
from src.core.config import Config

def main():
    """Main application entry point."""
    # Setup logging
    setup_logging()
    logger = logging.getLogger(__name__)
    
    try:
        # Initialize configuration
        config = Config()
        
        # Create Qt application
        app = QApplication(sys.argv)
        app.setApplicationName("Secure Data Wiper")
        app.setApplicationVersion("1.0.0")
        app.setOrganizationName("Data Wiping Solutions")
        
        # Set application style
        app.setStyle('Fusion')
        
        # Create and show main window
        main_window = MainWindow()
        main_window.show()
        
        logger.info("Application started successfully")
        
        # Run application
        sys.exit(app.exec())
        
    except Exception as e:
        logger.error(f"Failed to start application: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
