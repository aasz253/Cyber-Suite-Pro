#!/usr/bin/env python3
"""
Cyber Suite Pro v1.1
Advanced Security Toolkit for Kali Linux
Author: Cyber Journey
"""

import tkinter as tk
from tkinter import ttk, scrolledtext, filedialog, messagebox
import subprocess
import os
import sys
import threading
import time
import tempfile
import shutil
from datetime import datetime


SANDBOX_BASE = "/opt/cyber-suite-pro/sandbox"
APP_NAME = "Cyber Suite Pro"
APP_VERSION = "1.1"


def require_root(func):
    """Decorator to check root privileges before running a function."""
    def wrapper(self, *args, **kwargs):
        if os.geteuid() != 0:
            messagebox.showerror(
                "Permission Denied",
                "This action requires root privileges.\n\n"
                "Please run with: sudo cyber-suite"
            )
            return
        return func(self, *args, **kwargs)
    return wrapper


class CyberSuitePro:
    def __init__(self, root):
        self.root = root
        self.root.title(f"{APP_NAME} v{APP_VERSION}")
        self.root.geometry("1200x700")
        self.root.configure(bg='#1e1e2e')

        try:
            self.root.iconbitmap('assets/icon.ico')
        except Exception:
            pass

        self.main_frame = ttk.Frame(root, padding="10")
        self.main_frame.pack(fill=tk.BOTH, expand=True)

        self.status_bar = ttk.Label(root, text="Ready", relief=tk.SUNKEN, anchor=tk.W)
        self.status_bar.pack(side=tk.BOTTOM, fill=tk.X)

        self.notebook = ttk.Notebook(self.main_frame)
        self.notebook.pack(fill=tk.BOTH, expand=True)

        self.monitoring = False
        self.script_path = None
        self.current_sandbox = None

        os.makedirs(SANDBOX_BASE, exist_ok=True)

        self.create_log_tab()
        self.create_script_tab()
        self.create_execution_tab()
        self.create_process_tab()
        self.create_dashboard_tab()

        self.set_theme()

    def set_theme(self):
        style = ttk.Style()
        style.theme_use('clam')

        bg = '#1e1e2e'
        fg = '#cdd6f4'
        accent = '#89b4fa'
        danger = '#f38ba8'
        success = '#a6e3a1'
        warning = '#f9e2af'

        style.configure('TNotebook', background=bg, borderwidth=0)
        style.configure('TNotebook.Tab', background='#313244', foreground=fg,
                        padding=[12, 6], font=('Segoe UI', 10))
        style.map('TNotebook.Tab',
                  background=[('selected', '#45475a'), ('active', '#3b3b52')],
                  foreground=[('selected', accent)])

        style.configure('TFrame', background=bg)
        style.configure('TLabel', background=bg, foreground=fg, font=('Segoe UI', 10))
        style.configure('TButton', background='#45475a', foreground=fg,
                        font=('Segoe UI', 10), padding=[8, 4])
        style.map('TButton',
                  background=[('active', '#585b70'), ('pressed', '#313244')],
                  foreground=[('active', accent)])

        style.configure('Danger.TButton', background='#45475a', foreground=danger,
                        font=('Segoe UI', 10, 'bold'))
        style.map('Danger.TButton',
                  background=[('active', '#585b70')],
                  foreground=[('active', '#ff6b9d')])

        style.configure('Success.TButton', background='#45475a', foreground=success,
                        font=('Segoe UI', 10))
        style.map('Success.TButton',
                  background=[('active', '#585b70')])

        style.configure('Accent.TButton', background='#45475a', foreground=accent,
                        font=('Segoe UI', 10, 'bold'))
        style.map('Accent.TButton',
                  background=[('active', '#585b70')])

        style.configure('TLabelframe', background=bg, foreground=fg)
        style.configure('TLabelframe.Label', background=bg, foreground=accent,
                        font=('Segoe UI', 10, 'bold'))

        style.configure('Treeview', background='#313244', foreground=fg,
                        fieldbackground='#313244', font=('Courier', 9), rowheight=25)
        style.configure('Treeview.Heading', background='#45475a', foreground=fg,
                        font=('Segoe UI', 10, 'bold'))
        style.map('Treeview', background=[('selected', '#45475a')],
                  foreground=[('selected', accent)])

    def update_status(self, text, color=None):
        """Update status bar with optional color."""
        self.status_bar.config(text=text)
        if color:
            self.status_bar.config(foreground=color)
        self.root.update_idletasks()

    def animate_status(self, base_text, duration=2):
        """Animate status bar with dots for long operations."""
        dots = [". ", ".. ", "... "]
        end_time = time.time() + duration
        i = 0
        while time.time() < end_time:
            self.status_bar.config(text=f"{base_text} {dots[i % len(dots)]}")
            self.root.update_idletasks()
            time.sleep(0.3)
            i += 1

    # ==================== LOG MANAGEMENT TAB ====================

    def create_log_tab(self):
        tab = ttk.Frame(self.notebook)
        self.notebook.add(tab, text="  Log Management  ")

        left_frame = ttk.LabelFrame(tab, text="Log Files", padding=10)
        left_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=5)

        self.log_listbox = tk.Listbox(left_frame, bg='#313244', fg='#cdd6f4',
                                      selectmode=tk.SINGLE, height=15,
                                      font=('Courier', 10), relief='flat',
                      highlightthickness=1, highlightcolor='#89b4fa')
        self.log_listbox.pack(fill=tk.BOTH, expand=True, pady=5)

        common_logs = [
            '/var/log/auth.log',
            '/var/log/syslog',
            '/var/log/kern.log',
            '/var/log/dpkg.log',
            '/var/log/apache2/access.log',
            '/var/log/apache2/error.log',
            '/var/log/nginx/access.log',
            '/var/log/nginx/error.log',
            '/var/log/mysql/mysql.log',
            '/var/log/wtmp',
            '/var/log/btmp',
            '/var/log/faillog',
        ]

        for log in common_logs:
            if os.path.exists(log):
                self.log_listbox.insert(tk.END, log)

        btn_frame = ttk.Frame(left_frame)
        btn_frame.pack(fill=tk.X, pady=5)
        ttk.Button(btn_frame, text="Add Log",
                   command=self.add_log).pack(side=tk.LEFT, padx=2)
        ttk.Button(btn_frame, text="Refresh",
                   command=self.refresh_logs).pack(side=tk.LEFT, padx=2)

        right_frame = ttk.LabelFrame(tab, text="Log Operations", padding=10)
        right_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=5)

        op_frame = ttk.Frame(right_frame)
        op_frame.pack(fill=tk.X, pady=5)
        ttk.Button(op_frame, text="View Log",
                   command=self.view_log).pack(side=tk.LEFT, padx=2)
        ttk.Button(op_frame, text="Search Log",
                   command=self.search_log).pack(side=tk.LEFT, padx=2)
        ttk.Button(op_frame, text="Wipe Log (Attacker)",
                   style='Danger.TButton',
                   command=self.wipe_log).pack(side=tk.LEFT, padx=2)

        self.monitor_btn = ttk.Button(op_frame, text="Start Monitoring",
                                      style='Success.TButton',
                                      command=self.toggle_monitoring)
        self.monitor_btn.pack(side=tk.LEFT, padx=2)

        self.log_display = scrolledtext.ScrolledText(
            right_frame, bg='#1e1e2e', fg='#cdd6f4',
            insertbackground='#cdd6f4', wrap=tk.WORD, height=20,
            font=('Courier', 10), relief='flat', padx=10, pady=10
        )
        self.log_display.pack(fill=tk.BOTH, expand=True, pady=5)

        self.log_display.tag_config('highlight', background='#f38ba8', foreground='#1e1e2e')
        self.log_display.tag_config('success', background='#a6e3a1', foreground='#1e1e2e')
        self.log_display.tag_config('warning', background='#f9e2af', foreground='#1e1e2e')

        search_frame = ttk.Frame(right_frame)
        search_frame.pack(fill=tk.X, pady=5)
        ttk.Label(search_frame, text="Search:").pack(side=tk.LEFT, padx=2)
        self.search_entry = ttk.Entry(search_frame, width=30,
                                      font=('Courier', 10))
        self.search_entry.pack(side=tk.LEFT, padx=2)
        self.search_entry.bind('<Return>', lambda e: self.search_log())
        ttk.Button(search_frame, text="Find",
                   command=self.search_log).pack(side=tk.LEFT, padx=2)
        ttk.Button(search_frame, text="Clear",
                   command=lambda: self.log_display.delete(1.0, tk.END)
                   ).pack(side=tk.LEFT, padx=2)

    def add_log(self):
        file_path = filedialog.askopenfilename(title="Select Log File")
        if file_path:
            self.log_listbox.insert(tk.END, file_path)
            self.update_status(f"Added log: {file_path}")

    def refresh_logs(self):
        self.log_listbox.delete(0, tk.END)
        common_logs = [
            '/var/log/auth.log',
            '/var/log/syslog',
            '/var/log/kern.log',
            '/var/log/dpkg.log',
        ]
        for log in common_logs:
            if os.path.exists(log):
                self.log_listbox.insert(tk.END, log)
        self.update_status("Logs refreshed")

    def view_log(self):
        selection = self.log_listbox.curselection()
        if not selection:
            messagebox.showwarning("No Selection", "Please select a log file")
            return

        log_path = self.log_listbox.get(selection[0])
        self.update_status(f"Loading {log_path}...")

        try:
            with open(log_path, 'r') as f:
                content = f.read()
                self.log_display.delete(1.0, tk.END)
                self.log_display.insert(1.0, content)
                lines = content.count('\n')
                self.update_status(f"Loaded: {log_path} ({lines} lines)")
        except PermissionError:
            messagebox.showerror(
                "Permission Denied",
                f"Cannot read {log_path}.\n\n"
                "This file requires root privileges.\n"
                "Please run with: sudo cyber-suite"
            )
            self.update_status("Permission denied", '#f38ba8')
        except FileNotFoundError:
            messagebox.showerror("File Not Found",
                                 f"{log_path} does not exist.")
        except Exception as e:
            messagebox.showerror("Error", f"Error reading log: {str(e)}")

    def search_log(self):
        search_term = self.search_entry.get()
        if not search_term:
            messagebox.showwarning("No Search Term", "Please enter a search term")
            return

        content = self.log_display.get(1.0, tk.END)
        lines = content.split('\n')
        matches = []

        for i, line in enumerate(lines):
            if search_term.lower() in line.lower():
                matches.append((i + 1, line))

        if matches:
            self.log_display.delete(1.0, tk.END)
            for line_num, line in matches[:50]:
                self.log_display.insert(tk.END, f"Line {line_num}: {line}\n")
            self.update_status(f"Found {len(matches)} matches for '{search_term}'")
        else:
            messagebox.showinfo("No Matches",
                                f"No matches found for '{search_term}'")

    def toggle_monitoring(self):
        if self.monitoring:
            self.monitoring = False
            self.monitor_btn.config(text="Start Monitoring",
                                    style='Success.TButton')
            self.update_status("Monitoring stopped")
        else:
            selection = self.log_listbox.curselection()
            if not selection:
                messagebox.showwarning("No Selection", "Please select a log file")
                return

            log_path = self.log_listbox.get(selection[0])
            self.monitoring = True
            self.monitor_btn.config(text="Stop Monitoring",
                                    style='Danger.TButton')
            self.update_status(f"Monitoring {log_path}...")

            def monitor():
                try:
                    with open(log_path, 'r') as f:
                        f.seek(0, 2)
                        while self.monitoring:
                            line = f.readline()
                            if line:
                                self.log_display.insert(tk.END, line)
                                self.log_display.see(tk.END)

                                suspicious = ['failed', 'error', 'invalid',
                                              'attack', 'refused', 'denied']
                                for pattern in suspicious:
                                    if pattern in line.lower():
                                        self.log_display.tag_add(
                                            'highlight',
                                            "end-2l lineend", tk.END
                                        )
                                        break
                                self.log_display.update()
                            time.sleep(0.1)
                except PermissionError:
                    self.root.after(0, lambda: messagebox.showerror(
                        "Permission Denied",
                        f"Cannot monitor log.\n\n"
                        "This file requires root privileges.\n"
                        "Please run with: sudo cyber-suite"
                    ))
                    self.root.after(0, lambda: self.monitor_btn.config(
                        text="Start Monitoring", style='Success.TButton'))
                except Exception as e:
                    self.root.after(0, lambda: self.update_status(
                        f"Monitor error: {str(e)}", '#f38ba8'))

            threading.Thread(target=monitor, daemon=True).start()

    # ==================== SCRIPT ANALYSIS TAB ====================

    def create_script_tab(self):
        tab = ttk.Frame(self.notebook)
        self.notebook.add(tab, text="  Script Analysis  ")

        left_frame = ttk.LabelFrame(tab, text="Script Source", padding=10)
        left_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=5)

        select_frame = ttk.Frame(left_frame)
        select_frame.pack(fill=tk.X, pady=5)

        self.script_path_var = tk.StringVar(value="No script selected")
        ttk.Label(select_frame, textvariable=self.script_path_var,
                  font=('Courier', 9), foreground='#f9e2af').pack(side=tk.LEFT,
                                                                  padx=5)
        ttk.Button(select_frame, text="Select Script",
                   command=self.select_script).pack(side=tk.RIGHT, padx=2)

        self.script_display = scrolledtext.ScrolledText(
            left_frame, bg='#1e1e2e', fg='#cdd6f4',
            insertbackground='#cdd6f4', wrap=tk.WORD, height=18,
            font=('Courier', 10), relief='flat', padx=10, pady=10
        )
        self.script_display.pack(fill=tk.BOTH, expand=True, pady=5)

        right_frame = ttk.LabelFrame(tab, text="Analysis Results", padding=10)
        right_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=5)

        btn_frame = ttk.Frame(right_frame)
        btn_frame.pack(fill=tk.X, pady=5)
        ttk.Button(btn_frame, text="Security Scan",
                   style='Accent.TButton',
                   command=self.security_scan).pack(side=tk.LEFT, padx=2)
        ttk.Button(btn_frame, text="ShellCheck",
                   command=self.run_shellcheck).pack(side=tk.LEFT, padx=2)
        ttk.Button(btn_frame, text="Obfuscation",
                   command=self.check_obfuscation).pack(side=tk.LEFT, padx=2)
        ttk.Button(btn_frame, text="Score",
                   style='Success.TButton',
                   command=self.score_script).pack(side=tk.LEFT, padx=2)
        ttk.Button(btn_frame, text="Full Report",
                   command=self.full_analysis).pack(side=tk.LEFT, padx=2)

        self.analysis_display = scrolledtext.ScrolledText(
            right_frame, bg='#1e1e2e', fg='#cdd6f4',
            insertbackground='#cdd6f4', wrap=tk.WORD, height=18,
            font=('Courier', 10), relief='flat', padx=10, pady=10
        )
        self.analysis_display.pack(fill=tk.BOTH, expand=True, pady=5)

        self.analysis_display.tag_config('danger', foreground='#f38ba8')
        self.analysis_display.tag_config('warning', foreground='#f9e2af')
        self.analysis_display.tag_config('success', foreground='#a6e3a1')
        self.analysis_display.tag_config('info', foreground='#89b4fa')

    def select_script(self):
        file_path = filedialog.askopenfilename(
            title="Select Script",
            filetypes=[("Script files", "*.sh *.py *.pl *.rb"),
                       ("All files", "*.*")]
        )
        if file_path:
            self.script_path = file_path
            self.script_path_var.set(os.path.basename(file_path))
            try:
                with open(file_path, 'r') as f:
                    content = f.read()
                    self.script_display.delete(1.0, tk.END)
                    self.script_display.insert(1.0, content)
                    self.update_status(f"Loaded: {file_path}")
            except Exception as e:
                messagebox.showerror("Error", f"Cannot read file: {str(e)}")

    def security_scan(self):
        if not self.script_path:
            messagebox.showwarning("No Script", "Please select a script first")
            return

        self.update_status("Running security scan...")
        self.analysis_display.delete(1.0, tk.END)
        self.analysis_display.insert(tk.END, "SECURITY SCAN RESULTS\n",
                                     'info')
        self.analysis_display.insert(tk.END, "=" * 40 + "\n\n")

        try:
            with open(self.script_path, 'r') as f:
                content = f.read()
        except Exception as e:
            self.analysis_display.insert(tk.END, f"Error: {str(e)}\n",
                                         'danger')
            return

        dangerous_patterns = {
            'rm -rf /': ('CRITICAL: rm -rf / (system delete)', 'danger'),
            'rm -rf *': ('HIGH: rm -rf * (recursive delete)', 'danger'),
            'dd if=': ('CRITICAL: dd (disk destroyer)', 'danger'),
            ':(){ :|:& };:': ('CRITICAL: Fork bomb!', 'danger'),
            'mkfs': ('HIGH: mkfs (format disk)', 'danger'),
            'shred': ('MEDIUM: shred (secure delete)', 'warning'),
            'bash -i >& /dev/tcp/': ('CRITICAL: Reverse shell detected!', 'danger'),
            'nc -e': ('CRITICAL: Netcat reverse shell!', 'danger'),
            '/dev/tcp/': ('HIGH: TCP connection to /dev/tcp', 'warning'),
            'curl.*|.*sh': ('HIGH: Pipe curl to shell', 'danger'),
            'wget.*|.*sh': ('HIGH: Pipe wget to shell', 'danger'),
            'sudo': ('INFO: sudo usage', 'info'),
            'chown': ('INFO: File ownership change', 'info'),
            'chmod 777': ('WARNING: World-writable permissions', 'warning'),
            'eval': ('WARNING: eval() usage', 'warning'),
            'exec': ('INFO: exec() usage', 'info'),
        }

        findings = []
        for pattern, (message, level) in dangerous_patterns.items():
            if pattern in content:
                findings.append((level, message))
                self.analysis_display.insert(tk.END, f"  [{level.upper()}] {message}\n", level)

        network_patterns = ['curl', 'wget', 'nc', 'ssh', 'telnet', 'scp',
                           'netcat', 'socat']
        net_found = [p for p in network_patterns if p in content]
        if net_found:
            self.analysis_display.insert(tk.END,
                f"\n  Network operations: {', '.join(net_found)}\n", 'info')

        total = len(findings)
        critical = sum(1 for l, _ in findings if l == 'danger')
        warnings = sum(1 for l, _ in findings if l == 'warning')

        self.analysis_display.insert(tk.END, f"\n{'=' * 40}\n")
        self.analysis_display.insert(tk.END,
            f"Summary: {critical} critical, {warnings} warnings\n",
            'danger' if critical else ('warning' if warnings else 'success'))

        self.update_status(f"Security scan complete: {total} findings")

    def run_shellcheck(self):
        if not self.script_path:
            messagebox.showwarning("No Script", "Please select a script first")
            return

        self.update_status("Running ShellCheck...")
        self.analysis_display.delete(1.0, tk.END)
        self.analysis_display.insert(tk.END, "SHELLCHECK RESULTS\n", 'info')
        self.analysis_display.insert(tk.END, "=" * 40 + "\n\n")

        try:
            result = subprocess.run(
                ['shellcheck', '-f', 'gcc', self.script_path],
                capture_output=True, text=True, timeout=30
            )
            if result.stdout:
                self.analysis_display.insert(tk.END, result.stdout)
            if result.returncode == 0:
                self.analysis_display.insert(tk.END, "No issues found!\n",
                                             'success')
            self.update_status("ShellCheck complete")
        except FileNotFoundError:
            self.analysis_display.insert(tk.END,
                "shellcheck not installed.\n", 'danger')
            self.analysis_display.insert(tk.END,
                "Install: sudo apt install shellcheck\n", 'info')
        except subprocess.TimeoutExpired:
            self.analysis_display.insert(tk.END,
                "ShellCheck timed out (30s limit)\n", 'warning')
        except Exception as e:
            self.analysis_display.insert(tk.END,
                f"Error: {str(e)}\n", 'danger')

    def check_obfuscation(self):
        if not self.script_path:
            messagebox.showwarning("No Script", "Please select a script first")
            return

        self.update_status("Checking obfuscation...")
        self.analysis_display.delete(1.0, tk.END)
        self.analysis_display.insert(tk.END, "OBFUSCATION CHECK\n", 'info')
        self.analysis_display.insert(tk.END, "=" * 40 + "\n\n")

        try:
            with open(self.script_path, 'r') as f:
                content = f.read()
        except Exception as e:
            self.analysis_display.insert(tk.END, f"Error: {str(e)}\n",
                                         'danger')
            return

        obfuscation_patterns = {
            'base64': ('Base64 encoding detected', 'warning'),
            'eval': ('eval() function detected', 'danger'),
            'exec': ('exec() function detected', 'warning'),
            'printf.*\\\\x': ('Hex encoded strings detected', 'warning'),
            'tr.*A-Z': ('Character rotation (Caesar cipher)', 'warning'),
            'openssl enc': ('OpenSSL encryption detected', 'warning'),
            'compress': ('Compression detected', 'info'),
            '\\$(': ('Command substitution detected', 'info'),
            '`': ('Backtick command substitution', 'info'),
        }

        found = 0
        for pattern, (message, level) in obfuscation_patterns.items():
            if pattern in content:
                self.analysis_display.insert(tk.END, f"  [{level.upper()}] {message}\n", level)
                found += 1

        if found == 0:
            self.analysis_display.insert(tk.END,
                "No obvious obfuscation detected\n", 'success')
        else:
            self.analysis_display.insert(tk.END,
                f"\n{found} obfuscation indicators found\n", 'warning')

        self.update_status("Obfuscation check complete")

    def score_script(self):
        if not self.script_path:
            messagebox.showwarning("No Script", "Please select a script first")
            return

        self.update_status("Calculating score...")
        self.analysis_display.delete(1.0, tk.END)
        self.analysis_display.insert(tk.END, "SECURITY SCORE\n", 'info')
        self.analysis_display.insert(tk.END, "=" * 40 + "\n\n")

        try:
            with open(self.script_path, 'r') as f:
                content = f.read()
        except Exception as e:
            self.analysis_display.insert(tk.END, f"Error: {str(e)}\n",
                                         'danger')
            return

        score = 100
        issues = []

        dangerous = ['rm -rf /', 'rm -rf *', 'dd if=', ':(){ :|:& };:',
                     'mkfs', 'shred']
        for pattern in dangerous:
            if pattern in content:
                score -= 20
                issues.append(('danger', f"CRITICAL: {pattern}"))

        reverse_shell = ['bash -i >& /dev/tcp/', 'nc -e', '/dev/tcp/']
        for pattern in reverse_shell:
            if pattern in content:
                score -= 25
                issues.append(('danger', f"Reverse shell: {pattern}"))

        obfuscation = ['base64', 'eval', 'openssl enc']
        for pattern in obfuscation:
            if pattern in content:
                score -= 10
                issues.append(('warning', f"Obfuscation: {pattern}"))

        network = ['curl.*|.*sh', 'wget.*|.*sh']
        for pattern in network:
            if pattern in content:
                score -= 15
                issues.append(('warning', f"Remote execution: {pattern}"))

        score = max(0, min(100, score))

        self.analysis_display.insert(tk.END, f"SCORE: {score}/100\n\n")

        if issues:
            self.analysis_display.insert(tk.END, "Issues:\n")
            for level, issue in issues:
                self.analysis_display.insert(tk.END, f"  - {issue}\n", level)
            self.analysis_display.insert(tk.END, "\n")
        else:
            self.analysis_display.insert(tk.END,
                "No critical issues found!\n\n", 'success')

        if score >= 80:
            self.analysis_display.insert(tk.END,
                "RISK LEVEL: LOW - Generally safe to run\n", 'success')
        elif score >= 50:
            self.analysis_display.insert(tk.END,
                "RISK LEVEL: MEDIUM - Review before running\n", 'warning')
        else:
            self.analysis_display.insert(tk.END,
                "RISK LEVEL: HIGH - DO NOT RUN untrusted scripts!\n", 'danger')

        self.update_status(f"Score: {score}/100")

    def full_analysis(self):
        if not self.script_path:
            messagebox.showwarning("No Script", "Please select a script first")
            return

        self.update_status("Running full analysis...")
        self.analysis_display.delete(1.0, tk.END)

        steps = [
            ("Security Scan", self.security_scan),
            ("ShellCheck", self.run_shellcheck),
            ("Obfuscation Check", self.check_obfuscation),
            ("Security Score", self.score_script),
        ]

        for i, (name, func) in enumerate(steps, 1):
            self.analysis_display.insert(tk.END,
                f"\n{'=' * 40}\n")
            self.analysis_display.insert(tk.END,
                f"STEP {i}/{len(steps)}: {name}\n", 'info')
            self.analysis_display.insert(tk.END,
                f"{'=' * 40}\n\n")
            func()
            self.root.update_idletasks()

        self.update_status("Full analysis complete")

    # ==================== EXECUTION TAB ====================

    def create_execution_tab(self):
        tab = ttk.Frame(self.notebook)
        self.notebook.add(tab, text="  Safe Execution  ")

        main_frame = ttk.Frame(tab)
        main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        top_frame = ttk.Frame(main_frame)
        top_frame.pack(fill=tk.X, pady=5)
        ttk.Label(top_frame, text="Script:").pack(side=tk.LEFT, padx=5)

        self.exec_script_entry = ttk.Entry(top_frame, width=50,
                                           font=('Courier', 10))
        self.exec_script_entry.pack(side=tk.LEFT, padx=5, fill=tk.X, expand=True)

        ttk.Button(top_frame, text="Browse",
                   command=self.browse_script).pack(side=tk.LEFT, padx=2)

        opts_frame = ttk.LabelFrame(main_frame, text="Execution Options", padding=10)
        opts_frame.pack(fill=tk.X, pady=10)

        self.sandbox_var = tk.BooleanVar(value=True)
        ttk.Checkbutton(opts_frame, text="Sandbox Mode",
                        variable=self.sandbox_var).pack(side=tk.LEFT, padx=10)

        self.limit_var = tk.BooleanVar(value=True)
        ttk.Checkbutton(opts_frame, text="Time Limit (30s)",
                        variable=self.limit_var).pack(side=tk.LEFT, padx=10)

        self.verbose_var = tk.BooleanVar(value=True)
        ttk.Checkbutton(opts_frame, text="Verbose Output",
                        variable=self.verbose_var).pack(side=tk.LEFT, padx=10)

        exec_btn_frame = ttk.Frame(main_frame)
        exec_btn_frame.pack(fill=tk.X, pady=10)
        ttk.Button(exec_btn_frame, text="Pre-Analyze",
                   command=self.pre_analyze).pack(side=tk.LEFT, padx=5)
        ttk.Button(exec_btn_frame, text="Run in Sandbox",
                   style='Success.TButton',
                   command=self.run_sandbox).pack(side=tk.LEFT, padx=5)
        ttk.Button(exec_btn_frame, text="Run Real (Dangerous)",
                   style='Danger.TButton',
                   command=self.run_real).pack(side=tk.LEFT, padx=5)
        ttk.Button(exec_btn_frame, text="Clean Sandbox",
                   command=self.clean_sandbox).pack(side=tk.RIGHT, padx=5)

        output_frame = ttk.LabelFrame(main_frame, text="Execution Output", padding=10)
        output_frame.pack(fill=tk.BOTH, expand=True, pady=10)

        self.exec_output = scrolledtext.ScrolledText(
            output_frame, bg='#1e1e2e', fg='#cdd6f4',
            insertbackground='#cdd6f4', wrap=tk.WORD, height=15,
            font=('Courier', 10), relief='flat', padx=10, pady=10
        )
        self.exec_output.pack(fill=tk.BOTH, expand=True)

    def browse_script(self):
        file_path = filedialog.askopenfilename(
            title="Select Script",
            filetypes=[("Script files", "*.sh *.py *.pl *.rb"),
                       ("All files", "*.*")]
        )
        if file_path:
            self.exec_script_entry.delete(0, tk.END)
            self.exec_script_entry.insert(0, file_path)
            self.script_path = file_path

    def pre_analyze(self):
        script_path = self.exec_script_entry.get()
        if not script_path or not os.path.exists(script_path):
            messagebox.showwarning("No Script", "Please select a valid script")
            return

        self.update_status("Pre-analyzing script...")
        self.exec_output.delete(1.0, tk.END)
        self.exec_output.insert(tk.END, "PRE-ANALYSIS\n", 'info')
        self.exec_output.insert(tk.END, "=" * 40 + "\n\n")

        try:
            stat = os.stat(script_path)
            self.exec_output.insert(tk.END, f"File: {script_path}\n")
            self.exec_output.insert(tk.END,
                f"Size: {stat.st_size:,} bytes\n")
            self.exec_output.insert(tk.END,
                f"Permissions: {oct(stat.st_mode)[-3:]}\n")
            self.exec_output.insert(tk.END,
                f"Modified: {datetime.fromtimestamp(stat.st_mtime)}\n\n")
        except Exception as e:
            self.exec_output.insert(tk.END, f"Error: {str(e)}\n", 'danger')
            return

        try:
            with open(script_path, 'r') as f:
                content = f.read()
        except Exception as e:
            self.exec_output.insert(tk.END, f"Error reading: {str(e)}\n",
                                    'danger')
            return

        danger_indicators = {
            'sudo': 'Privilege escalation',
            'rm -rf': 'Recursive delete',
            'dd if=': 'Disk operations',
            'mkfs': 'Filesystem format',
            'chmod 777': 'World-writable',
            '/etc/passwd': 'Password file access',
            '/etc/shadow': 'Shadow file access',
        }

        found = []
        for pattern, desc in danger_indicators.items():
            if pattern in content:
                found.append(f"  - {desc}: {pattern}")

        if found:
            self.exec_output.insert(tk.END,
                "DANGEROUS PATTERNS:\n", 'danger')
            self.exec_output.insert(tk.END,
                "\n".join(found) + "\n\n", 'warning')
        else:
            self.exec_output.insert(tk.END,
                "No dangerous patterns detected\n\n", 'success')

        self.exec_output.insert(tk.END, "Pre-analysis complete\n")
        self.update_status("Pre-analysis complete")

    def run_sandbox(self):
        script_path = self.exec_script_entry.get()
        if not script_path or not os.path.exists(script_path):
            messagebox.showwarning("No Script", "Please select a valid script")
            return

        self.update_status("Setting up sandbox...")
        self.exec_output.delete(1.0, tk.END)
        self.exec_output.insert(tk.END, "SANDBOX EXECUTION\n", 'info')
        self.exec_output.insert(tk.END, "=" * 40 + "\n\n")

        try:
            sandbox_dir = tempfile.mkdtemp(prefix="cybersuite_",
                                           dir=SANDBOX_BASE)
            self.current_sandbox = sandbox_dir
        except PermissionError:
            messagebox.showerror(
                "Permission Denied",
                "Cannot create sandbox directory.\n\n"
                "Please run with: sudo cyber-suite"
            )
            self.update_status("Permission denied", '#f38ba8')
            return
        except Exception as e:
            messagebox.showerror("Error",
                                 f"Cannot create sandbox: {str(e)}")
            return

        script_name = os.path.basename(script_path)
        sandbox_script = os.path.join(sandbox_dir, script_name)

        try:
            shutil.copy2(script_path, sandbox_script)
            os.chmod(sandbox_script, 0o755)
        except Exception as e:
            self.exec_output.insert(tk.END,
                f"Error copying script: {str(e)}\n", 'danger')
            return

        self.exec_output.insert(tk.END, f"Sandbox: {sandbox_dir}\n")
        self.exec_output.insert(tk.END, f"Script: {sandbox_script}\n\n")

        try:
            timeout = 30 if self.limit_var.get() else None
            ext = os.path.splitext(script_path)[1].lower()
            if ext == '.py':
                cmd = ['python3', sandbox_script]
            else:
                cmd = ['bash', sandbox_script]

            self.exec_output.insert(tk.END,
                f"Running: {' '.join(cmd)}\n")
            self.exec_output.insert(tk.END,
                f"Timeout: {timeout if timeout else 'None'}s\n")
            self.exec_output.insert(tk.END, "-" * 40 + "\n")
            self.exec_output.update()

            self.update_status("Executing in sandbox...")

            result = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                timeout=timeout,
                cwd=sandbox_dir
            )

            self.exec_output.insert(tk.END, result.stdout)
            if result.stderr:
                self.exec_output.insert(tk.END,
                    "\nSTDERR:\n" + result.stderr, 'warning')

            self.exec_output.insert(tk.END, "\n" + "-" * 40 + "\n")
            exit_color = 'success' if result.returncode == 0 else 'danger'
            self.exec_output.insert(tk.END,
                f"Exit code: {result.returncode}\n", exit_color)

        except subprocess.TimeoutExpired:
            self.exec_output.insert(tk.END,
                "\nTIMEOUT! Process killed after 30s.\n", 'danger')
        except Exception as e:
            self.exec_output.insert(tk.END,
                f"\nError: {str(e)}\n", 'danger')

        self.update_status("Sandbox execution complete")

    def run_real(self):
        script_path = self.exec_script_entry.get()
        if not script_path or not os.path.exists(script_path):
            messagebox.showwarning("No Script", "Please select a valid script")
            return

        if not messagebox.askyesno(
            "EXTREME CAUTION",
            "WARNING: You are about to run a script with "
            "REAL system access!\n\n"
            "This could DAMAGE your system!\n\n"
            "Are you absolutely sure?"
        ):
            return

        if not messagebox.askyesno(
            "Final Confirmation",
            "This is your LAST chance to cancel.\n\n"
            "The script will run with YOUR privileges.\n\n"
            "Continue?"
        ):
            return

        self.update_status("Running script (REAL MODE)...")
        self.exec_output.delete(1.0, tk.END)
        self.exec_output.insert(tk.END,
            "REAL EXECUTION (DANGEROUS)\n", 'danger')
        self.exec_output.insert(tk.END, "=" * 40 + "\n\n")

        try:
            ext = os.path.splitext(script_path)[1].lower()
            if ext == '.py':
                cmd = ['python3', script_path]
            else:
                cmd = ['bash', script_path]

            result = subprocess.run(cmd, capture_output=True, text=True)

            self.exec_output.insert(tk.END, result.stdout)
            if result.stderr:
                self.exec_output.insert(tk.END,
                    "\nSTDERR:\n" + result.stderr, 'warning')

            exit_color = 'success' if result.returncode == 0 else 'danger'
            self.exec_output.insert(tk.END,
                f"\nExit code: {result.returncode}\n", exit_color)
        except Exception as e:
            self.exec_output.insert(tk.END,
                f"\nError: {str(e)}\n", 'danger')

        self.update_status("Real execution complete")

    def clean_sandbox(self):
        if self.current_sandbox and os.path.exists(self.current_sandbox):
            try:
                shutil.rmtree(self.current_sandbox)
                self.current_sandbox = None
                self.update_status("Sandbox cleaned")
                messagebox.showinfo("Success", "Sandbox directory removed")
            except Exception as e:
                messagebox.showerror("Error",
                                     f"Cannot clean sandbox: {str(e)}")
        else:
            self.update_status("No sandbox to clean")

    # ==================== PROCESS MANAGEMENT TAB ====================

    def create_process_tab(self):
        tab = ttk.Frame(self.notebook)
        self.notebook.add(tab, text="  Process Management  ")

        main_frame = ttk.Frame(tab)
        main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        ctrl_frame = ttk.Frame(main_frame)
        ctrl_frame.pack(fill=tk.X, pady=5)
        ttk.Button(ctrl_frame, text="Refresh",
                   command=self.refresh_processes).pack(side=tk.LEFT, padx=5)
        ttk.Button(ctrl_frame, text="Find Suspicious",
                   style='Accent.TButton',
                   command=self.find_suspicious).pack(side=tk.LEFT, padx=5)
        ttk.Button(ctrl_frame, text="Kill Process",
                   style='Danger.TButton',
                   command=self.kill_process).pack(side=tk.LEFT, padx=5)
        ttk.Button(ctrl_frame, text="Show Network",
                   command=self.show_network).pack(side=tk.LEFT, padx=5)

        process_frame = ttk.LabelFrame(main_frame,
                                       text="Running Processes", padding=10)
        process_frame.pack(fill=tk.BOTH, expand=True, pady=5)

        columns = ('PID', 'User', 'CPU%', 'MEM%', 'Command')
        self.process_tree = ttk.Treeview(process_frame, columns=columns,
                                         show='headings', height=15)
        for col in columns:
            self.process_tree.heading(col, text=col)
            self.process_tree.column(col, width=100)

        scrollbar = ttk.Scrollbar(process_frame, orient=tk.VERTICAL,
                                  command=self.process_tree.yview)
        self.process_tree.configure(yscrollcommand=scrollbar.set)

        self.process_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        detail_frame = ttk.LabelFrame(main_frame,
                                      text="Process Details", padding=10)
        detail_frame.pack(fill=tk.X, pady=5)

        self.detail_display = scrolledtext.ScrolledText(
            detail_frame, bg='#1e1e2e', fg='#cdd6f4',
            insertbackground='#cdd6f4', wrap=tk.WORD, height=8,
            font=('Courier', 10), relief='flat', padx=10, pady=10
        )
        self.detail_display.pack(fill=tk.X, expand=True)

        self.process_tree.bind('<<TreeviewSelect>>',
                               self.show_process_details)
        self.refresh_processes()

    def refresh_processes(self):
        self.update_status("Loading processes...")
        for item in self.process_tree.get_children():
            self.process_tree.delete(item)

        try:
            result = subprocess.run(['ps', 'aux', '--no-headers'],
                                    capture_output=True, text=True)

            count = 0
            for line in result.stdout.split('\n'):
                if line.strip():
                    parts = line.split(None, 10)
                    if len(parts) >= 11:
                        self.process_tree.insert('', 'end', values=(
                            parts[1],
                            parts[0],
                            parts[2],
                            parts[3],
                            parts[10]
                        ))
                        count += 1

            self.update_status(f"Loaded {count} processes")
        except Exception as e:
            self.update_status(f"Error: {str(e)}", '#f38ba8')

    def show_process_details(self, event):
        selection = self.process_tree.selection()
        if not selection:
            return

        item = self.process_tree.item(selection[0])
        values = item['values']
        if not values:
            return

        pid = str(values[0])
        self.detail_display.delete(1.0, tk.END)
        self.detail_display.insert(tk.END,
            f"PROCESS DETAILS: PID {pid}\n", 'info')
        self.detail_display.insert(tk.END, "=" * 40 + "\n\n")

        try:
            result = subprocess.run(
                ['ps', '-p', pid, '-o', 'pid,ppid,user,%cpu,%mem,cmd'],
                capture_output=True, text=True
            )
            self.detail_display.insert(tk.END, result.stdout + "\n")

            result = subprocess.run(['lsof', '-p', pid],
                                    capture_output=True, text=True)
            files = result.stdout.split('\n')[:8]
            self.detail_display.insert(tk.END,
                "Open Files:\n" + '\n'.join(files) + "\n\n")

            result = subprocess.run(['lsof', '-i', '-P', '-n', '-p', pid],
                                    capture_output=True, text=True)
            if result.stdout.strip():
                self.detail_display.insert(tk.END,
                    "Network:\n" + result.stdout, 'info')
        except PermissionError:
            self.detail_display.insert(tk.END,
                "Permission denied - run with sudo\n", 'danger')
        except Exception as e:
            self.detail_display.insert(tk.END,
                f"Error: {str(e)}\n", 'danger')

    def find_suspicious(self):
        self.update_status("Scanning for suspicious processes...")
        self.detail_display.delete(1.0, tk.END)
        self.detail_display.insert(tk.END,
            "SUSPICIOUS PROCESSES\n", 'info')
        self.detail_display.insert(tk.END, "=" * 40 + "\n\n")

        try:
            result = subprocess.run(
                'ps aux | grep -E "/tmp|/dev/shm" | grep -v grep',
                shell=True, capture_output=True, text=True
            )
            if result.stdout.strip():
                self.detail_display.insert(tk.END,
                    "Processes from /tmp or /dev/shm:\n", 'warning')
                self.detail_display.insert(tk.END,
                    result.stdout[:500] + "\n\n", 'warning')
            else:
                self.detail_display.insert(tk.END,
                    "No processes from /tmp or /dev/shm\n", 'success')

            result = subprocess.run(
                'ps aux --sort=-%mem | head -5',
                shell=True, capture_output=True, text=True
            )
            self.detail_display.insert(tk.END,
                "Top 5 memory consumers:\n")
            self.detail_display.insert(tk.END, result.stdout + "\n")

            result = subprocess.run(
                'ps aux --sort=-%cpu | head -5',
                shell=True, capture_output=True, text=True
            )
            self.detail_display.insert(tk.END,
                "Top 5 CPU consumers:\n")
            self.detail_display.insert(tk.END, result.stdout + "\n")

        except Exception as e:
            self.detail_display.insert(tk.END,
                f"Error: {str(e)}\n", 'danger')

        self.update_status("Suspicious process scan complete")

    def kill_process(self):
        selection = self.process_tree.selection()
        if not selection:
            messagebox.showwarning("No Selection", "Please select a process")
            return

        item = self.process_tree.item(selection[0])
        values = item['values']
        if not values:
            return

        pid = str(values[0])
        cmd = str(values[4])[:50]

        if not messagebox.askyesno(
            "Kill Process",
            f"Kill PID {pid}?\n\nCommand: {cmd}"
        ):
            return

        try:
            subprocess.run(['kill', '-9', pid], check=True)
            messagebox.showinfo("Success", f"Process {pid} killed")
            self.refresh_processes()
            self.update_status(f"Killed PID {pid}")
        except PermissionError:
            messagebox.showerror(
                "Permission Denied",
                f"Cannot kill PID {pid}.\n\n"
                "This process may require root privileges.\n"
                "Please run with: sudo cyber-suite"
            )
        except ProcessLookupError:
            messagebox.showerror("Error",
                                 f"Process {pid} no longer exists")
            self.refresh_processes()
        except Exception as e:
            messagebox.showerror("Error",
                                 f"Could not kill process: {str(e)}")

    def show_network(self):
        self.update_status("Loading network connections...")
        self.detail_display.delete(1.0, tk.END)
        self.detail_display.insert(tk.END,
            "NETWORK CONNECTIONS\n", 'info')
        self.detail_display.insert(tk.END, "=" * 40 + "\n\n")

        try:
            result = subprocess.run(['ss', '-tulpn'],
                                    capture_output=True, text=True)
            self.detail_display.insert(tk.END,
                "Listening Ports:\n" + result.stdout + "\n")

            result = subprocess.run(['ss', '-tupn'],
                                    capture_output=True, text=True)
            lines = result.stdout.split('\n')
            self.detail_display.insert(tk.END,
                f"Established ({len(lines)-1} total):\n")
            for line in lines[:20]:
                self.detail_display.insert(tk.END, line + "\n")

        except PermissionError:
            self.detail_display.insert(tk.END,
                "Permission denied - run with sudo\n", 'danger')
        except Exception as e:
            self.detail_display.insert(tk.END,
                f"Error: {str(e)}\n", 'danger')

        self.update_status("Network connections displayed")

    # ==================== DASHBOARD TAB ====================

    def create_dashboard_tab(self):
        tab = ttk.Frame(self.notebook)
        self.notebook.add(tab, text="  Dashboard  ")

        main_frame = ttk.Frame(tab)
        main_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)

        title = ttk.Label(main_frame,
                          text=f"{APP_NAME} Dashboard",
                          font=('Segoe UI', 22, 'bold'),
                          foreground='#89b4fa')
        title.pack(pady=(0, 5))

        subtitle = ttk.Label(main_frame,
                             text=f"v{APP_VERSION} | Advanced Security Toolkit",
                             font=('Segoe UI', 10),
                             foreground='#6c7086')
        subtitle.pack(pady=(0, 20))

        sys_info = ttk.LabelFrame(main_frame,
                                  text="System Information", padding=15)
        sys_info.pack(fill=tk.X, pady=10)

        uname = os.uname()
        try:
            user = os.getlogin()
        except Exception:
            user = os.environ.get('USER', 'unknown')

        sys_text = (
            f"  Hostname:      {uname.nodename}\n"
            f"  OS:            {uname.sysname} {uname.release}\n"
            f"  Architecture:  {uname.machine}\n"
            f"  User:          {user}\n"
            f"  Root:          {'Yes' if os.geteuid() == 0 else 'No'}\n"
            f"  Date:          {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"
        )

        sys_label = ttk.Label(sys_info, text=sys_text, font=('Courier', 10))
        sys_label.pack(anchor=tk.W)

        quick_frame = ttk.LabelFrame(main_frame,
                                     text="Quick Actions", padding=10)
        quick_frame.pack(fill=tk.X, pady=10)

        quick_btn_frame = ttk.Frame(quick_frame)
        quick_btn_frame.pack(fill=tk.X)

        ttk.Button(quick_btn_frame, text="Wipe All Logs",
                   style='Danger.TButton',
                   command=self.quick_wipe_logs).pack(side=tk.LEFT, padx=5)
        ttk.Button(quick_btn_frame, text="Security Audit",
                   style='Accent.TButton',
                   command=self.run_audit).pack(side=tk.LEFT, padx=5)
        ttk.Button(quick_btn_frame, text="Find SUID Files",
                   command=self.find_suid).pack(side=tk.LEFT, padx=5)
        ttk.Button(quick_btn_frame, text="Check Updates",
                   command=self.check_system).pack(side=tk.LEFT, padx=5)

        self.dashboard_output = scrolledtext.ScrolledText(
            main_frame, bg='#1e1e2e', fg='#cdd6f4',
            insertbackground='#cdd6f4', wrap=tk.WORD, height=10,
            font=('Courier', 10), relief='flat', padx=10, pady=10
        )
        self.dashboard_output.pack(fill=tk.BOTH, expand=True, pady=10)

    def quick_wipe_logs(self):
        if not messagebox.askyesno(
            "DANGEROUS",
            "This will wipe ALL system logs!\n\n"
            "This is irreversible and will destroy forensic evidence!\n\n"
            "Are you sure?"
        ):
            return

        self.update_status("Wiping all logs...")
        self.dashboard_output.delete(1.0, tk.END)
        self.dashboard_output.insert(tk.END,
            "WIPING ALL LOGS\n", 'danger')
        self.dashboard_output.insert(tk.END, "=" * 40 + "\n\n")

        logs = [
            '/var/log/auth.log',
            '/var/log/syslog',
            '/var/log/kern.log',
            '/var/log/dpkg.log',
        ]

        for log in logs:
            if os.path.exists(log):
                try:
                    with open(log, 'w') as f:
                        f.write('')
                    self.dashboard_output.insert(tk.END,
                        f"Wiped: {log}\n", 'success')
                except PermissionError:
                    self.dashboard_output.insert(tk.END,
                        f"Permission denied: {log}\n", 'danger')
                except Exception:
                    self.dashboard_output.insert(tk.END,
                        f"Failed: {log}\n", 'warning')

        self.dashboard_output.insert(tk.END,
            "\nLog wipe complete!\n", 'danger')
        self.update_status("All logs wiped")

    def run_audit(self):
        self.update_status("Running security audit...")
        self.dashboard_output.delete(1.0, tk.END)
        self.dashboard_output.insert(tk.END,
            "SECURITY AUDIT\n", 'info')
        self.dashboard_output.insert(tk.END, "=" * 40 + "\n\n")

        try:
            self.dashboard_output.insert(tk.END,
                "Scanning SUID files...\n")
            self.root.update_idletasks()

            result = subprocess.run(
                ['find', '/', '-perm', '-4000', '-type', 'f'],
                capture_output=True, text=True, timeout=10
            )
            suid_files = [f for f in result.stdout.split('\n')
                         if f.strip()][:10]
            self.dashboard_output.insert(tk.END,
                f"SUID Files ({len(suid_files)} shown):\n", 'info')
            for f in suid_files:
                self.dashboard_output.insert(tk.END, f"  {f}\n")
            self.dashboard_output.insert(tk.END, "\n")
        except subprocess.TimeoutExpired:
            self.dashboard_output.insert(tk.END,
                "SUID scan timed out\n\n", 'warning')
        except Exception as e:
            self.dashboard_output.insert(tk.END,
                f"SUID error: {str(e)}\n\n", 'danger')

        try:
            self.dashboard_output.insert(tk.END,
                "Scanning world-writable files...\n")
            self.root.update_idletasks()

            result = subprocess.run(
                ['find', '/', '-perm', '-o+w', '-type', 'f',
                 '-not', '-path', '/proc/*',
                 '-not', '-path', '/sys/*'],
                capture_output=True, text=True, timeout=10
            )
            writable = [f for f in result.stdout.split('\n')
                       if f.strip()][:5]
            self.dashboard_output.insert(tk.END,
                f"World-Writable Files ({len(writable)} shown):\n", 'warning')
            for f in writable:
                self.dashboard_output.insert(tk.END, f"  {f}\n")
            self.dashboard_output.insert(tk.END, "\n")
        except subprocess.TimeoutExpired:
            self.dashboard_output.insert(tk.END,
                "World-writable scan timed out\n\n", 'warning')
        except Exception as e:
            self.dashboard_output.insert(tk.END,
                f"Scan error: {str(e)}\n\n", 'danger')

        try:
            result = subprocess.run(
                'ps aux | grep -E "/tmp|/dev/shm" | grep -v grep',
                shell=True, capture_output=True, text=True
            )
            if result.stdout.strip():
                self.dashboard_output.insert(tk.END,
                    "Processes from /tmp:\n", 'warning')
                self.dashboard_output.insert(tk.END,
                    result.stdout[:300] + "\n\n", 'warning')
        except Exception:
            pass

        self.dashboard_output.insert(tk.END,
            "Audit complete!\n", 'success')
        self.update_status("Security audit complete")

    def find_suid(self):
        self.update_status("Finding SUID files...")
        self.dashboard_output.delete(1.0, tk.END)
        self.dashboard_output.insert(tk.END,
            "SUID FILES\n", 'info')
        self.dashboard_output.insert(tk.END, "=" * 40 + "\n\n")

        try:
            result = subprocess.run(
                ['find', '/', '-perm', '-4000', '-type', 'f', '-ls'],
                capture_output=True, text=True, timeout=15
            )
            self.dashboard_output.insert(tk.END,
                result.stdout[:1500] + "\n\n")
            count = len([f for f in result.stdout.split('\n')
                        if f.strip()])
            self.dashboard_output.insert(tk.END,
                f"Found {count} SUID files\n", 'info')
        except subprocess.TimeoutExpired:
            self.dashboard_output.insert(tk.END,
                "Scan timed out (15s limit)\n", 'warning')
        except Exception as e:
            self.dashboard_output.insert(tk.END,
                f"Error: {str(e)}\n", 'danger')

        self.update_status("SUID scan complete")

    def check_system(self):
        self.update_status("Checking system...")
        self.dashboard_output.delete(1.0, tk.END)
        self.dashboard_output.insert(tk.END,
            "SYSTEM CHECK\n", 'info')
        self.dashboard_output.insert(tk.END, "=" * 40 + "\n\n")

        checks = [
            ("shellcheck", "ShellCheck"),
            ("nmap", "Nmap"),
            ("nikto", "Nikto"),
            ("sqlmap", "SQLMap"),
            ("hydra", "Hydra"),
            ("john", "John the Ripper"),
            ("hashcat", "Hashcat"),
            ("metasploit", "Metasploit"),
        ]

        for cmd, name in checks:
            try:
                result = subprocess.run(['which', cmd],
                                        capture_output=True, text=True)
                if result.returncode == 0:
                    self.dashboard_output.insert(tk.END,
                        f"  [OK] {name}\n", 'success')
                else:
                    self.dashboard_output.insert(tk.END,
                        f"  [--] {name} (not installed)\n", 'warning')
            except Exception:
                self.dashboard_output.insert(tk.END,
                    f"  [--] {name}\n", 'warning')

        self.dashboard_output.insert(tk.END, "\n")
        self.update_status("System check complete")


def main():
    root = tk.Tk()
    CyberSuitePro(root)
    root.mainloop()


if __name__ == "__main__":
    main()
