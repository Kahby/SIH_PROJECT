# Quick Start Guide - Secure Data Wiper

## 🚀 Getting Started

### 1. **Installation Complete!**
All dependencies have been successfully installed. The application is ready to use.

### 2. **Running the Application**
```bash
python main.py
```
The GUI application should now be running and visible on your screen.

### 3. **Using the Application**

#### **Step 1: Select Device**
- The application will automatically detect all storage devices
- Choose the device you want to wipe from the dropdown
- Review the device information displayed

#### **Step 2: Choose Wipe Method**
- **Single Pass (NIST Clear)**: Fast, suitable for most cases
- **Three Pass (NIST Purge)**: Recommended for sensitive data
- **Seven Pass (NIST Purge)**: Maximum security
- **Random Pass (NIST Purge)**: Cryptographically secure

#### **Step 3: Enter Operator Information**
- Enter your name as the operator
- Enter your organization (optional but recommended)

#### **Step 4: Start Wipe Operation**
- Click "Start Wipe Operation"
- Confirm the operation (this cannot be undone!)
- Monitor progress in real-time

#### **Step 5: Generate Certificates**
- Certificates are automatically generated upon completion
- PDF and JSON formats available
- Tamper-proof with digital signatures

## ⚠️ Important Notes

### **Administrator Privileges Required**
- The application needs administrator privileges to access storage devices
- Right-click Command Prompt/PowerShell and select "Run as administrator"
- Then run: `python main.py`

### **Safety Warnings**
- **NEVER** wipe your system drive (usually C:)
- **ALWAYS** backup important data before wiping
- **CONFIRM** you have the correct device selected
- Wipe operations **CANNOT BE UNDONE**

### **Device Detection**
The application detected these devices on your system:
- `\\.\PhysicalDrive0` - SSD 512GB (476.94 GB)
- `C:` - System partition (158.16 GB) - **DO NOT WIPE**
- `D:` - Data partition (158.98 GB)
- `E:` - Data partition (158.98 GB)

## 🔧 Troubleshooting

### **If the GUI doesn't appear:**
1. Check if you're running as administrator
2. Look for error messages in the console
3. Try running: `python test_app.py` to verify installation

### **If device detection fails:**
1. Ensure you're running as administrator
2. Check device connections
3. Refresh the device list

### **If wipe operation fails:**
1. Ensure device is not in use
2. Check available disk space
3. Verify device is not mounted

## 📋 Features Demonstrated

✅ **Device Detection**: Found 4 storage devices
✅ **Wipe Methods**: 4 NIST SP 800-88 compliant methods
✅ **Certificate System**: RSA 2048-bit digital signatures
✅ **Security Validation**: Input validation and privilege checking
✅ **Verification**: Third-party certificate verification
✅ **Bootable Media**: ISO/USB creation capabilities

## 🎯 Next Steps

1. **Test with a USB drive**: Use a small USB drive to test the wipe functionality
2. **Generate certificates**: Complete a wipe operation to see certificate generation
3. **Explore features**: Try different wipe methods and explore the interface
4. **Build executable**: Run `python build.py` to create a standalone executable

## 📞 Support

If you encounter any issues:
1. Check the troubleshooting section above
2. Review the comprehensive README.md
3. Run `python demo.py` to see all features
4. Check the logs in `~/.secure_data_wiper/logs/`

---

**Your Secure Data Wiper is ready to help address India's e-waste crisis!** 🎉
