# Secure Data Wiper

A NIST SP 800-88 compliant, cross-platform data wiping application with tamper-proof certificates for secure IT asset disposal and recycling.

## Overview

India faces a growing e-waste crisis, generating over 1.75 million tonnes annually. A key barrier to proper device recycling is the fear of data breaches. This application provides a user-friendly, tamper-proof, and auditable data wiping solution to promote safe disposal and reuse of electronic devices.

## Features

### 🔒 **Secure Data Wiping**
- **NIST SP 800-88 Compliant**: Implements Clear and Purge standards
- **Multiple Wipe Methods**: Single pass, three pass, seven pass, and random data
- **Hidden Area Detection**: Automatically detects and wipes HPA/DCO and SSD sectors
- **Cross-Platform**: Works on Windows, Linux, and Android devices

### 📋 **Tamper-Proof Certificates**
- **Digital Signatures**: Cryptographically signed certificates
- **Multiple Formats**: PDF and JSON certificate generation
- **Third-Party Verification**: Enables independent verification of wipe status
- **Audit Trail**: Comprehensive logging for compliance

### 🖥️ **User-Friendly Interface**
- **One-Click Operation**: Intuitive GUI for general public use
- **Real-Time Progress**: Live progress tracking during wipe operations
- **Device Detection**: Automatic detection of all storage devices
- **Operator Information**: Tracks who performed the wipe operation

### 🔧 **Advanced Features**
- **Offline Capability**: Bootable ISO/USB for offline use
- **Batch Operations**: Process multiple devices
- **Certificate Management**: View and verify generated certificates
- **Comprehensive Logging**: Detailed audit logs for compliance

## Installation

### Prerequisites
- Python 3.8 or higher
- Administrator/root privileges (for device access)
- Windows 10/11, Linux, or macOS

### Quick Install
```bash
# Clone the repository
git clone <repository-url>
cd secure-data-wiper

# Run the installer
python install.py
```

### Manual Installation
```bash
# Install dependencies
pip install -r requirements.txt

# Run the application
python main.py
```

### Building Executable
```bash
# Build standalone executable
python build.py
```

## Usage

### Basic Usage
1. **Launch Application**: Run `python main.py` or use the desktop shortcut
2. **Select Device**: Choose the device to wipe from the dropdown
3. **Choose Method**: Select appropriate wipe method (NIST Clear/Purge)
4. **Enter Information**: Provide operator name and organization
5. **Start Wipe**: Click "Start Wipe Operation" and confirm
6. **Generate Certificate**: Certificates are automatically generated upon completion

### Wipe Methods

| Method | NIST Standard | Passes | Description |
|--------|---------------|--------|-------------|
| Single Pass | Clear | 1 | Single pass with zeros - suitable for most cases |
| Three Pass | Purge | 3 | Three pass wipe - recommended for sensitive data |
| Seven Pass | Purge | 7 | Seven pass wipe - maximum security |
| Random Pass | Purge | 1 | Random data pass - cryptographically secure |

### Certificate Verification
```python
from src.utils.verification import CertificateVerifier

verifier = CertificateVerifier()
result = verifier.verify_certificate("path/to/certificate.json")
print(f"Certificate valid: {result['valid']}")
```

## Security Features

### Digital Signatures
- **RSA 2048-bit**: Strong cryptographic signatures
- **SHA-256 Hashing**: Secure hash verification
- **Tamper Detection**: Any modification invalidates the certificate

### Audit Logging
- **Comprehensive Logs**: All operations are logged with timestamps
- **Audit Trail**: Immutable log entries for compliance
- **Security Events**: Special logging for security-related events

### Input Validation
- **Device Validation**: Ensures only safe devices are wiped
- **Method Validation**: Validates wipe methods against standards
- **Operator Validation**: Validates operator information

## Architecture

```
src/
├── core/           # Core functionality
│   ├── config.py   # Configuration management
│   └── logger.py   # Logging system
├── gui/            # User interface
│   └── main_window.py
├── wiper/          # Data wiping engine
│   ├── device_detector.py
│   └── secure_wiper.py
├── certificates/   # Certificate generation
│   └── certificate_generator.py
└── utils/          # Utilities
    ├── verification.py
    ├── security.py
    └── bootable_creator.py
```

## Compliance

### NIST SP 800-88 Standards
- **Clear**: Single pass with zeros or ones
- **Purge**: Multiple passes with different patterns
- **Destroy**: Physical destruction (not implemented)

### Data Protection
- **GDPR Compliant**: Secure data erasure for EU compliance
- **SOX Compliant**: Audit trail for financial compliance
- **HIPAA Compliant**: Healthcare data protection standards

## Bootable Media

### Creating Bootable ISO
```python
from src.utils.bootable_creator import BootableCreator

creator = BootableCreator()
result = creator.create_bootable_iso()
```

### Creating Bootable USB
```python
creator = BootableCreator()
result = creator.create_bootable_usb("/dev/sdb")
```

## API Reference

### SecureWiper Class
```python
from src.wiper.secure_wiper import SecureWiper

wiper = SecureWiper()
result = wiper.wipe_device(
    device_path="/dev/sda",
    method="three_pass",
    verify_wipe=True
)
```

### CertificateGenerator Class
```python
from src.certificates.certificate_generator import CertificateGenerator

generator = CertificateGenerator()
certificates = generator.generate_certificate(
    device_path="/dev/sda",
    device_info=device_info,
    wipe_method="three_pass",
    wipe_result=result,
    operator_info=operator_info
)
```

## Troubleshooting

### Common Issues

**Permission Denied**
- Ensure running with administrator/root privileges
- Check device is not mounted or in use

**Device Not Detected**
- Refresh device list
- Check device connections
- Verify device is not in use by other applications

**Certificate Generation Failed**
- Check disk space availability
- Verify write permissions
- Check cryptography library installation

### Log Files
- Application logs: `~/.secure_data_wiper/logs/`
- Audit logs: `~/.secure_data_wiper/audit_logs/`
- Certificates: `~/.secure_data_wiper/certificates/`

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## License

This project is licensed under the MIT License - see the LICENSE file for details.

## Support

For support and questions:
- Create an issue on GitHub
- Check the troubleshooting section
- Review the documentation

## Disclaimer

This software is provided for educational and legitimate data sanitization purposes only. Users are responsible for ensuring compliance with applicable laws and regulations. The authors are not responsible for any misuse of this software.

## Impact

This solution addresses India's e-waste crisis by:
- Building user confidence in device recycling
- Reducing hoarding of IT assets worth ₹50,000+ crore
- Promoting safe e-waste management
- Advancing circular economy initiatives
- Providing verifiable proof of data erasure

---

**Secure Data Wiper** - Building trust in IT asset disposal through verifiable data sanitization.
