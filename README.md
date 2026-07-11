# Cyber Suite Pro

**Advanced Security Toolkit for Linux, macOS, and Windows**

## Features

- **Log Management** - View, Search, Wipe, Monitor system logs
- **Script Analysis** - Security Scan, ShellCheck, Obfuscation Check, Security Score
- **Safe Execution** - Sandbox mode, Time limits, Real execution
- **Process Management** - View, Kill, Detect Suspicious processes
- **Dashboard** - Quick Actions, Security Audit, System Check
- **Cross-Platform** - Works on Linux, macOS, Windows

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
# Run the .bat file created
```

### Run Directly (Any OS)
```bash
python3 src/cyber_suite.py
```

## Requirements

- Python 3.7+
- tkinter (usually included with Python)

### Optional Tools
- **Linux**: shellcheck, nmap, nikto, sqlmap, hydra
- **macOS**: shellcheck, nmap (via Homebrew)
- **Windows**: python, git, nmap

## Project Structure

```
Cyber-Suite-Pro/
├── src/
│   └── cyber_suite.py    # Main application
├── assets/               # Icons
├── install.sh            # Linux installer
├── install.py            # Cross-platform installer
├── CONTRIBUTING.md       # Contribution guide
├── SECURITY.md           # Security policy
└── README.md
```

## Platform Support

| Feature | Linux | macOS | Windows |
|---------|-------|-------|---------|
| Log Management | Yes | Yes | Partial |
| Script Analysis | Yes | Yes | Yes |
| Safe Execution | Yes | Yes | Yes |
| Process Management | Yes | Yes | Yes |
| SUID Check | Yes | Yes | No |
| Network Scan | ss | lsof | netstat |

## Author

Sifuna Codex (SC) - Security Developer

## License

Educational purposes only. Use responsibly.
