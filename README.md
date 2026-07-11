# Cyber Suite Pro

**Advanced Security Toolkit for Kali Linux**

## Features

- **Log Management** - View, Search, Wipe, Monitor system logs
- **Script Analysis** - Security Scan, ShellCheck, Obfuscation Check, Security Score
- **Safe Execution** - Sandbox mode, Time limits, Real execution
- **Process Management** - View, Kill, Detect Suspicious processes
- **Dashboard** - Quick Actions, Security Audit, SUID scanner

## Installation

```bash
git clone https://github.com/aasz253/Cyber-Suite-Pro
cd cyber-suite-pro
chmod +x install.sh
sudo ./install.sh
```

## Usage

```bash
# Launch from terminal
cyber-suite

# Or find in Kali menu: System Tools > Cyber Suite Pro
```

## Project Structure

```
cyber-suite-pro/
├── src/
│   └── cyber_suite.py    # Main application
├── assets/               # Icons and assets
├── logs/                 # Log storage
├── sandbox/              # Sandbox execution area
├── scripts/              # User scripts
├── install.sh            # Installer
└── README.md
```

## Features Overview

### Log Management
- View system logs (auth.log, syslog, kern.log, etc.)
- Search logs for patterns
- Wipe logs (attacker mode)
- Monitor logs in real-time (defender mode)

### Script Analysis
- Security scan for dangerous patterns
- ShellCheck integration
- Obfuscation detection
- Security scoring system

### Safe Execution
- Sandbox mode with isolated execution
- Time-limited execution
- Pre-execution analysis
- Real execution mode (use with caution)

### Process Management
- View all running processes
- Detect suspicious processes
- Kill processes by PID
- View network connections

### Dashboard
- System information display
- Quick security audit
- SUID file scanner
- One-click log wiping

## Author

Cyber Journey - Security Development
# Cyber-Suite-Pro
