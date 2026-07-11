#!/usr/bin/env python3
"""
Cyber Suite Pro - Cross-Platform Installer
Supports: Linux, macOS, Windows
"""

import os
import sys
import platform
import subprocess
import shutil

APP_NAME = "Cyber Suite Pro"
VERSION = "3.0"
SYSTEM = platform.system()


def install_linux():
    install_dir = "/opt/cyber-suite-pro"
    bin_dir = "/usr/local/bin"
    desktop_dir = "/usr/share/applications"
    script_dir = os.path.dirname(os.path.abspath(__file__))

    print(f"Installing {APP_NAME} on Linux...")

    subprocess.run(['sudo', 'mkdir', '-p', install_dir])
    subprocess.run(['sudo', 'cp', os.path.join(script_dir, 'src', 'cyber_suite.py'),
                    install_dir])

    launcher = f"""#!/bin/bash
cd {install_dir}
python3 cyber_suite.py "$@"
"""
    with open('/tmp/cyber-suite', 'w') as f:
        f.write(launcher)
    subprocess.run(['sudo', 'cp', '/tmp/cyber-suite', f'{bin_dir}/cyber-suite'])
    subprocess.run(['sudo', 'chmod', '+x', f'{bin_dir}/cyber-suite'])

    desktop = f"""[Desktop Entry]
Version=1.0
Type=Application
Name={APP_NAME}
Comment=Security Toolkit for Linux
Exec=cyber-suite
Icon=utilities-terminal
Terminal=false
Categories=Security;System;
"""
    with open('/tmp/cyber-suite.desktop', 'w') as f:
        f.write(desktop)
    subprocess.run(['sudo', 'cp', '/tmp/cyber-suite.desktop', desktop_dir])

    print("Installation complete!")
    print("Run: cyber-suite")


def install_macos():
    install_dir = os.path.expanduser("~/.cyber-suite-pro")
    bin_dir = "/usr/local/bin"
    script_dir = os.path.dirname(os.path.abspath(__file__))

    print(f"Installing {APP_NAME} on macOS...")

    os.makedirs(install_dir, exist_ok=True)
    shutil.copy2(os.path.join(script_dir, 'src', 'cyber_suite.py'), install_dir)

    launcher = f"""#!/bin/bash
cd {install_dir}
python3 cyber_suite.py "$@"
"""
    launcher_path = os.path.join(bin_dir, 'cyber-suite')
    with open('/tmp/cyber-suite', 'w') as f:
        f.write(launcher)

    try:
        subprocess.run(['sudo', 'cp', '/tmp/cyber-suite', launcher_path])
        subprocess.run(['sudo', 'chmod', '+x', launcher_path])
    except Exception:
        print(f"Manual setup: cp /tmp/cyber-suite {launcher_path}")
        print(f"Then: chmod +x {launcher_path}")

    print("Installation complete!")
    print("Run: cyber-suite")


def install_windows():
    install_dir = os.path.join(os.environ.get('APPDATA', ''), 'CyberSuitePro')
    script_dir = os.path.dirname(os.path.abspath(__file__))

    print(f"Installing {APP_NAME} on Windows...")

    os.makedirs(install_dir, exist_ok=True)
    shutil.copy2(os.path.join(script_dir, 'src', 'cyber_suite.py'), install_dir)

    bat = f"""@echo off
cd /d "{install_dir}"
python cyber_suite.py %*
"""
    bat_path = os.path.join(install_dir, 'cyber-suite.bat')
    with open(bat_path, 'w') as f:
        f.write(bat)

    print(f"Installation complete!")
    print(f"Run: {bat_path}")
    print("Or add to PATH and run: cyber-suite")


def main():
    print(f"{APP_NAME} v{VERSION} Installer")
    print(f"Detected: {SYSTEM}")
    print("-" * 40)

    if SYSTEM == "Linux":
        install_linux()
    elif SYSTEM == "Darwin":
        install_macos()
    elif SYSTEM == "Windows":
        install_windows()
    else:
        print(f"Unsupported OS: {SYSTEM}")
        print("Run directly: python3 src/cyber_suite.py")


if __name__ == "__main__":
    main()
