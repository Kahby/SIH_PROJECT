"""
Configuration management for the secure data wiping application.
"""

import os
import json
from pathlib import Path
from typing import Dict, Any, Optional
from dataclasses import dataclass, asdict

@dataclass
class WipeConfig:
    """Configuration for data wiping operations."""
    # NIST SP 800-88 compliant wipe methods
    wipe_methods: Dict[str, Dict[str, Any]] = None
    # Certificate settings
    certificate_format: str = "both"  # "pdf", "json", or "both"
    include_hash_verification: bool = True
    # Security settings
    require_admin_privileges: bool = True
    verify_wipe_completion: bool = True
    # Logging settings
    log_level: str = "INFO"
    log_to_file: bool = True
    
    def __post_init__(self):
        if self.wipe_methods is None:
            self.wipe_methods = {
                "single_pass": {
                    "name": "Single Pass (NIST Clear)",
                    "passes": 1,
                    "pattern": "0x00",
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
                    "pattern": "random",
                    "description": "Random data pass - NIST SP 800-88 Purge"
                }
            }

class Config:
    """Main configuration manager."""
    
    def __init__(self, config_file: Optional[str] = None):
        self.config_file = config_file or self._get_default_config_path()
        self.wipe_config = WipeConfig()
        self._load_config()
    
    def _get_default_config_path(self) -> str:
        """Get the default configuration file path."""
        app_data = Path.home() / ".secure_data_wiper"
        app_data.mkdir(exist_ok=True)
        return str(app_data / "config.json")
    
    def _load_config(self):
        """Load configuration from file."""
        if os.path.exists(self.config_file):
            try:
                with open(self.config_file, 'r') as f:
                    config_data = json.load(f)
                    self.wipe_config = WipeConfig(**config_data)
            except (json.JSONDecodeError, TypeError) as e:
                print(f"Warning: Could not load config file: {e}")
                self._save_config()  # Create default config
    
    def _save_config(self):
        """Save configuration to file."""
        try:
            with open(self.config_file, 'w') as f:
                json.dump(asdict(self.wipe_config), f, indent=2)
        except Exception as e:
            print(f"Warning: Could not save config file: {e}")
    
    def get_wipe_method(self, method_name: str) -> Optional[Dict[str, Any]]:
        """Get wipe method configuration by name."""
        return self.wipe_config.wipe_methods.get(method_name)
    
    def get_available_wipe_methods(self) -> Dict[str, str]:
        """Get list of available wipe methods."""
        return {name: config["name"] for name, config in self.wipe_config.wipe_methods.items()}
    
    def update_config(self, **kwargs):
        """Update configuration values."""
        for key, value in kwargs.items():
            if hasattr(self.wipe_config, key):
                setattr(self.wipe_config, key, value)
        self._save_config()
