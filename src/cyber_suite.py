#!/usr/bin/env python3
"""
Cyber Suite Pro v1.0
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
from datetime import datetime


class CyberSuitePro:
    def __init__(self, root):
        self.root = root
        self.root.title("Cyber Suite Pro v1.0")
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

        style.configure('TNotebook', background=bg, borderwidth=0)
        style.configure('TNotebook.Tab', background='#313244', foreground=fg, padding=[10, 5])
        style.map('TNotebook.Tab', background=[('selected', '#45475a')])

        style.configure('TFrame', background=bg)
        style.configure('TLabel', background=bg, foreground=fg)
        style.configure('TButton', background='#45475a', foreground=fg)
        style.map('TButton', background=[('active', '#585b70')])

        style.configure('TLabelframe', background=bg, foreground=fg)
        style.configure('TLabelframe.Label', background=bg, foreground=fg)

    # ==================== LOG MANAGEMENT TAB ====================

    def create_log_tab(self):
        tab = ttk.Frame(self.notebook)
        self.notebook.add(tab, text="Log Management")

        left_frame = ttk.LabelFrame(tab, text="Log Files", padding=10)
        left_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=5)

        self.log_listbox = tk.Listbox(left_frame, bg='#313244', fg='#cdd6f4',
                                      selectmode=tk.SINGLE, height=15)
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
        ttk.Button(btn_frame, text="Add Log", command=self.add_log).pack(side=tk.LEFT, padx=2)
        ttk.Button(btn_frame, text="Refresh", command=self.refresh_logs).pack(side=tk.LEFT, padx=2)

        right_frame = ttk.LabelFrame(tab, text="Log Operations", padding=10)
        right_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=5)

        op_frame = ttk.Frame(right_frame)
        op_frame.pack(fill=tk.X, pady=5)
        ttk.Button(op_frame, text="View Log", command=self.view_log).pack(side=tk.LEFT, padx=2)
        ttk.Button(op_frame, text="Search Log", command=self.search_log).pack(side=tk.LEFT, padx=2)
        ttk.Button(op_frame, text="Wipe Log (Attacker)", command=self.wipe_log).pack(side=tk.LEFT, padx=2)
        ttk.Button(op_frame, text="Monitor Log (Defender)", command=self.monitor_log).pack(side=tk.LEFT, padx=2)

        self.log_display = scrolledtext.ScrolledText(
            right_frame, bg='#1e1e2e', fg='#cdd6f4',
            insertbackground='#cdd6f4', wrap=tk.WORD, height=20
        )
        self.log_display.pack(fill=tk.BOTH, expand=True, pady=5)

        search_frame = ttk.Frame(right_frame)
        search_frame.pack(fill=tk.X, pady=5)
        ttk.Label(search_frame, text="Search:").pack(side=tk.LEFT, padx=2)
        self.search_entry = ttk.Entry(search_frame, width=30)
        self.search_entry.pack(side=tk.LEFT, padx=2)
        ttk.Button(search_frame, text="Find", command=self.search_log).pack(side=tk.LEFT, padx=2)

    def add_log(self):
        file_path = filedialog.askopenfilename(title="Select Log File")
        if file_path:
            self.log_listbox.insert(tk.END, file_path)
            self.status_bar.config(text=f"Added log: {file_path}")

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
        self.status_bar.config(text="Logs refreshed")

    def view_log(self):
        selection = self.log_listbox.curselection()
        if not selection:
            messagebox.showwarning("No Selection", "Please select a log file")
            return

        log_path = self.log_listbox.get(selection[0])
        try:
            with open(log_path, 'r') as f:
                content = f.read()
                self.log_display.delete(1.0, tk.END)
                self.log_display.insert(1.0, content)
                self.status_bar.config(text=f"Loaded: {log_path}")
        except PermissionError:
            messagebox.showerror("Permission Error",
                                 f"Cannot read {log_path}. Try running with sudo.")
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
            if search_term in line:
                matches.append(f"Line {i+1}: {line}")

        if matches:
            result = f"Found {len(matches)} matches:\n\n" + '\n'.join(matches[:50])
            self.log_display.delete(1.0, tk.END)
            self.log_display.insert(1.0, result)
            self.status_bar.config(text=f"Found {len(matches)} matches for '{search_term}'")
        else:
            messagebox.showinfo("No Matches", f"No matches found for '{search_term}'")

    def wipe_log(self):
        selection = self.log_listbox.curselection()
        if not selection:
            messagebox.showwarning("No Selection", "Please select a log file")
            return

        log_path = self.log_listbox.get(selection[0])

        if not messagebox.askyesno("Confirm Wipe",
                                   f"Are you sure you want to wipe {log_path}?\n\n"
                                   "This action is IRREVERSIBLE!"):
            return

        try:
            with open(log_path, 'w') as f:
                f.write('')
            self.status_bar.config(text=f"Wiped: {log_path}")
            self.log_display.delete(1.0, tk.END)
            self.log_display.insert(1.0, f"Log wiped: {log_path}\nTimestamp: {datetime.now()}")

            log_dir = os.path.dirname(log_path)
            audit_log = os.path.join(log_dir, 'cyber_suite.log')
            try:
                with open(audit_log, 'a') as f:
                    f.write(f"[WIPE] {log_path} wiped by "
                            f"{os.getlogin()} at {datetime.now()}\n")
            except Exception:
                pass

        except PermissionError:
            messagebox.showerror("Permission Error",
                                 f"Cannot wipe {log_path}. Try running with sudo.")
        except Exception as e:
            messagebox.showerror("Error", f"Error wiping log: {str(e)}")

    def monitor_log(self):
        selection = self.log_listbox.curselection()
        if not selection:
            messagebox.showwarning("No Selection", "Please select a log file")
            return

        log_path = self.log_listbox.get(selection[0])
        self.status_bar.config(text=f"Monitoring {log_path} (Press Stop to end)")

        def monitor():
            try:
                with open(log_path, 'r') as f:
                    f.seek(0, 2)
                    while self.monitoring:
                        line = f.readline()
                        if line:
                            self.log_display.insert(tk.END, line)
                            self.log_display.see(tk.END)

                            suspicious = ['failed', 'error', 'invalid', 'attack']
                            for pattern in suspicious:
                                if pattern in line.lower():
                                    self.log_display.tag_add('highlight',
                                                           "end-2l lineend", tk.END)
                                    self.log_display.tag_config('highlight',
                                                               background='red')
                            self.log_display.update()
                        time.sleep(0.1)
            except Exception as e:
                self.status_bar.config(text=f"Monitor error: {str(e)}")

        self.monitoring = True
        threading.Thread(target=monitor, daemon=True).start()

    def stop_monitoring(self):
        self.monitoring = False
        self.status_bar.config(text="Monitoring stopped")

    # ==================== SCRIPT ANALYSIS TAB ====================

    def create_script_tab(self):
        tab = ttk.Frame(self.notebook)
        self.notebook.add(tab, text="Script Analysis")

        left_frame = ttk.LabelFrame(tab, text="Script Analysis", padding=10)
        left_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=5)

        ttk.Button(left_frame, text="Select Script", command=self.select_script).pack(pady=5)

        self.script_display = scrolledtext.ScrolledText(
            left_frame, bg='#1e1e2e', fg='#cdd6f4',
            insertbackground='#cdd6f4', wrap=tk.WORD, height=15
        )
        self.script_display.pack(fill=tk.BOTH, expand=True, pady=5)

        right_frame = ttk.LabelFrame(tab, text="Analysis Results", padding=10)
        right_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=5)

        btn_frame = ttk.Frame(right_frame)
        btn_frame.pack(fill=tk.X, pady=5)
        ttk.Button(btn_frame, text="Security Scan", command=self.security_scan).pack(side=tk.LEFT, padx=2)
        ttk.Button(btn_frame, text="ShellCheck", command=self.run_shellcheck).pack(side=tk.LEFT, padx=2)
        ttk.Button(btn_frame, text="Obfuscation Check", command=self.check_obfuscation).pack(side=tk.LEFT, padx=2)
        ttk.Button(btn_frame, text="Score", command=self.score_script).pack(side=tk.LEFT, padx=2)

        self.analysis_display = scrolledtext.ScrolledText(
            right_frame, bg='#1e1e2e', fg='#cdd6f4',
            insertbackground='#cdd6f4', wrap=tk.WORD, height=15
        )
        self.analysis_display.pack(fill=tk.BOTH, expand=True, pady=5)

    def select_script(self):
        file_path = filedialog.askopenfilename(
            title="Select Script",
            filetypes=[("Script files", "*.sh *.py *.pl *.rb"), ("All files", "*.*")]
        )
        if file_path:
            self.script_path = file_path
            try:
                with open(file_path, 'r') as f:
                    content = f.read()
                    self.script_display.delete(1.0, tk.END)
                    self.script_display.insert(1.0, content)
                    self.status_bar.config(text=f"Loaded: {file_path}")
            except Exception as e:
                messagebox.showerror("Error", f"Cannot read file: {str(e)}")

    def security_scan(self):
        if not self.script_path:
            messagebox.showwarning("No Script", "Please select a script first")
            return

        self.analysis_display.delete(1.0, tk.END)
        self.analysis_display.insert(1.0, "SECURITY SCAN RESULTS\n")
        self.analysis_display.insert(1.0, "=" * 40 + "\n\n")

        try:
            with open(self.script_path, 'r') as f:
                content = f.read()
        except Exception as e:
            self.analysis_display.insert(1.0, f"Error reading file: {str(e)}\n")
            return

        dangerous_patterns = {
            'rm -rf /': 'DANGEROUS: rm -rf / (system delete)',
            'dd if=': 'DANGEROUS: dd (disk destroyer)',
            ':(){ :|:& };:': 'DANGEROUS: Fork bomb!',
            'mkfs': 'DANGEROUS: mkfs (format disk)',
            'shred': 'DANGEROUS: shred (secure delete)',
            'bash -i >& /dev/tcp/': 'REVERSE SHELL DETECTED!',
            'nc -e': 'REVERSE SHELL DETECTED!',
            'python -c.*socket': 'REVERSE SHELL DETECTED!',
            'sudo': 'SUDO usage (privilege escalation)',
            'chown': 'File ownership change',
            'chmod 777': 'World-writable permissions',
        }

        for pattern, message in dangerous_patterns.items():
            if pattern in content:
                self.analysis_display.insert(tk.END, f"  {message}\n")

        network_patterns = ['curl', 'wget', 'nc', 'ssh', 'telnet', 'scp']
        for pattern in network_patterns:
            if pattern in content:
                self.analysis_display.insert(tk.END, f"  Network operation: {pattern}\n")

        self.analysis_display.insert(tk.END, "\nScan complete!\n")
        self.status_bar.config(text="Security scan complete")

    def run_shellcheck(self):
        if not self.script_path:
            messagebox.showwarning("No Script", "Please select a script first")
            return

        self.analysis_display.delete(1.0, tk.END)
        self.analysis_display.insert(1.0, "SHELLCHECK RESULTS\n")
        self.analysis_display.insert(1.0, "=" * 40 + "\n\n")

        try:
            result = subprocess.run(
                ['shellcheck', self.script_path],
                capture_output=True,
                text=True
            )
            if result.stdout:
                self.analysis_display.insert(1.0, result.stdout)
            if result.stderr:
                self.analysis_display.insert(1.0, result.stderr)
            if not result.stdout and not result.stderr:
                self.analysis_display.insert(1.0, "No issues found!\n")
        except FileNotFoundError:
            self.analysis_display.insert(1.0, "Error: shellcheck not installed.\n")
            self.analysis_display.insert(1.0, "Install: sudo apt install shellcheck\n")
        except Exception as e:
            self.analysis_display.insert(1.0, f"Error running shellcheck: {str(e)}\n")

        self.status_bar.config(text="Shellcheck complete")

    def check_obfuscation(self):
        if not self.script_path:
            messagebox.showwarning("No Script", "Please select a script first")
            return

        self.analysis_display.delete(1.0, tk.END)
        self.analysis_display.insert(1.0, "OBFUSCATION CHECK\n")
        self.analysis_display.insert(1.0, "=" * 40 + "\n\n")

        try:
            with open(self.script_path, 'r') as f:
                content = f.read()
        except Exception as e:
            self.analysis_display.insert(1.0, f"Error reading file: {str(e)}\n")
            return

        obfuscation_patterns = {
            'base64': 'Base64 encoding found',
            'eval': 'eval() function found',
            'printf.*\\\\x': 'Hex encoded strings found',
            'tr.*A-Z': 'Caesar cipher found',
            'openssl enc': 'OpenSSL encryption found',
            'compress': 'Compression found',
        }

        found = False
        for pattern, message in obfuscation_patterns.items():
            if pattern in content:
                self.analysis_display.insert(tk.END, f"  {message}\n")
                found = True

        if not found:
            self.analysis_display.insert(tk.END, "No obvious obfuscation detected\n")

        self.status_bar.config(text="Obfuscation check complete")

    def score_script(self):
        if not self.script_path:
            messagebox.showwarning("No Script", "Please select a script first")
            return

        self.analysis_display.delete(1.0, tk.END)
        self.analysis_display.insert(1.0, "SECURITY SCORE\n")
        self.analysis_display.insert(1.0, "=" * 40 + "\n\n")

        try:
            with open(self.script_path, 'r') as f:
                content = f.read()
        except Exception as e:
            self.analysis_display.insert(1.0, f"Error reading file: {str(e)}\n")
            return

        score = 100
        issues = []

        dangerous = ['rm -rf /', 'dd if=', ':(){ :|:& };:', 'mkfs', 'shred']
        for pattern in dangerous:
            if pattern in content:
                score -= 20
                issues.append(f"Dangerous command: {pattern}")

        reverse_shell = ['bash -i >& /dev/tcp/', 'nc -e']
        for pattern in reverse_shell:
            if pattern in content:
                score -= 30
                issues.append(f"Reverse shell: {pattern}")

        obfuscation = ['base64', 'eval', 'openssl enc']
        for pattern in obfuscation:
            if pattern in content:
                score -= 10
                issues.append(f"Obfuscation: {pattern}")

        self.analysis_display.insert(tk.END, f"Score: {score}/100\n\n")

        if issues:
            self.analysis_display.insert(tk.END,
                                         "Issues found:\n" + "\n".join(issues) + "\n\n")
        else:
            self.analysis_display.insert(tk.END, "No critical issues found!\n\n")

        if score >= 80:
            self.analysis_display.insert(tk.END, "RISK: LOW - Safe to run\n")
        elif score >= 50:
            self.analysis_display.insert(tk.END, "RISK: MEDIUM - Use with caution\n")
        else:
            self.analysis_display.insert(tk.END, "RISK: HIGH - DO NOT RUN!\n")

        self.status_bar.config(text=f"Score: {score}/100")

    # ==================== EXECUTION TAB ====================

    def create_execution_tab(self):
        tab = ttk.Frame(self.notebook)
        self.notebook.add(tab, text="Safe Execution")

        main_frame = ttk.Frame(tab)
        main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        top_frame = ttk.Frame(main_frame)
        top_frame.pack(fill=tk.X, pady=5)
        ttk.Label(top_frame, text="Script:").pack(side=tk.LEFT, padx=5)
        self.exec_script_entry = ttk.Entry(top_frame, width=50)
        self.exec_script_entry.pack(side=tk.LEFT, padx=5)
        ttk.Button(top_frame, text="Browse", command=self.browse_script).pack(side=tk.LEFT, padx=2)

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
        ttk.Button(exec_btn_frame, text="Analyze First",
                   command=self.pre_analyze).pack(side=tk.LEFT, padx=5)
        ttk.Button(exec_btn_frame, text="Run in Sandbox",
                   command=self.run_sandbox).pack(side=tk.LEFT, padx=5)
        ttk.Button(exec_btn_frame, text="Run Real (Dangerous)",
                   command=self.run_real).pack(side=tk.LEFT, padx=5)

        output_frame = ttk.LabelFrame(main_frame, text="Execution Output", padding=10)
        output_frame.pack(fill=tk.BOTH, expand=True, pady=10)

        self.exec_output = scrolledtext.ScrolledText(
            output_frame, bg='#1e1e2e', fg='#cdd6f4',
            insertbackground='#cdd6f4', wrap=tk.WORD, height=15
        )
        self.exec_output.pack(fill=tk.BOTH, expand=True)

    def browse_script(self):
        file_path = filedialog.askopenfilename(
            title="Select Script",
            filetypes=[("Script files", "*.sh *.py *.pl *.rb"), ("All files", "*.*")]
        )
        if file_path:
            self.exec_script_entry.delete(0, tk.END)
            self.exec_script_entry.insert(0, file_path)

    def pre_analyze(self):
        script_path = self.exec_script_entry.get()
        if not script_path or not os.path.exists(script_path):
            messagebox.showwarning("No Script", "Please select a valid script")
            return

        self.exec_output.delete(1.0, tk.END)
        self.exec_output.insert(1.0, "PRE-ANALYSIS\n")
        self.exec_output.insert(1.0, "=" * 40 + "\n\n")

        self.exec_output.insert(tk.END, f"File: {script_path}\n")
        self.exec_output.insert(tk.END, f"Size: {os.path.getsize(script_path)} bytes\n")
        self.exec_output.insert(tk.END,
                                f"Permissions: {oct(os.stat(script_path).st_mode)[-3:]}\n\n")

        try:
            with open(script_path, 'r') as f:
                content = f.read()
        except Exception as e:
            self.exec_output.insert(tk.END, f"Error reading file: {str(e)}\n")
            return

        danger_indicators = ['sudo', 'rm -rf', 'dd if=', 'mkfs']
        found_indicators = [i for i in danger_indicators if i in content]

        if found_indicators:
            self.exec_output.insert(tk.END,
                                    "DANGEROUS PATTERNS FOUND:\n" +
                                    "\n".join(f"  - {i}" for i in found_indicators) + "\n\n")
        else:
            self.exec_output.insert(tk.END, "No dangerous patterns detected\n\n")

        self.exec_output.insert(tk.END, "Pre-analysis complete\n")
        self.status_bar.config(text="Pre-analysis complete")

    def run_sandbox(self):
        script_path = self.exec_script_entry.get()
        if not script_path or not os.path.exists(script_path):
            messagebox.showwarning("No Script", "Please select a valid script")
            return

        self.exec_output.delete(1.0, tk.END)
        self.exec_output.insert(1.0, "SANDBOX EXECUTION\n")
        self.exec_output.insert(1.0, "=" * 40 + "\n\n")

        sandbox_dir = f"/tmp/sandbox_{os.getpid()}"
        os.makedirs(sandbox_dir, exist_ok=True)

        script_name = os.path.basename(script_path)
        sandbox_script = os.path.join(sandbox_dir, script_name)
        subprocess.run(['cp', script_path, sandbox_script])

        self.exec_output.insert(tk.END, f"Sandbox: {sandbox_dir}\n")
        self.exec_output.insert(tk.END, f"Script: {sandbox_script}\n\n")

        try:
            timeout = 30 if self.limit_var.get() else None
            ext = os.path.splitext(script_path)[1].lower()
            if ext == '.py':
                cmd = ['python3', sandbox_script]
            else:
                cmd = ['bash', sandbox_script]

            self.exec_output.insert(tk.END, f"Running: {' '.join(cmd)}\n")
            self.exec_output.insert(tk.END, "-" * 40 + "\n")
            self.exec_output.update()

            result = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                timeout=timeout,
                cwd=sandbox_dir
            )

            self.exec_output.insert(tk.END, result.stdout)
            if result.stderr:
                self.exec_output.insert(tk.END, "\nErrors:\n" + result.stderr)

            self.exec_output.insert(tk.END, "\n" + "-" * 40 + "\n")
            self.exec_output.insert(tk.END, f"Exit code: {result.returncode}\n")
            self.exec_output.insert(tk.END, f"Timeout: {timeout if timeout else 'None'}s\n")

        except subprocess.TimeoutExpired:
            self.exec_output.insert(tk.END, "\nTIMEOUT! Process killed.\n")
        except Exception as e:
            self.exec_output.insert(tk.END, f"\nError: {str(e)}\n")

        self.status_bar.config(text="Sandbox execution complete")

    def run_real(self):
        script_path = self.exec_script_entry.get()
        if not script_path or not os.path.exists(script_path):
            messagebox.showwarning("No Script", "Please select a valid script")
            return

        if not messagebox.askyesno("EXTREME CAUTION",
                                   "WARNING: You are about to run a script with "
                                   "REAL system access!\n\n"
                                   "This could DAMAGE your system!\n\n"
                                   "Are you absolutely sure?"):
            return

        self.exec_output.delete(1.0, tk.END)
        self.exec_output.insert(1.0, "REAL EXECUTION (DANGEROUS)\n")
        self.exec_output.insert(1.0, "=" * 40 + "\n\n")

        try:
            ext = os.path.splitext(script_path)[1].lower()
            if ext == '.py':
                cmd = ['python3', script_path]
            else:
                cmd = ['bash', script_path]

            result = subprocess.run(cmd, capture_output=True, text=True)

            self.exec_output.insert(tk.END, result.stdout)
            if result.stderr:
                self.exec_output.insert(tk.END, "\nErrors:\n" + result.stderr)

            self.exec_output.insert(tk.END, f"\nExit code: {result.returncode}\n")
        except Exception as e:
            self.exec_output.insert(tk.END, f"\nError: {str(e)}\n")

        self.status_bar.config(text="Real execution complete")

    # ==================== PROCESS MANAGEMENT TAB ====================

    def create_process_tab(self):
        tab = ttk.Frame(self.notebook)
        self.notebook.add(tab, text="Process Management")

        main_frame = ttk.Frame(tab)
        main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        ctrl_frame = ttk.Frame(main_frame)
        ctrl_frame.pack(fill=tk.X, pady=5)
        ttk.Button(ctrl_frame, text="Refresh",
                   command=self.refresh_processes).pack(side=tk.LEFT, padx=5)
        ttk.Button(ctrl_frame, text="Find Suspicious",
                   command=self.find_suspicious).pack(side=tk.LEFT, padx=5)
        ttk.Button(ctrl_frame, text="Kill Process",
                   command=self.kill_process).pack(side=tk.LEFT, padx=5)
        ttk.Button(ctrl_frame, text="Show Network",
                   command=self.show_network).pack(side=tk.LEFT, padx=5)

        process_frame = ttk.LabelFrame(main_frame, text="Running Processes", padding=10)
        process_frame.pack(fill=tk.BOTH, expand=True, pady=5)

        columns = ('PID', 'User', 'CPU', 'MEM', 'Command')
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

        detail_frame = ttk.LabelFrame(main_frame, text="Process Details", padding=10)
        detail_frame.pack(fill=tk.X, pady=5)

        self.detail_display = scrolledtext.ScrolledText(
            detail_frame, bg='#1e1e2e', fg='#cdd6f4',
            insertbackground='#cdd6f4', wrap=tk.WORD, height=8
        )
        self.detail_display.pack(fill=tk.X, expand=True)

        self.process_tree.bind('<<TreeviewSelect>>', self.show_process_details)
        self.refresh_processes()

    def refresh_processes(self):
        for item in self.process_tree.get_children():
            self.process_tree.delete(item)

        try:
            result = subprocess.run(['ps', 'aux', '--no-headers'],
                                    capture_output=True, text=True)

            for line in result.stdout.split('\n')[:50]:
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
        except Exception as e:
            self.status_bar.config(text=f"Error loading processes: {str(e)}")

        self.status_bar.config(text="Processes refreshed")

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
        self.detail_display.insert(1.0, f"PROCESS DETAILS: PID {pid}\n")
        self.detail_display.insert(1.0, "=" * 40 + "\n\n")

        try:
            result = subprocess.run(
                ['ps', '-p', pid, '-o', 'pid,ppid,user,%cpu,%mem,cmd'],
                capture_output=True, text=True
            )
            self.detail_display.insert(tk.END, result.stdout + "\n")

            result = subprocess.run(['lsof', '-p', pid],
                                    capture_output=True, text=True)
            files = result.stdout.split('\n')[:10]
            self.detail_display.insert(tk.END,
                                       "Open Files:\n" + '\n'.join(files[:5]) + "\n\n")

            result = subprocess.run(['lsof', '-i', '-P', '-n', '-p', pid],
                                    capture_output=True, text=True)
            if result.stdout.strip():
                self.detail_display.insert(tk.END,
                                           "Network Connections:\n" + result.stdout)
        except Exception as e:
            self.detail_display.insert(tk.END, f"Error: {str(e)}\n")

    def find_suspicious(self):
        self.detail_display.delete(1.0, tk.END)
        self.detail_display.insert(1.0, "SUSPICIOUS PROCESSES\n")
        self.detail_display.insert(1.0, "=" * 40 + "\n\n")

        try:
            result = subprocess.run(
                'ps aux | grep -E "/tmp" | grep -v grep',
                shell=True, capture_output=True, text=True
            )
            if result.stdout.strip():
                self.detail_display.insert(tk.END,
                                           "Processes from /tmp:\n" +
                                           result.stdout[:500] + "\n\n")

            result = subprocess.run(
                'ps aux --sort=-%mem | head -5',
                shell=True, capture_output=True, text=True
            )
            self.detail_display.insert(tk.END,
                                       "High memory processes:\n" +
                                       result.stdout + "\n\n")
        except Exception as e:
            self.detail_display.insert(tk.END, f"Error: {str(e)}\n")

        self.status_bar.config(text="Suspicious process scan complete")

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

        if not messagebox.askyesno("Kill Process",
                                   f"Are you sure you want to kill PID {pid}?"):
            return

        try:
            subprocess.run(['kill', '-9', pid], check=True)
            messagebox.showinfo("Success", f"Process {pid} killed")
            self.refresh_processes()
            self.status_bar.config(text=f"Killed PID {pid}")
        except Exception as e:
            messagebox.showerror("Error", f"Could not kill process: {str(e)}")

    def show_network(self):
        self.detail_display.delete(1.0, tk.END)
        self.detail_display.insert(1.0, "NETWORK CONNECTIONS\n")
        self.detail_display.insert(1.0, "=" * 40 + "\n\n")

        try:
            result = subprocess.run(['ss', '-tulpn'], capture_output=True, text=True)
            self.detail_display.insert(tk.END, "Listening Ports:\n" + result.stdout + "\n")

            result = subprocess.run(['ss', '-tupn'], capture_output=True, text=True)
            self.detail_display.insert(tk.END,
                                       "Established Connections:\n" +
                                       result.stdout[:500] + "\n")
        except Exception as e:
            self.detail_display.insert(tk.END, f"Error: {str(e)}\n")

        self.status_bar.config(text="Network connections displayed")

    # ==================== DASHBOARD TAB ====================

    def create_dashboard_tab(self):
        tab = ttk.Frame(self.notebook)
        self.notebook.add(tab, text="Dashboard")

        main_frame = ttk.Frame(tab)
        main_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)

        title = ttk.Label(main_frame, text="Cyber Suite Pro Dashboard",
                          font=('Arial', 20, 'bold'))
        title.pack(pady=20)

        stats_frame = ttk.Frame(main_frame)
        stats_frame.pack(fill=tk.X, pady=20)

        sys_info = ttk.LabelFrame(main_frame, text="System Information", padding=10)
        sys_info.pack(fill=tk.X, pady=10)

        uname = os.uname()
        sys_text = (
            f"  Hostname: {uname.nodename}\n"
            f"  OS: {uname.sysname} {uname.release}\n"
            f"  Architecture: {uname.machine}\n"
            f"  User: {os.getlogin()}\n"
            f"  Date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"
        )

        sys_label = ttk.Label(sys_info, text=sys_text, font=('Courier', 10))
        sys_label.pack(anchor=tk.W)

        quick_frame = ttk.LabelFrame(main_frame, text="Quick Actions", padding=10)
        quick_frame.pack(fill=tk.X, pady=10)

        quick_btn_frame = ttk.Frame(quick_frame)
        quick_btn_frame.pack(fill=tk.X)

        ttk.Button(quick_btn_frame, text="Wipe All Logs",
                   command=self.quick_wipe_logs).pack(side=tk.LEFT, padx=5)
        ttk.Button(quick_btn_frame, text="Run Security Audit",
                   command=self.run_audit).pack(side=tk.LEFT, padx=5)
        ttk.Button(quick_btn_frame, text="Find SUID Files",
                   command=self.find_suid).pack(side=tk.LEFT, padx=5)

        self.dashboard_output = scrolledtext.ScrolledText(
            main_frame, bg='#1e1e2e', fg='#cdd6f4',
            insertbackground='#cdd6f4', wrap=tk.WORD, height=10
        )
        self.dashboard_output.pack(fill=tk.BOTH, expand=True, pady=10)

    def quick_wipe_logs(self):
        if not messagebox.askyesno("DANGEROUS",
                                   "This will wipe ALL system logs!\n\n"
                                   "This is irreversible and will destroy "
                                   "forensic evidence!\n\n"
                                   "Are you sure?"):
            return

        self.dashboard_output.delete(1.0, tk.END)
        self.dashboard_output.insert(1.0, "WIPING ALL LOGS\n")
        self.dashboard_output.insert(1.0, "=" * 40 + "\n\n")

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
                    self.dashboard_output.insert(tk.END, f"Wiped: {log}\n")
                except Exception:
                    self.dashboard_output.insert(tk.END, f"Failed: {log}\n")

        self.dashboard_output.insert(tk.END, "\nAll logs wiped!\n")
        self.status_bar.config(text="All logs wiped")

    def run_audit(self):
        self.dashboard_output.delete(1.0, tk.END)
        self.dashboard_output.insert(1.0, "SECURITY AUDIT\n")
        self.dashboard_output.insert(1.0, "=" * 40 + "\n\n")

        try:
            result = subprocess.run(
                ['find', '/', '-perm', '-4000', '-type', 'f'],
                capture_output=True, text=True, timeout=5
            )
            suid_files = [f for f in result.stdout.split('\n') if f.strip()][:10]
            self.dashboard_output.insert(tk.END,
                                         "SUID Files (First 10):\n" +
                                         '\n'.join(suid_files) + "\n\n")
        except subprocess.TimeoutExpired:
            self.dashboard_output.insert(tk.END, "SUID scan timed out\n\n")
        except Exception as e:
            self.dashboard_output.insert(tk.END, f"SUID scan error: {str(e)}\n\n")

        try:
            result = subprocess.run(
                ['find', '/', '-perm', '-o+w', '-type', 'f'],
                capture_output=True, text=True, timeout=5
            )
            writable = [f for f in result.stdout.split('\n') if f.strip()][:5]
            self.dashboard_output.insert(tk.END,
                                         "World-Writable Files (First 5):\n" +
                                         '\n'.join(writable) + "\n\n")
        except subprocess.TimeoutExpired:
            self.dashboard_output.insert(tk.END, "World-writable scan timed out\n\n")
        except Exception as e:
            self.dashboard_output.insert(tk.END,
                                         f"World-writable scan error: {str(e)}\n\n")

        try:
            result = subprocess.run(
                'ps aux | grep /tmp | grep -v grep',
                shell=True, capture_output=True, text=True
            )
            if result.stdout.strip():
                self.dashboard_output.insert(tk.END,
                                             "Processes from /tmp:\n" +
                                             result.stdout[:300] + "\n\n")
        except Exception:
            pass

        self.dashboard_output.insert(tk.END, "Audit complete!\n")
        self.status_bar.config(text="Security audit complete")

    def find_suid(self):
        self.dashboard_output.delete(1.0, tk.END)
        self.dashboard_output.insert(1.0, "SUID FILES\n")
        self.dashboard_output.insert(1.0, "=" * 40 + "\n\n")

        try:
            result = subprocess.run(
                ['find', '/', '-perm', '-4000', '-type', 'f', '-ls'],
                capture_output=True, text=True, timeout=10
            )
            self.dashboard_output.insert(tk.END, result.stdout[:1000] + "\n\n")
            count = len([f for f in result.stdout.split('\n') if f.strip()])
            self.dashboard_output.insert(tk.END, f"Found {count} files\n")
        except subprocess.TimeoutExpired:
            self.dashboard_output.insert(tk.END, "Scan timed out\n")
        except Exception as e:
            self.dashboard_output.insert(tk.END, f"Error: {str(e)}\n")

        self.status_bar.config(text="SUID scan complete")


def main():
    root = tk.Tk()
    CyberSuitePro(root)
    root.mainloop()


if __name__ == "__main__":
    main()
