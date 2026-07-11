#!/bin/bash
# Cyber Suite Pro - Installer Script
# Adds Cyber Suite Pro to Kali Linux Menu

INSTALL_DIR="/opt/cyber-suite-pro"
BIN_DIR="/usr/local/bin"
DESKTOP_DIR="/usr/share/applications"
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

echo "Installing Cyber Suite Pro..."

sudo mkdir -p "$INSTALL_DIR"
sudo mkdir -p "$INSTALL_DIR"/{logs,sandbox,scripts,assets}

sudo cp "$SCRIPT_DIR/src/cyber_suite.py" "$INSTALL_DIR/"

sudo tee "$BIN_DIR/cyber-suite" > /dev/null << 'EOF'
#!/bin/bash
cd /opt/cyber-suite-pro
python3 cyber_suite.py "$@"
EOF

sudo chmod +x "$BIN_DIR/cyber-suite"

sudo tee "$DESKTOP_DIR/cyber-suite.desktop" > /dev/null << 'EOF'
[Desktop Entry]
Version=1.0
Type=Application
Name=Cyber Suite Pro
Comment=Advanced Security Toolkit
Exec=cyber-suite
Icon=utilities-terminal
Terminal=false
Categories=Security;System;
EOF

sudo chmod -R 755 "$INSTALL_DIR"

echo "Installation complete!"
echo "Launch from terminal: cyber-suite"
echo "Or find it in: Kali Linux > System Tools > Cyber Suite Pro"
