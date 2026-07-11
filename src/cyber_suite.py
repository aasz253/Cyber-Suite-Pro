#!/usr/bin/env python3
"""
Cyber Suite Pro v3.0
Advanced Security Toolkit for Linux, Windows, macOS
Author: Sifuna Codex (SC)
"""

import tkinter as tk
from tkinter import ttk, scrolledtext, filedialog, messagebox
import subprocess
import os
import sys
import platform
import threading
import time
import tempfile
import shutil
import shutil
from datetime import datetime


APP_NAME = "Cyber Suite Pro"
APP_VERSION = "3.0"
APP_AUTHOR = "Sifuna Codex"
SYSTEM = platform.system()

# ==================== PLATFORM CONFIG ====================
if SYSTEM == "Linux":
    SANDBOX_BASE = "/opt/cyber-suite-pro/sandbox"
    LOG_PATHS = [
        '/var/log/auth.log', '/var/log/syslog', '/var/log/kern.log',
        '/var/log/dpkg.log', '/var/log/apache2/access.log',
        '/var/log/apache2/error.log', '/var/log/nginx/access.log',
        '/var/log/nginx/error.log', '/var/log/wtmp', '/var/log/btmp',
    ]
elif SYSTEM == "Darwin":
    SANDBOX_BASE = "/tmp/cyber-suite-pro/sandbox"
    LOG_PATHS = [
        '/var/log/system.log', '/var/log/kernel.log',
        '/var/log/install.log', '/var/log/apache2/access_log',
        '/var/log/apache2/error_log', '/var/log/nginx/access.log',
        '/var/log/nginx/error.log',
    ]
else:
    SANDBOX_BASE = os.path.join(tempfile.gettempdir(), "cyber-suite-pro", "sandbox")
    LOG_PATHS = [
        'C:\\Windows\\System32\\winevt\\Logs\\Security.evtx',
        'C:\\Windows\\System32\\winevt\\Logs\\System.evtx',
        'C:\\Windows\\System32\\winevt\\Logs\\Application.evtx',
    ]

os.makedirs(SANDBOX_BASE, exist_ok=True)

# ==================== COLOR SCHEME ====================
COLORS = {
    'bg_dark': '#0a0f1a',
    'bg_mid': '#111827',
    'bg_card': '#1a2332',
    'bg_hover': '#1f2d42',
    'border': '#2a3a52',
    'green_dark': '#064e3b',
    'green': '#059669',
    'green_light': '#10b981',
    'green_glow': '#34d399',
    'blue_dark': '#1e3a5f',
    'blue': '#2563eb',
    'blue_light': '#3b82f6',
    'blue_glow': '#60a5fa',
    'red_dark': '#7f1d1d',
    'red': '#dc2626',
    'red_light': '#ef4444',
    'red_glow': '#f87171',
    'cyan': '#06b6d4',
    'cyan_glow': '#22d3ee',
    'yellow': '#f59e0b',
    'orange': '#f97316',
    'text': '#e2e8f0',
    'text_dim': '#94a3b8',
    'text_bright': '#f1f5f9',
}


def get_platform_info():
    """Return platform-specific info."""
    if SYSTEM == "Linux":
        return {
            'name': 'Linux',
            'logs': LOG_PATHS,
            'process_cmd': ['ps', 'aux', '--no-headers'],
            'kill_cmd': lambda pid: ['kill', '-9', str(pid)],
            'find_suid_cmd': ['find', '/', '-perm', '-4000', '-type', 'f'],
            'network_cmd': ['ss', '-tulpn'],
            'network_established': ['ss', '-tupn'],
            'lsof_pid': lambda pid: ['lsof', '-p', str(pid)],
            'lsof_net': lambda pid: ['lsof', '-i', '-P', '-n', '-p', str(pid)],
            'shell': '/bin/bash',
        }
    elif SYSTEM == "Darwin":
        return {
            'name': 'macOS',
            'logs': LOG_PATHS,
            'process_cmd': ['ps', 'aux'],
            'kill_cmd': lambda pid: ['kill', '-9', str(pid)],
            'find_suid_cmd': ['find', '/', '-perm', '-4000', '-type', 'f'],
            'network_cmd': ['lsof', '-i', '-P', '-n', '-sTCP:LISTEN'],
            'network_established': ['lsof', '-i', '-P', '-n', '-sTCP:ESTABLISHED'],
            'lsof_pid': lambda pid: ['lsof', '-p', str(pid)],
            'lsof_net': lambda pid: ['lsof', '-i', '-P', '-n', '-p', str(pid)],
            'shell': '/bin/zsh',
        }
    else:
        return {
            'name': 'Windows',
            'logs': LOG_PATHS,
            'process_cmd': ['tasklist', '/FO', 'CSV'],
            'kill_cmd': lambda pid: ['taskkill', '/F', '/PID', str(pid)],
            'find_suid_cmd': None,
            'network_cmd': ['netstat', '-an'],
            'network_established': ['netstat', '-an'],
            'lsof_pid': None,
            'lsof_net': None,
            'shell': 'cmd.exe',
        }


PLATFORM = get_platform_info()


class AnimatedLogo(tk.Canvas):
    def __init__(self, parent, size=200, **kwargs):
        super().__init__(parent, width=size, height=size,
                         bg=COLORS['bg_dark'], highlightthickness=0, **kwargs)
        self.size = size
        self.cx = size // 2
        self.cy = size // 2
        self.scan_angle = 0
        self.pulse_r = 0
        self.pulse_a = 1.0
        self.circ_off = 0
        self.scan_active = True
        self.glow = 0
        self.shield = self._shield()
        self._start()

    def _shield(self):
        cx, cy = self.cx, self.cy
        s = self.size * 0.35
        return [cx, cy-s, cx+s*0.8, cy-s*0.5, cx+s*0.7, cy+s*0.3,
                cx, cy+s, cx-s*0.7, cy+s*0.3, cx-s*0.8, cy-s*0.5]

    def _start(self):
        self._scan()
        self._pulse()
        self._circuit()

    def _scan(self):
        if not self.scan_active:
            return
        self.scan_angle = (self.scan_angle + 3) % 360
        self._draw()
        self.after(30, self._scan)

    def _pulse(self):
        self.pulse_r = (self.pulse_r + 0.8) % (self.size * 0.4)
        self.pulse_a = max(0, 1 - (self.pulse_r / (self.size * 0.4)))
        self.after(50, self._pulse)

    def _circuit(self):
        self.circ_off = (self.circ_off + 1) % 20
        self.glow = abs(math.sin(time.time() * 2))
        self.after(100, self._circuit)

    def _draw(self):
        self.delete("all")
        cx, cy = self.cx, self.cy

        for i in range(3):
            r = self.size * 0.42 + i * 3
            c = self._blend(COLORS['bg_dark'], COLORS['cyan'], 0.3 - i*0.1)
            self.create_oval(cx-r, cy-r, cx+r, cy+r, outline=c, width=1)

        ar = math.radians(self.scan_angle)
        sl = self.size * 0.38
        sx = cx + sl * math.cos(ar)
        sy = cy + sl * math.sin(ar)
        self.create_line(cx, cy, sx, sy, fill=COLORS['green_light'], width=2)

        ac = self._blend(COLORS['green_dark'], COLORS['green'], self.glow*0.6)
        self.create_arc(cx-sl, cy-sl, cx+sl, cy+sl,
                        start=self.scan_angle-30, extent=30,
                        outline=ac, width=2, style='arc')

        if self.pulse_a > 0.05:
            pr = self.size*0.2 + self.pulse_r
            pc = self._blend(COLORS['bg_dark'], COLORS['green_glow'],
                            self.pulse_a*0.3)
            self.create_oval(cx-pr, cy-pr, cx+pr, cy+pr, outline=pc, width=1)

        self.create_polygon(self.shield, fill=COLORS['green_dark'],
                           outline=COLORS['green'], width=2, smooth=False)

        is_ = 0.7
        ip = []
        for i in range(0, len(self.shield), 2):
            ip.extend([cx + (self.shield[i]-cx)*is_,
                       cy + (self.shield[i+1]-cy)*is_])
        self.create_polygon(ip, fill='', outline=COLORS['green_light'],
                           width=1, smooth=False)

        kr = self.size * 0.06
        self.create_oval(cx-kr, cy-kr*0.5, cx+kr, cy+kr*1.5,
                         fill=COLORS['bg_dark'], outline=COLORS['green_glow'], width=1)
        self.create_rectangle(cx-kr*0.3, cy+kr*1.2, cx+kr*0.3, cy+kr*2.5,
                             fill=COLORS['bg_dark'], outline=COLORS['green_glow'], width=1)

        bs = self.size * 0.08
        bc = COLORS['green_light']
        self.create_line(5, 5, 5+bs, 5, fill=bc, width=2)
        self.create_line(5, 5, 5, 5+bs, fill=bc, width=2)
        self.create_line(self.size-5, 5, self.size-5-bs, 5, fill=bc, width=2)
        self.create_line(self.size-5, 5, self.size-5, 5+bs, fill=bc, width=2)
        self.create_line(5, self.size-5, 5+bs, self.size-5, fill=bc, width=2)
        self.create_line(5, self.size-5, 5, self.size-5-bs, fill=bc, width=2)
        self.create_line(self.size-5, self.size-5, self.size-5-bs, self.size-5, fill=bc, width=2)
        self.create_line(self.size-5, self.size-5, self.size-5, self.size-5-bs, fill=bc, width=2)

        for i in range(-2, 3):
            y = cy + i * 15
            for x1, x2 in [(cx-self.size*0.45, cx-self.size*0.45+20),
                           (cx+self.size*0.45-20, cx+self.size*0.45)]:
                do_ = (self.circ_off * 3) % 20
                c = COLORS['green'] if i%2 == 0 else COLORS['blue']
                self.create_line(x1+do_, y, x2, y, fill=c, width=1, dash=(3, 7))

        for nx, ny in [(cx-60, cy-40), (cx+60, cy-40),
                       (cx-60, cy+40), (cx+60, cy+40)]:
            nr = 2 + self.glow
            self.create_oval(nx-nr, ny-nr, nx+nr, ny+nr, fill=COLORS['cyan_glow'], outline='')

    def _blend(self, c1, c2, t):
        t = max(0, min(1, t))
        r1, g1, b1 = int(c1[1:3], 16), int(c1[3:5], 16), int(c1[5:7], 16)
        r2, g2, b2 = int(c2[1:3], 16), int(c2[3:5], 16), int(c2[5:7], 16)
        r = int(r1 + (r2-r1)*t)
        g = int(g1 + (g2-g1)*t)
        b = int(b1 + (b2-b1)*t)
        return f'#{r:02x}{g:02x}{b:02x}'

    def stop(self):
        self.scan_active = False


class CyberSuitePro:
    def __init__(self, root):
        self.root = root
        self.root.title(f"{APP_NAME} v{APP_VERSION} ({PLATFORM['name']})")
        self.root.geometry("1200x700")
        self.root.configure(bg=COLORS['bg_dark'])

        try:
            self.root.iconbitmap('assets/icon.ico')
        except Exception:
            pass

        self.main_frame = ttk.Frame(root, padding="5")
        self.main_frame.pack(fill=tk.BOTH, expand=True)

        self.status_bar = ttk.Label(root, text="Ready", relief=tk.SUNKEN, anchor=tk.W)
        self.status_bar.pack(side=tk.BOTTOM, fill=tk.X)

        self.notebook = ttk.Notebook(self.main_frame)
        self.notebook.pack(fill=tk.BOTH, expand=True)

        self.monitoring = False
        self.script_path = None
        self.current_sandbox = None
        self.animated_logo = None

        self.create_log_tab()
        self.create_script_tab()
        self.create_execution_tab()
        self.create_process_tab()
        self.create_dashboard_tab()
        self.set_theme()

    def set_theme(self):
        style = ttk.Style()
        style.theme_use('clam')
        bg = COLORS['bg_dark']
        fg = COLORS['text']

        style.configure('TNotebook', background=bg, borderwidth=0)
        style.configure('TNotebook.Tab', background=COLORS['bg_card'],
                        foreground=fg, padding=[14, 7],
                        font=('Segoe UI', 10, 'bold'))
        style.map('TNotebook.Tab',
                  background=[('selected', COLORS['green_dark']),
                             ('active', COLORS['bg_hover'])],
                  foreground=[('selected', COLORS['green_glow'])])
        style.configure('TFrame', background=bg)
        style.configure('TLabel', background=bg, foreground=fg,
                        font=('Segoe UI', 10))
        style.configure('Title.TLabel', background=bg,
                        foreground=COLORS['green_glow'],
                        font=('Segoe UI', 22, 'bold'))
        style.configure('Subtitle.TLabel', background=bg,
                        foreground=COLORS['text_dim'],
                        font=('Segoe UI', 10))
        style.configure('TButton', background=COLORS['bg_hover'],
                        foreground=fg, font=('Segoe UI', 10), padding=[10, 5])
        style.map('TButton',
                  background=[('active', COLORS['green_dark']),
                             ('pressed', COLORS['bg_card'])],
                  foreground=[('active', COLORS['green_glow'])])
        style.configure('Green.TButton', background=COLORS['green_dark'],
                        foreground=COLORS['green_light'],
                        font=('Segoe UI', 10, 'bold'))
        style.map('Green.TButton',
                  background=[('active', COLORS['green'])],
                  foreground=[('active', COLORS['green_glow'])])
        style.configure('Red.TButton', background=COLORS['red_dark'],
                        foreground=COLORS['red_light'],
                        font=('Segoe UI', 10, 'bold'))
        style.map('Red.TButton',
                  background=[('active', COLORS['red'])],
                  foreground=[('active', COLORS['red_glow'])])
        style.configure('Blue.TButton', background=COLORS['blue_dark'],
                        foreground=COLORS['blue_light'],
                        font=('Segoe UI', 10, 'bold'))
        style.map('Blue.TButton',
                  background=[('active', COLORS['blue'])],
                  foreground=[('active', COLORS['blue_glow'])])
        style.configure('Cyan.TButton', background=COLORS['bg_hover'],
                        foreground=COLORS['cyan'],
                        font=('Segoe UI', 10, 'bold'))
        style.map('Cyan.TButton',
                  background=[('active', COLORS['green_dark'])],
                  foreground=[('active', COLORS['cyan_glow'])])
        style.configure('TLabelframe', background=bg,
                        foreground=COLORS['text_dim'])
        style.configure('TLabelframe.Label', background=bg,
                        foreground=COLORS['green_light'],
                        font=('Segoe UI', 10, 'bold'))
        style.configure('Treeview', background=COLORS['bg_card'],
                        foreground=fg, fieldbackground=COLORS['bg_card'],
                        font=('Courier', 9), rowheight=25)
        style.configure('Treeview.Heading', background=COLORS['bg_hover'],
                        foreground=fg, font=('Segoe UI', 10, 'bold'))
        style.map('Treeview',
                  background=[('selected', COLORS['green_dark'])],
                  foreground=[('selected', COLORS['green_glow'])])

    def update_status(self, text, color=None):
        self.status_bar.config(text=text, background=COLORS['bg_card'],
                               foreground=color or COLORS['text_dim'])
        self.root.update_idletasks()

    def _run_cmd(self, cmd, timeout=30):
        """Run command cross-platform."""
        try:
            if SYSTEM == "Windows" and isinstance(cmd, list):
                r = subprocess.run(cmd, capture_output=True, text=True,
                                  timeout=timeout, shell=True)
            else:
                r = subprocess.run(cmd, capture_output=True, text=True,
                                  timeout=timeout)
            return r
        except subprocess.TimeoutExpired:
            return None
        except Exception:
            return None

    # ==================== LOG MANAGEMENT ====================

    def create_log_tab(self):
        tab = ttk.Frame(self.notebook)
        self.notebook.add(tab, text="  Log Management  ")

        left_frame = ttk.LabelFrame(tab, text="Log Files", padding=10)
        left_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=5)

        self.log_listbox = tk.Listbox(left_frame, bg=COLORS['bg_card'],
                                      fg=COLORS['text'], selectmode=tk.SINGLE,
                                      height=15, font=('Courier', 10),
                                      relief='flat', highlightthickness=1,
                                      highlightcolor=COLORS['green_light'],
                                      selectbackground=COLORS['green_dark'],
                                      selectforeground=COLORS['green_glow'])
        self.log_listbox.pack(fill=tk.BOTH, expand=True, pady=5)

        for log in PLATFORM['logs']:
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
        ttk.Button(op_frame, text="Search",
                   command=self.search_log).pack(side=tk.LEFT, padx=2)
        ttk.Button(op_frame, text="Wipe Log",
                   style='Red.TButton',
                   command=self.wipe_log).pack(side=tk.LEFT, padx=2)
        self.monitor_btn = ttk.Button(op_frame, text="Start Monitoring",
                                      style='Green.TButton',
                                      command=self.toggle_monitoring)
        self.monitor_btn.pack(side=tk.LEFT, padx=2)

        self.log_display = scrolledtext.ScrolledText(
            right_frame, bg=COLORS['bg_dark'], fg=COLORS['text'],
            insertbackground=COLORS['green_glow'], wrap=tk.WORD, height=20,
            font=('Courier', 10), relief='flat', padx=10, pady=10)
        self.log_display.pack(fill=tk.BOTH, expand=True, pady=5)
        self.log_display.tag_config('highlight', background=COLORS['red'],
                                   foreground=COLORS['text_bright'])
        self.log_display.tag_config('success', background=COLORS['green'],
                                   foreground=COLORS['text_bright'])
        self.log_display.tag_config('warning', background=COLORS['yellow'],
                                   foreground=COLORS['bg_dark'])

        search_frame = ttk.Frame(right_frame)
        search_frame.pack(fill=tk.X, pady=5)
        ttk.Label(search_frame, text="Search:").pack(side=tk.LEFT, padx=2)
        self.search_entry = tk.Entry(search_frame, width=30,
                                     font=('Courier', 10),
                                     bg=COLORS['bg_card'], fg=COLORS['text'],
                                     insertbackground=COLORS['green_light'])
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
            self.update_status(f"Added: {file_path}")

    def refresh_logs(self):
        self.log_listbox.delete(0, tk.END)
        for log in PLATFORM['logs']:
            if os.path.exists(log):
                self.log_listbox.insert(tk.END, log)
        self.update_status("Logs refreshed")

    def view_log(self):
        sel = self.log_listbox.curselection()
        if not sel:
            messagebox.showwarning("No Selection", "Select a log file")
            return
        log_path = self.log_listbox.get(sel[0])
        self.update_status(f"Loading {log_path}...")
        try:
            with open(log_path, 'r', errors='replace') as f:
                content = f.read()
                self.log_display.delete(1.0, tk.END)
                self.log_display.insert(1.0, content)
                self.update_status(f"Loaded: {log_path} ({content.count(chr(10))} lines)")
        except PermissionError:
            msg = "Run with sudo/admin privileges." if SYSTEM != "Windows" else "Run as Administrator."
            messagebox.showerror("Permission Denied", f"Cannot read {log_path}.\n{msg}")
        except FileNotFoundError:
            messagebox.showerror("Not Found", f"{log_path} does not exist")
        except Exception as e:
            messagebox.showerror("Error", str(e))

    def search_log(self):
        term = self.search_entry.get()
        if not term:
            messagebox.showwarning("No Search", "Enter a search term")
            return
        content = self.log_display.get(1.0, tk.END)
        lines = content.split('\n')
        matches = [(i+1, l) for i, l in enumerate(lines) if term.lower() in l.lower()]
        if matches:
            self.log_display.delete(1.0, tk.END)
            for ln, line in matches[:50]:
                self.log_display.insert(tk.END, f"Line {ln}: {line}\n")
            self.update_status(f"Found {len(matches)} matches")
        else:
            messagebox.showinfo("No Matches", f"No matches for '{term}'")

    def wipe_log(self):
        sel = self.log_listbox.curselection()
        if not sel:
            messagebox.showwarning("No Selection", "Select a log file")
            return
        log_path = self.log_listbox.get(sel[0])
        if not messagebox.askyesno("Confirm", f"Wipe {log_path}?"):
            return
        try:
            with open(log_path, 'w') as f:
                f.write('')
            self.update_status(f"Wiped: {log_path}")
            self.log_display.delete(1.0, tk.END)
            self.log_display.insert(1.0, f"Wiped: {log_path}\n{datetime.now()}")
        except PermissionError:
            msg = "Run with sudo." if SYSTEM != "Windows" else "Run as Administrator."
            messagebox.showerror("Permission Denied", msg)
        except Exception as e:
            messagebox.showerror("Error", str(e))

    def toggle_monitoring(self):
        if self.monitoring:
            self.monitoring = False
            self.monitor_btn.config(text="Start Monitoring", style='Green.TButton')
            self.update_status("Monitoring stopped")
        else:
            sel = self.log_listbox.curselection()
            if not sel:
                messagebox.showwarning("No Selection", "Select a log file")
                return
            log_path = self.log_listbox.get(sel[0])
            self.monitoring = True
            self.monitor_btn.config(text="Stop Monitoring", style='Red.TButton')

            def monitor():
                try:
                    with open(log_path, 'r', errors='replace') as f:
                        f.seek(0, 2)
                        while self.monitoring:
                            line = f.readline()
                            if line:
                                self.log_display.insert(tk.END, line)
                                self.log_display.see(tk.END)
                                for p in ['failed', 'error', 'invalid', 'attack']:
                                    if p in line.lower():
                                        self.log_display.tag_add(
                                            'highlight', "end-2l lineend", tk.END)
                                        break
                                self.log_display.update()
                            time.sleep(0.1)
                except Exception as e:
                    self.root.after(0, lambda: self.update_status(f"Error: {str(e)}"))

            threading.Thread(target=monitor, daemon=True).start()
            self.update_status(f"Monitoring {log_path}...")

    # ==================== SCRIPT ANALYSIS ====================

    def create_script_tab(self):
        tab = ttk.Frame(self.notebook)
        self.notebook.add(tab, text="  Script Analysis  ")

        left_frame = ttk.LabelFrame(tab, text="Script Source", padding=10)
        left_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=5)

        sf = ttk.Frame(left_frame)
        sf.pack(fill=tk.X, pady=5)
        self.script_path_var = tk.StringVar(value="No script selected")
        ttk.Label(sf, textvariable=self.script_path_var, font=('Courier', 9),
                  foreground=COLORS['yellow']).pack(side=tk.LEFT, padx=5)
        ttk.Button(sf, text="Select Script",
                   command=self.select_script).pack(side=tk.RIGHT, padx=2)

        self.script_display = scrolledtext.ScrolledText(
            left_frame, bg=COLORS['bg_dark'], fg=COLORS['text'],
            insertbackground=COLORS['green_light'], wrap=tk.WORD, height=18,
            font=('Courier', 10), relief='flat', padx=10, pady=10)
        self.script_display.pack(fill=tk.BOTH, expand=True, pady=5)

        right_frame = ttk.LabelFrame(tab, text="Analysis Results", padding=10)
        right_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=5)

        bf = ttk.Frame(right_frame)
        bf.pack(fill=tk.X, pady=5)
        ttk.Button(bf, text="Security Scan", style='Red.TButton',
                   command=self.security_scan).pack(side=tk.LEFT, padx=2)
        ttk.Button(bf, text="ShellCheck", style='Blue.TButton',
                   command=self.run_shellcheck).pack(side=tk.LEFT, padx=2)
        ttk.Button(bf, text="Obfuscation", style='Cyan.TButton',
                   command=self.check_obfuscation).pack(side=tk.LEFT, padx=2)
        ttk.Button(bf, text="Score", style='Green.TButton',
                   command=self.score_script).pack(side=tk.LEFT, padx=2)
        ttk.Button(bf, text="Full Report",
                   command=self.full_analysis).pack(side=tk.LEFT, padx=2)

        self.analysis_display = scrolledtext.ScrolledText(
            right_frame, bg=COLORS['bg_dark'], fg=COLORS['text'],
            insertbackground=COLORS['green_light'], wrap=tk.WORD, height=18,
            font=('Courier', 10), relief='flat', padx=10, pady=10)
        self.analysis_display.pack(fill=tk.BOTH, expand=True, pady=5)
        self.analysis_display.tag_config('danger', foreground=COLORS['red_glow'])
        self.analysis_display.tag_config('warning', foreground=COLORS['yellow'])
        self.analysis_display.tag_config('success', foreground=COLORS['green_glow'])
        self.analysis_display.tag_config('info', foreground=COLORS['blue_glow'])

    def select_script(self):
        ft = [("Script files", "*.sh *.py *.pl *.rb *.bat *.ps1"), ("All files", "*.*")]
        fp = filedialog.askopenfilename(title="Select Script", filetypes=ft)
        if fp:
            self.script_path = fp
            self.script_path_var.set(os.path.basename(fp))
            try:
                with open(fp, 'r', errors='replace') as f:
                    self.script_display.delete(1.0, tk.END)
                    self.script_display.insert(1.0, f.read())
                    self.update_status(f"Loaded: {fp}")
            except Exception as e:
                messagebox.showerror("Error", str(e))

    def security_scan(self):
        if not self.script_path:
            messagebox.showwarning("No Script", "Select a script first")
            return
        self.update_status("Scanning...")
        self.analysis_display.delete(1.0, tk.END)
        self.analysis_display.insert(tk.END, "SECURITY SCAN\n", 'info')
        self.analysis_display.insert(tk.END, "="*40 + "\n\n")
        try:
            with open(self.script_path, 'r', errors='replace') as f:
                content = f.read()
        except Exception as e:
            self.analysis_display.insert(tk.END, f"Error: {str(e)}\n", 'danger')
            return

        patterns = {
            'rm -rf /': ('CRITICAL: rm -rf /', 'danger'),
            'rm -rf *': ('HIGH: rm -rf *', 'danger'),
            'dd if=': ('CRITICAL: dd', 'danger'),
            ':(){ :|:& };:': ('CRITICAL: Fork bomb', 'danger'),
            'mkfs': ('HIGH: mkfs', 'danger'),
            'bash -i >& /dev/tcp/': ('CRITICAL: Reverse shell', 'danger'),
            'nc -e': ('CRITICAL: Netcat shell', 'danger'),
            'curl.*|.*sh': ('HIGH: Pipe curl to shell', 'danger'),
            'sudo': ('INFO: sudo', 'info'),
            'chmod 777': ('WARNING: chmod 777', 'warning'),
            'eval': ('WARNING: eval()', 'warning'),
            'Format-Volume': ('CRITICAL: Windows format', 'danger'),
            'Remove-Item -Recurse': ('HIGH: Recursive delete', 'danger'),
            'del /s /q': ('HIGH: Silent delete', 'danger'),
        }
        found = 0
        for pat, (msg, lvl) in patterns.items():
            if pat in content:
                self.analysis_display.insert(tk.END, f"  [{lvl.upper()}] {msg}\n", lvl)
                found += 1

        net = ['curl', 'wget', 'nc', 'ssh', 'Invoke-WebRequest', 'DownloadFile']
        nf = [p for p in net if p in content]
        if nf:
            self.analysis_display.insert(tk.END, f"\n  Network: {', '.join(nf)}\n", 'info')

        self.analysis_display.insert(tk.END, f"\n{'='*40}\n")
        c = 'danger' if found > 3 else ('warning' if found > 0 else 'success')
        self.analysis_display.insert(tk.END, f"Found {found} issues\n", c)
        self.update_status("Scan complete")

    def run_shellcheck(self):
        if not self.script_path:
            messagebox.showwarning("No Script", "Select a script first")
            return
        self.update_status("Running ShellCheck...")
        self.analysis_display.delete(1.0, tk.END)
        self.analysis_display.insert(tk.END, "SHELLCHECK\n", 'info')
        self.analysis_display.insert(tk.END, "="*40 + "\n\n")
        try:
            r = self._run_cmd(['shellcheck', '-f', 'gcc', self.script_path])
            if r and r.stdout:
                self.analysis_display.insert(tk.END, r.stdout)
            if r and r.returncode == 0:
                self.analysis_display.insert(tk.END, "No issues!\n", 'success')
            elif not r:
                self.analysis_display.insert(tk.END,
                    "ShellCheck not available on this platform\n", 'warning')
        except Exception as e:
            self.analysis_display.insert(tk.END, f"Error: {str(e)}\n", 'danger')
        self.update_status("ShellCheck done")

    def check_obfuscation(self):
        if not self.script_path:
            messagebox.showwarning("No Script", "Select a script first")
            return
        self.update_status("Checking obfuscation...")
        self.analysis_display.delete(1.0, tk.END)
        self.analysis_display.insert(tk.END, "OBFUSCATION\n", 'info')
        self.analysis_display.insert(tk.END, "="*40 + "\n\n")
        try:
            with open(self.script_path, 'r', errors='replace') as f:
                content = f.read()
        except Exception as e:
            self.analysis_display.insert(tk.END, f"Error: {str(e)}\n", 'danger')
            return

        obs = {'base64': ('Base64', 'warning'), 'eval': ('eval()', 'danger'),
               'exec': ('exec()', 'warning'), 'openssl enc': ('OpenSSL', 'warning'),
               'FromBase64String': ('Base64 (PS)', 'warning'),
               '[Convert]::FromBase64': ('Base64 (C#)', 'warning')}
        found = 0
        for pat, (msg, lvl) in obs.items():
            if pat in content:
                self.analysis_display.insert(tk.END, f"  [{lvl.upper()}] {msg}\n", lvl)
                found += 1
        if found == 0:
            self.analysis_display.insert(tk.END, "No obfuscation detected\n", 'success')
        self.update_status("Obfuscation check done")

    def score_script(self):
        if not self.script_path:
            messagebox.showwarning("No Script", "Select a script first")
            return
        self.update_status("Scoring...")
        self.analysis_display.delete(1.0, tk.END)
        self.analysis_display.insert(tk.END, "SECURITY SCORE\n", 'info')
        self.analysis_display.insert(tk.END, "="*40 + "\n\n")
        try:
            with open(self.script_path, 'r', errors='replace') as f:
                content = f.read()
        except Exception as e:
            self.analysis_display.insert(tk.END, f"Error: {str(e)}\n", 'danger')
            return

        score = 100
        issues = []
        for p in ['rm -rf /', 'dd if=', ':(){ :|:& };:', 'mkfs',
                  'Format-Volume', 'del /s /q']:
            if p in content:
                score -= 20
                issues.append(('danger', f"CRITICAL: {p}"))
        for p in ['bash -i >& /dev/tcp/', 'nc -e', '/dev/tcp/']:
            if p in content:
                score -= 25
                issues.append(('danger', f"Shell: {p}"))
        for p in ['base64', 'eval', 'openssl enc', 'FromBase64String']:
            if p in content:
                score -= 10
                issues.append(('warning', f"Obfuscation: {p}"))
        score = max(0, min(100, score))

        self.analysis_display.insert(tk.END, f"SCORE: {score}/100\n\n")
        for lvl, issue in issues:
            self.analysis_display.insert(tk.END, f"  - {issue}\n", lvl)
        if not issues:
            self.analysis_display.insert(tk.END, "No issues!\n\n", 'success')

        if score >= 80:
            self.analysis_display.insert(tk.END, "RISK: LOW\n", 'success')
        elif score >= 50:
            self.analysis_display.insert(tk.END, "RISK: MEDIUM\n", 'warning')
        else:
            self.analysis_display.insert(tk.END, "RISK: HIGH!\n", 'danger')
        self.update_status(f"Score: {score}/100")

    def full_analysis(self):
        if not self.script_path:
            messagebox.showwarning("No Script", "Select a script first")
            return
        self.update_status("Full analysis...")
        self.analysis_display.delete(1.0, tk.END)
        for name, func in [("Security Scan", self.security_scan),
                           ("ShellCheck", self.run_shellcheck),
                           ("Obfuscation", self.check_obfuscation),
                           ("Score", self.score_script)]:
            self.analysis_display.insert(tk.END, f"\n{'='*40}\n")
            self.analysis_display.insert(tk.END, f"{name}\n", 'info')
            self.analysis_display.insert(tk.END, f"{'='*40}\n\n")
            func()
            self.root.update_idletasks()
        self.update_status("Full analysis done")

    # ==================== EXECUTION ====================

    def create_execution_tab(self):
        tab = ttk.Frame(self.notebook)
        self.notebook.add(tab, text="  Safe Execution  ")
        mf = ttk.Frame(tab)
        mf.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        tf = ttk.Frame(mf)
        tf.pack(fill=tk.X, pady=5)
        ttk.Label(tf, text="Script:").pack(side=tk.LEFT, padx=5)
        self.exec_entry = tk.Entry(tf, width=50, font=('Courier', 10),
                                   bg=COLORS['bg_card'], fg=COLORS['text'],
                                   insertbackground=COLORS['green_light'])
        self.exec_entry.pack(side=tk.LEFT, padx=5, fill=tk.X, expand=True)
        ttk.Button(tf, text="Browse", command=self.browse_script).pack(side=tk.LEFT, padx=2)

        of = ttk.LabelFrame(mf, text="Options", padding=10)
        of.pack(fill=tk.X, pady=10)
        self.sandbox_var = tk.BooleanVar(value=True)
        ttk.Checkbutton(of, text="Sandbox", variable=self.sandbox_var).pack(side=tk.LEFT, padx=10)
        self.limit_var = tk.BooleanVar(value=True)
        ttk.Checkbutton(of, text="Timeout (30s)", variable=self.limit_var).pack(side=tk.LEFT, padx=10)

        ef = ttk.Frame(mf)
        ef.pack(fill=tk.X, pady=10)
        ttk.Button(ef, text="Pre-Analyze", style='Cyan.TButton',
                   command=self.pre_analyze).pack(side=tk.LEFT, padx=5)
        ttk.Button(ef, text="Run Sandbox", style='Green.TButton',
                   command=self.run_sandbox).pack(side=tk.LEFT, padx=5)
        ttk.Button(ef, text="Run Real", style='Red.TButton',
                   command=self.run_real).pack(side=tk.LEFT, padx=5)
        ttk.Button(ef, text="Clean", command=self.clean_sandbox).pack(side=tk.RIGHT, padx=5)

        of2 = ttk.LabelFrame(mf, text="Output", padding=10)
        of2.pack(fill=tk.BOTH, expand=True, pady=10)
        self.exec_output = scrolledtext.ScrolledText(
            of2, bg=COLORS['bg_dark'], fg=COLORS['text'],
            insertbackground=COLORS['green_light'], wrap=tk.WORD, height=15,
            font=('Courier', 10), relief='flat', padx=10, pady=10)
        self.exec_output.pack(fill=tk.BOTH, expand=True)

    def browse_script(self):
        ft = [("Scripts", "*.sh *.py *.pl *.rb *.bat *.ps1"), ("All", "*.*")]
        fp = filedialog.askopenfilename(title="Select Script", filetypes=ft)
        if fp:
            self.exec_entry.delete(0, tk.END)
            self.exec_entry.insert(0, fp)
            self.script_path = fp

    def pre_analyze(self):
        sp = self.exec_entry.get()
        if not sp or not os.path.exists(sp):
            messagebox.showwarning("No Script", "Select a valid script")
            return
        self.update_status("Analyzing...")
        self.exec_output.delete(1.0, tk.END)
        self.exec_output.insert(tk.END, "PRE-ANALYSIS\n", 'info')
        self.exec_output.insert(tk.END, "="*40 + "\n\n")
        try:
            st = os.stat(sp)
            self.exec_output.insert(tk.END, f"File: {sp}\n")
            self.exec_output.insert(tk.END, f"Size: {st.st_size:,} bytes\n")
            self.exec_output.insert(tk.END, f"Modified: {datetime.fromtimestamp(st.st_mtime)}\n\n")
        except Exception as e:
            self.exec_output.insert(tk.END, f"Error: {str(e)}\n", 'danger')
            return

        try:
            with open(sp, 'r', errors='replace') as f:
                content = f.read()
        except Exception as e:
            self.exec_output.insert(tk.END, f"Error: {str(e)}\n", 'danger')
            return

        danger = {'sudo': 'Privilege escalation', 'rm -rf': 'Recursive delete',
                  'dd if=': 'Disk ops', 'chmod 777': 'World-writable',
                  'Format-Volume': 'Windows format', 'del /s': 'Silent delete'}
        found = [f"  - {d}: {p}" for p, d in danger.items() if p in content]
        if found:
            self.exec_output.insert(tk.END, "DANGEROUS:\n", 'danger')
            self.exec_output.insert(tk.END, "\n".join(found) + "\n\n", 'warning')
        else:
            self.exec_output.insert(tk.END, "No dangerous patterns\n\n", 'success')
        self.update_status("Pre-analysis done")

    def run_sandbox(self):
        sp = self.exec_entry.get()
        if not sp or not os.path.exists(sp):
            messagebox.showwarning("No Script", "Select a valid script")
            return
        self.update_status("Setting up sandbox...")
        self.exec_output.delete(1.0, tk.END)
        self.exec_output.insert(tk.END, "SANDBOX EXECUTION\n", 'info')
        self.exec_output.insert(tk.END, "="*40 + "\n\n")
        try:
            sandbox_dir = tempfile.mkdtemp(prefix="cybersuite_", dir=SANDBOX_BASE)
            self.current_sandbox = sandbox_dir
        except Exception as e:
            messagebox.showerror("Error", f"Sandbox: {str(e)}")
            return

        sn = os.path.basename(sp)
        ss = os.path.join(sandbox_dir, sn)
        try:
            shutil.copy2(sp, ss)
            if SYSTEM != "Windows":
                os.chmod(ss, 0o755)
        except Exception as e:
            self.exec_output.insert(tk.END, f"Copy error: {str(e)}\n", 'danger')
            return

        self.exec_output.insert(tk.END, f"Sandbox: {sandbox_dir}\n")
        self.exec_output.insert(tk.END, f"Script: {ss}\n\n")
        try:
            timeout = 30 if self.limit_var.get() else None
            ext = os.path.splitext(sp)[1].lower()
            if ext == '.py':
                cmd = ['python3', ss]
            elif ext == '.ps1':
                cmd = ['powershell', '-ExecutionPolicy', 'Bypass', '-File', ss]
            elif ext == '.bat':
                cmd = ['cmd', '/c', ss]
            else:
                cmd = [PLATFORM['shell'], ss]

            self.exec_output.insert(tk.END, f"Running: {' '.join(cmd)}\n")
            self.exec_output.insert(tk.END, "-"*40 + "\n")
            self.exec_output.update()
            self.update_status("Executing...")
            r = subprocess.run(cmd, capture_output=True, text=True,
                              timeout=timeout, cwd=sandbox_dir)
            self.exec_output.insert(tk.END, r.stdout)
            if r.stderr:
                self.exec_output.insert(tk.END, f"\nSTDERR:\n{r.stderr}", 'warning')
            self.exec_output.insert(tk.END, f"\n{'='*40}\n")
            c = 'success' if r.returncode == 0 else 'danger'
            self.exec_output.insert(tk.END, f"Exit: {r.returncode}\n", c)
        except subprocess.TimeoutExpired:
            self.exec_output.insert(tk.END, "\nTIMEOUT!\n", 'danger')
        except Exception as e:
            self.exec_output.insert(tk.END, f"\nError: {str(e)}\n", 'danger')
        self.update_status("Sandbox done")

    def run_real(self):
        sp = self.exec_entry.get()
        if not sp or not os.path.exists(sp):
            messagebox.showwarning("No Script", "Select a valid script")
            return
        if not messagebox.askyesno("WARNING", "Run with REAL system access?\nThis could DAMAGE your system!"):
            return
        if not messagebox.askyesno("Confirm", "LAST chance. Continue?"):
            return
        self.update_status("Running (REAL)...")
        self.exec_output.delete(1.0, tk.END)
        self.exec_output.insert(tk.END, "REAL EXECUTION\n", 'danger')
        self.exec_output.insert(tk.END, "="*40 + "\n\n")
        try:
            ext = os.path.splitext(sp)[1].lower()
            if ext == '.py':
                cmd = ['python3', sp]
            elif ext == '.ps1':
                cmd = ['powershell', '-ExecutionPolicy', 'Bypass', '-File', sp]
            elif ext == '.bat':
                cmd = ['cmd', '/c', sp]
            else:
                cmd = [PLATFORM['shell'], sp]
            r = subprocess.run(cmd, capture_output=True, text=True)
            self.exec_output.insert(tk.END, r.stdout)
            if r.stderr:
                self.exec_output.insert(tk.END, f"\nSTDERR:\n{r.stderr}", 'warning')
            c = 'success' if r.returncode == 0 else 'danger'
            self.exec_output.insert(tk.END, f"\nExit: {r.returncode}\n", c)
        except Exception as e:
            self.exec_output.insert(tk.END, f"\nError: {str(e)}\n", 'danger')
        self.update_status("Real execution done")

    def clean_sandbox(self):
        if self.current_sandbox and os.path.exists(self.current_sandbox):
            try:
                shutil.rmtree(self.current_sandbox)
                self.current_sandbox = None
                self.update_status("Sandbox cleaned")
            except Exception as e:
                messagebox.showerror("Error", str(e))
        else:
            self.update_status("No sandbox")

    # ==================== PROCESS MANAGEMENT ====================

    def create_process_tab(self):
        tab = ttk.Frame(self.notebook)
        self.notebook.add(tab, text="  Processes  ")
        mf = ttk.Frame(tab)
        mf.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        cf = ttk.Frame(mf)
        cf.pack(fill=tk.X, pady=5)
        ttk.Button(cf, text="Refresh", command=self.refresh_processes).pack(side=tk.LEFT, padx=5)
        ttk.Button(cf, text="Suspicious", style='Red.TButton',
                   command=self.find_suspicious).pack(side=tk.LEFT, padx=5)
        ttk.Button(cf, text="Kill", style='Red.TButton',
                   command=self.kill_process).pack(side=tk.LEFT, padx=5)
        ttk.Button(cf, text="Network", style='Blue.TButton',
                   command=self.show_network).pack(side=tk.LEFT, padx=5)

        pf = ttk.LabelFrame(mf, text="Processes", padding=10)
        pf.pack(fill=tk.BOTH, expand=True, pady=5)
        cols = ('PID', 'User', 'CPU%', 'MEM%', 'Command')
        self.ptree = ttk.Treeview(pf, columns=cols, show='headings', height=15)
        for c in cols:
            self.ptree.heading(c, text=c)
            self.ptree.column(c, width=100)
        sb = ttk.Scrollbar(pf, orient=tk.VERTICAL, command=self.ptree.yview)
        self.ptree.configure(yscrollcommand=sb.set)
        self.ptree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        sb.pack(side=tk.RIGHT, fill=tk.Y)

        df = ttk.LabelFrame(mf, text="Details", padding=10)
        df.pack(fill=tk.X, pady=5)
        self.detail = scrolledtext.ScrolledText(
            df, bg=COLORS['bg_dark'], fg=COLORS['text'],
            insertbackground=COLORS['green_light'], wrap=tk.WORD, height=8,
            font=('Courier', 10), relief='flat', padx=10, pady=10)
        self.detail.pack(fill=tk.X, expand=True)
        self.ptree.bind('<<TreeviewSelect>>', self.show_process_details)
        self.refresh_processes()

    def refresh_processes(self):
        self.update_status("Loading processes...")
        for item in self.ptree.get_children():
            self.ptree.delete(item)
        try:
            if SYSTEM == "Windows":
                r = self._run_cmd(['tasklist', '/FO', 'CSV'])
                if r and r.stdout:
                    lines = r.stdout.strip().split('\n')[1:]
                    for line in lines:
                        parts = line.strip().split('","')
                        if len(parts) >= 5:
                            self.ptree.insert('', 'end', values=(
                                parts[1].strip('"'), parts[0].strip('"'),
                                '', '', parts[-1].strip('"')[:60]))
            else:
                r = self._run_cmd(PLATFORM['process_cmd'])
                if r and r.stdout:
                    for line in r.stdout.split('\n')[:60]:
                        if line.strip():
                            parts = line.split(None, 10)
                            if len(parts) >= 11:
                                self.ptree.insert('', 'end', values=(
                                    parts[1], parts[0], parts[2],
                                    parts[3], parts[10]))
            self.update_status(f"Loaded {len(self.ptree.get_children())} processes")
        except Exception as e:
            self.update_status(f"Error: {str(e)}")

    def show_process_details(self, event):
        sel = self.ptree.selection()
        if not sel:
            return
        vals = self.ptree.item(sel[0])['values']
        if not vals:
            return
        pid = str(vals[0])
        self.detail.delete(1.0, tk.END)
        self.detail.insert(tk.END, f"PID {pid}\n", 'info')
        self.detail.insert(tk.END, "="*40 + "\n\n")
        try:
            if SYSTEM == "Windows":
                r = self._run_cmd(['tasklist', '/FI', f'PID eq {pid}', '/FO', 'LIST'])
                if r:
                    self.detail.insert(tk.END, r.stdout)
            else:
                r = self._run_cmd(['ps', '-p', pid, '-o', 'pid,ppid,user,%cpu,%mem,cmd'])
                if r:
                    self.detail.insert(tk.END, r.stdout + "\n")
                if PLATFORM['lsof_pid']:
                    r = self._run_cmd(PLATFORM['lsof_pid'](pid))
                    if r and r.stdout:
                        self.detail.insert(tk.END,
                            "Files:\n" + '\n'.join(r.stdout.split('\n')[:5]) + "\n")
        except PermissionError:
            self.detail.insert(tk.END, "Need elevated privileges\n", 'danger')
        except Exception as e:
            self.detail.insert(tk.END, f"Error: {str(e)}\n", 'danger')

    def find_suspicious(self):
        self.update_status("Scanning...")
        self.detail.delete(1.0, tk.END)
        self.detail.insert(tk.END, "SUSPICIOUS\n", 'info')
        self.detail.insert(tk.END, "="*40 + "\n\n")
        try:
            if SYSTEM == "Windows":
                r = self._run_cmd(['tasklist', '/FI', 'STATUS eq RUNNING', '/FO', 'CSV'])
                if r:
                    self.detail.insert(tk.END, r.stdout[:800])
            else:
                r = self._run_cmd('ps aux | grep -E "/tmp|/dev/shm" | grep -v grep',
                                  shell=True)
                if r and r.stdout.strip():
                    self.detail.insert(tk.END, "From /tmp:\n", 'warning')
                    self.detail.insert(tk.END, r.stdout[:500], 'warning')
                else:
                    self.detail.insert(tk.END, "No suspicious found\n", 'success')
        except Exception as e:
            self.detail.insert(tk.END, f"Error: {str(e)}\n", 'danger')
        self.update_status("Scan done")

    def kill_process(self):
        sel = self.ptree.selection()
        if not sel:
            messagebox.showwarning("No Selection", "Select a process")
            return
        vals = self.ptree.item(sel[0])['values']
        if not vals:
            return
        pid = str(vals[0])
        if not messagebox.askyesno("Kill", f"Kill PID {pid}?"):
            return
        try:
            cmd = PLATFORM['kill_cmd'](pid)
            self._run_cmd(cmd)
            messagebox.showinfo("Done", f"Killed PID {pid}")
            self.refresh_processes()
        except Exception as e:
            messagebox.showerror("Error", str(e))

    def show_network(self):
        self.update_status("Loading network...")
        self.detail.delete(1.0, tk.END)
        self.detail.insert(tk.END, "NETWORK\n", 'info')
        self.detail.insert(tk.END, "="*40 + "\n\n")
        try:
            r = self._run_cmd(PLATFORM['network_cmd'])
            if r and r.stdout:
                self.detail.insert(tk.END, r.stdout[:1500])
        except Exception as e:
            self.detail.insert(tk.END, f"Error: {str(e)}\n", 'danger')
        self.update_status("Network displayed")

    # ==================== DASHBOARD ====================

    def create_dashboard_tab(self):
        tab = ttk.Frame(self.notebook)
        self.notebook.add(tab, text="  Dashboard  ")
        mf = ttk.Frame(tab)
        mf.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)

        hf = ttk.Frame(mf)
        hf.pack(fill=tk.X, pady=(0, 10))
        self.animated_logo = AnimatedLogo(hf, size=150)
        self.animated_logo.pack(side=tk.LEFT, padx=(0, 20))
        tf = ttk.Frame(hf)
        tf.pack(side=tk.LEFT, fill=tk.Y, anchor='w')
        ttk.Label(tf, text=APP_NAME, style='Title.TLabel').pack(anchor='w')
        ttk.Label(tf, text=f"v{APP_VERSION} | {PLATFORM['name']} | {APP_AUTHOR}",
                  style='Subtitle.TLabel').pack(anchor='w')
        ttk.Label(tf, text="Advanced Security Toolkit",
                  style='Subtitle.TLabel').pack(anchor='w')

        si = ttk.LabelFrame(mf, text="System", padding=10)
        si.pack(fill=tk.X, pady=5)
        uname = os.uname() if SYSTEM != "Windows" else None
        try:
            user = os.getlogin()
        except Exception:
            user = os.environ.get('USER', os.environ.get('USERNAME', 'unknown'))

        if SYSTEM == "Windows":
            sys_text = f"  OS: Windows {platform.release()} | User: {user} | Date: {datetime.now():%Y-%m-%d %H:%M}"
        elif uname:
            sys_text = f"  Host: {uname.nodename} | OS: {uname.sysname} {uname.release} | User: {user} | Date: {datetime.now():%Y-%m-%d %H:%M}"
        else:
            sys_text = f"  OS: {SYSTEM} | User: {user} | Date: {datetime.now():%Y-%m-%d %H:%M}"
        ttk.Label(si, text=sys_text, font=('Courier', 9)).pack(anchor='w')

        qf = ttk.LabelFrame(mf, text="Quick Actions", padding=10)
        qf.pack(fill=tk.X, pady=5)
        qb = ttk.Frame(qf)
        qb.pack(fill=tk.X)
        ttk.Button(qb, text="Wipe Logs", style='Red.TButton',
                   command=self.quick_wipe_logs).pack(side=tk.LEFT, padx=5)
        ttk.Button(qb, text="Audit", style='Green.TButton',
                   command=self.run_audit).pack(side=tk.LEFT, padx=5)
        ttk.Button(qb, text="SUID/Perms", style='Blue.TButton',
                   command=self.find_suid).pack(side=tk.LEFT, padx=5)
        ttk.Button(qb, text="Tools", style='Cyan.TButton',
                   command=self.check_system).pack(side=tk.LEFT, padx=5)

        self.dash_out = scrolledtext.ScrolledText(
            mf, bg=COLORS['bg_dark'], fg=COLORS['text'],
            insertbackground=COLORS['green_light'], wrap=tk.WORD, height=8,
            font=('Courier', 10), relief='flat', padx=10, pady=10)
        self.dash_out.pack(fill=tk.BOTH, expand=True, pady=5)
        self.dash_out.tag_config('danger', foreground=COLORS['red_glow'])
        self.dash_out.tag_config('warning', foreground=COLORS['yellow'])
        self.dash_out.tag_config('success', foreground=COLORS['green_glow'])
        self.dash_out.tag_config('info', foreground=COLORS['blue_glow'])

    def quick_wipe_logs(self):
        if not messagebox.askyesno("Confirm", "Wipe ALL logs?"):
            return
        self.update_status("Wiping...")
        self.dash_out.delete(1.0, tk.END)
        self.dash_out.insert(tk.END, "WIPING LOGS\n", 'danger')
        self.dash_out.insert(tk.END, "="*40 + "\n\n")
        for log in PLATFORM['logs']:
            if os.path.exists(log):
                try:
                    with open(log, 'w') as f:
                        f.write('')
                    self.dash_out.insert(tk.END, f"Wiped: {log}\n", 'success')
                except PermissionError:
                    self.dash_out.insert(tk.END, f"Permission denied: {log}\n", 'danger')
                except Exception:
                    self.dash_out.insert(tk.END, f"Failed: {log}\n", 'warning')
        self.update_status("Logs wiped")

    def run_audit(self):
        self.update_status("Auditing...")
        self.dash_out.delete(1.0, tk.END)
        self.dash_out.insert(tk.END, "SECURITY AUDIT\n", 'info')
        self.dash_out.insert(tk.END, "="*40 + "\n\n")
        try:
            if SYSTEM == "Windows":
                r = self._run_cmd(['dir', 'C:\\', '/S', '/B'])
                if r:
                    self.dash_out.insert(tk.END, "Windows audit complete\n", 'info')
            else:
                r = self._run_cmd(['find', '/', '-perm', '-4000', '-type', 'f'],
                                  timeout=10)
                if r:
                    files = [f for f in r.stdout.split('\n') if f.strip()][:10]
                    self.dash_out.insert(tk.END,
                        f"SUID Files ({len(files)} shown):\n", 'info')
                    for f in files:
                        self.dash_out.insert(tk.END, f"  {f}\n")
        except subprocess.TimeoutExpired:
            self.dash_out.insert(tk.END, "Scan timed out\n", 'warning')
        except Exception as e:
            self.dash_out.insert(tk.END, f"Error: {str(e)}\n", 'danger')
        self.dash_out.insert(tk.END, "\nAudit complete!\n", 'success')
        self.update_status("Audit done")

    def find_suid(self):
        self.update_status("Scanning...")
        self.dash_out.delete(1.0, tk.END)
        self.dash_out.insert(tk.END, "FILE PERMISSIONS\n", 'info')
        self.dash_out.insert(tk.END, "="*40 + "\n\n")
        try:
            if SYSTEM == "Windows":
                self.dash_out.insert(tk.END,
                    "SUID check not available on Windows\n", 'warning')
            else:
                r = self._run_cmd(['find', '/', '-perm', '-4000', '-type', 'f', '-ls'],
                                  timeout=15)
                if r:
                    self.dash_out.insert(tk.END, r.stdout[:1500])
                    count = len([f for f in r.stdout.split('\n') if f.strip()])
                    self.dash_out.insert(tk.END, f"\nFound {count}\n", 'info')
        except subprocess.TimeoutExpired:
            self.dash_out.insert(tk.END, "Timed out\n", 'warning')
        except Exception as e:
            self.dash_out.insert(tk.END, f"Error: {str(e)}\n", 'danger')
        self.update_status("Done")

    def check_system(self):
        self.update_status("Checking tools...")
        self.dash_out.delete(1.0, tk.END)
        self.dash_out.insert(tk.END, f"TOOLS ({PLATFORM['name']})\n", 'info')
        self.dash_out.insert(tk.END, "="*40 + "\n\n")

        if SYSTEM == "Windows":
            tools = [('python', 'Python'), ('pip', 'pip'), ('git', 'Git'),
                     ('docker', 'Docker'), ('nmap', 'Nmap')]
        elif SYSTEM == "Darwin":
            tools = [('shellcheck', 'ShellCheck'), ('nmap', 'Nmap'),
                     ('brew', 'Homebrew'), ('python3', 'Python3'),
                     ('git', 'Git'), ('docker', 'Docker')]
        else:
            tools = [('shellcheck', 'ShellCheck'), ('nmap', 'Nmap'),
                     ('nikto', 'Nikto'), ('sqlmap', 'SQLMap'),
                     ('hydra', 'Hydra'), ('john', 'John'),
                     ('hashcat', 'Hashcat'), ('metasploit', 'Metasploit')]

        for cmd, name in tools:
            try:
                r = subprocess.run(['which' if SYSTEM != "Windows" else 'where', cmd],
                                  capture_output=True, text=True)
                if r.returncode == 0:
                    self.dash_out.insert(tk.END, f"  [OK] {name}\n", 'success')
                else:
                    self.dash_out.insert(tk.END, f"  [--] {name}\n", 'warning')
            except Exception:
                self.dash_out.insert(tk.END, f"  [--] {name}\n", 'warning')
        self.update_status("Tools checked")


def main():
    root = tk.Tk()
    CyberSuitePro(root)
    root.mainloop()


if __name__ == "__main__":
    main()
