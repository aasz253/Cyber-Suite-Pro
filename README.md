# Cyber Suite Pro v3.0

**Advanced Security Toolkit for Linux, macOS, and Windows**

[![Python](https://img.shields.io/badge/Python-3.7+-blue.svg)](https://python.org)
[![Platform](https://img.shields.io/badge/Platform-Linux%20%7C%20macOS%20%7C%20Windows-green.svg)]()
[![License](https://img.shields.io/badge/License-Educational-yellow.svg)]()

---

## Features

### Log Management
- View system logs (auth.log, syslog, system.log, Event Viewer)
- Search logs with regex patterns
- Wipe logs (attacker mode - covers tracks)
- Real-time monitoring with highlighting

### Script Analysis
- Security scan for dangerous patterns
- ShellCheck integration
- Obfuscation detection (base64, eval, encryption)
- Security scoring system (0-100)
- Full analysis report

### Safe Execution
- Isolated sandbox execution
- 30-second timeout protection
- Pre-execution analysis
- Cross-platform script support (.sh, .py, .ps1, .bat)

### Process Management
- View all running processes
- Detect suspicious processes
- Kill processes by PID
- View network connections

### Dashboard
- Animated scanning shield logo
- System information display
- Quick security audit
- Tool availability checker

---

## Installation

### Linux (Kali/Ubuntu/Debian)
```bash
git clone https://github.com/aasz253/Cyber-Suite-Pro.git
cd Cyber-Suite-Pro
sudo ./install.sh
cyber-suite
```

### macOS
```bash
git clone https://github.com/aasz253/Cyber-Suite-Pro.git
cd Cyber-Suite-Pro
python3 install.py
cyber-suite
```

### Windows
```bash
git clone https://github.com/aasz253/Cyber-Suite-Pro.git
cd Cyber-Suite-Pro
python install.py
```
Then run `cyber-suite.bat` or find it in Start Menu.

### Run Directly (Any OS)
```bash
python3 src/cyber_suite.py
```

---

## Requirements

- **Python 3.7+** (with tkinter)
- **Linux**: bash, ps, ss, lsof, find
- **macOS**: zsh, ps, lsof, find
- **Windows**: PowerShell, tasklist, netstat

### Optional Tools
| Tool | Linux | macOS | Windows |
|------|-------|-------|---------|
| ShellCheck | `sudo apt install shellcheck` | `brew install shellcheck` | N/A |
| Nmap | `sudo apt install nmap` | `brew install nmap` | Download installer |
| Nikto | `sudo apt install nikto` | `brew install nikto` | N/A |
| SQLMap | `sudo apt install sqlmap` | `brew install sqlmap` | N/A |
| Hydra | `sudo apt install hydra` | `brew install hydra` | N/A |

---

## Project Structure

```
Cyber-Suite-Pro/
├── src/
│   └── cyber_suite.py      # Main application (cross-platform)
├── assets/                 # Icons and assets
├── logs/                   # Log storage
├── sandbox/                # Sandbox execution area
├── scripts/                # User scripts
├── install.sh              # Linux installer
├── install.py              # Cross-platform installer
├── CONTRIBUTING.md         # Contribution guidelines
├── SECURITY.md             # Security policy
└── README.md               # This file
```

---

## Platform Support

| Feature | Linux | macOS | Windows |
|---------|:-----:|:-----:|:-------:|
| Log Management | Yes | Yes | Partial |
| Script Analysis | Yes | Yes | Yes |
| Safe Execution | Yes | Yes | Yes |
| Process Management | Yes | Yes | Yes |
| SUID/Permission Check | Yes | Yes | No |
| Network Scan | ss | lsof | netstat |
| Animated Logo | Yes | Yes | Yes |
| Dark Theme | Yes | Yes | Yes |

---

## Screenshots

> Add screenshots here after running the tool

---

## How It Works

### Attacker Mode (Red Team)
- Wipe logs to cover tracks
- Analyze scripts for obfuscation
- Run scripts in sandbox first
- Hide processes

### Defender Mode (Blue Team)
- Monitor logs in real-time
- Detect suspicious processes
- Security audit and SUID scan
- Score scripts for safety

---

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md) for guidelines.

---

## Security Policy

See [SECURITY.md](SECURITY.md) for responsible disclosure.

---

## Author

**Sifuna Codex (SC)** - Security Developer

- GitHub: [@aasz253](https://github.com/aasz253)

---

## License

This project is for **educational purposes only**.

Use responsibly and only on systems you own or have permission to test.

---

## Star History

If you find this useful, give it a star!
