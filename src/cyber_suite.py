#!/usr/bin/env python3
"""
Cyber Suite Pro v2.0
Advanced Security Toolkit for Kali Linux
Author: Sifuna Codex (SC)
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
import math
from datetime import datetime


SANDBOX_BASE = "/opt/cyber-suite-pro/sandbox"
APP_NAME = "Cyber Suite Pro"
APP_VERSION = "2.0"
APP_AUTHOR = "Sifuna Codex"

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


def require_root(func):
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


class AnimatedLogo(tk.Canvas):
    """Custom canvas-animated shield logo with scanning effect."""

    def __init__(self, parent, size=200, **kwargs):
        super().__init__(parent, width=size, height=size,
                         bg=COLORS['bg_dark'], highlightthickness=0, **kwargs)
        self.size = size
        self.center_x = size // 2
        self.center_y = size // 2
        self.scan_angle = 0
        self.pulse_radius = 0
        self.pulse_alpha = 1.0
        self.circuit_offset = 0
        self.scan_active = True
        self.glow_intensity = 0
        self.shield_points = self._calculate_shield()
        self._start_animation()

    def _calculate_shield(self):
        cx, cy = self.center_x, self.center_y
        s = self.size * 0.35
        return [
            cx, cy - s,
            cx + s * 0.8, cy - s * 0.5,
            cx + s * 0.7, cy + s * 0.3,
            cx, cy + s,
            cx - s * 0.7, cy + s * 0.3,
            cx - s * 0.8, cy - s * 0.5,
        ]

    def _start_animation(self):
        self._animate_scan()
        self._animate_pulse()
        self._animate_circuit()

    def _animate_scan(self):
        if not self.scan_active:
            return
        self.scan_angle = (self.scan_angle + 3) % 360
        self._draw_frame()
        self.after(30, self._animate_scan)

    def _animate_pulse(self):
        self.pulse_radius = (self.pulse_radius + 0.8) % (self.size * 0.4)
        self.pulse_alpha = max(0, 1 - (self.pulse_radius / (self.size * 0.4)))
        self.after(50, self._animate_pulse)

    def _animate_circuit(self):
        self.circuit_offset = (self.circuit_offset + 1) % 20
        self.glow_intensity = abs(math.sin(time.time() * 2))
        self.after(100, self._animate_circuit)

    def _draw_frame(self):
        self.delete("all")
        cx, cy = self.center_x, self.center_y

        # Outer glow ring
        for i in range(3):
            r = self.size * 0.42 + i * 3
            alpha = 0.3 - i * 0.1
            color = self._blend_color(COLORS['bg_dark'], COLORS['cyan'], alpha)
            self.create_oval(cx - r, cy - r, cx + r, cy + r,
                             outline=color, width=1)

        # Scanning sweep
        sweep_color = self._blend_color(COLORS['green_dark'], COLORS['green_glow'],
                                        self.glow_intensity * 0.4)
        angle_rad = math.radians(self.scan_angle)
        sweep_len = self.size * 0.38
        sx = cx + sweep_len * math.cos(angle_rad)
        sy = cy + sweep_len * math.sin(angle_rad)
        self.create_line(cx, cy, sx, sy,
                         fill=COLORS['green_light'], width=2)

        # Scan arc
        arc_color = self._blend_color(COLORS['green_dark'], COLORS['green'],
                                      self.glow_intensity * 0.6)
        self.create_arc(cx - sweep_len, cy - sweep_len,
                        cx + sweep_len, cy + sweep_len,
                        start=self.scan_angle - 30, extent=30,
                        outline=arc_color, width=2, style='arc')

        # Pulse ring
        if self.pulse_alpha > 0.05:
            pr = self.size * 0.2 + self.pulse_radius
            pulse_color = self._blend_color(COLORS['bg_dark'],
                                            COLORS['green_glow'],
                                            self.pulse_alpha * 0.3)
            self.create_oval(cx - pr, cy - pr, cx + pr, cy + pr,
                             outline=pulse_color, width=1)

        # Shield fill
        self.create_polygon(self.shield_points,
                           fill=COLORS['green_dark'],
                           outline=COLORS['green'],
                           width=2, smooth=False)

        # Shield inner glow
        inner_scale = 0.7
        inner_points = []
        for i in range(0, len(self.shield_points), 2):
            ix = cx + (self.shield_points[i] - cx) * inner_scale
            iy = cy + (self.shield_points[i+1] - cy) * inner_scale
            inner_points.extend([ix, iy])
        self.create_polygon(inner_points,
                           fill='', outline=COLORS['green_light'],
                           width=1, smooth=False)

        # Keyhole
        kr = self.size * 0.06
        self.create_oval(cx - kr, cy - kr * 0.5, cx + kr, cy + kr * 1.5,
                         fill=COLORS['bg_dark'], outline=COLORS['green_glow'],
                         width=1)
        self.create_rectangle(cx - kr * 0.3, cy + kr * 1.2,
                              cx + kr * 0.3, cy + kr * 2.5,
                              fill=COLORS['bg_dark'], outline=COLORS['green_glow'],
                              width=1)

        # Circuit lines
        self._draw_circuit_lines()

        # Corner brackets
        bracket_size = self.size * 0.08
        bracket_color = COLORS['green_light']
        # Top-left
        self.create_line(5, 5, 5 + bracket_size, 5, fill=bracket_color, width=2)
        self.create_line(5, 5, 5, 5 + bracket_size, fill=bracket_color, width=2)
        # Top-right
        self.create_line(self.size - 5, 5, self.size - 5 - bracket_size, 5,
                         fill=bracket_color, width=2)
        self.create_line(self.size - 5, 5, self.size - 5, 5 + bracket_size,
                         fill=bracket_color, width=2)
        # Bottom-left
        self.create_line(5, self.size - 5, 5 + bracket_size, self.size - 5,
                         fill=bracket_color, width=2)
        self.create_line(5, self.size - 5, 5, self.size - 5 - bracket_size,
                         fill=bracket_color, width=2)
        # Bottom-right
        self.create_line(self.size - 5, self.size - 5,
                         self.size - 5 - bracket_size, self.size - 5,
                         fill=bracket_color, width=2)
        self.create_line(self.size - 5, self.size - 5,
                         self.size - 5, self.size - 5 - bracket_size,
                         fill=bracket_color, width=2)

    def _draw_circuit_lines(self):
        cx, cy = self.center_x, self.center_y
        offset = self.circuit_offset

        # Horizontal circuit lines
        for i in range(-2, 3):
            y = cy + i * 15
            x_start = cx - self.size * 0.45
            x_end = cx + self.size * 0.45

            # Only draw outside shield area
            segments = [
                (x_start, x_start + 20),
                (x_end - 20, x_end)
            ]
            for x1, x2 in segments:
                if x2 > x_start and x1 < x_end:
                    dash_offset = (offset * 3) % 20
                    color = COLORS['green'] if i % 2 == 0 else COLORS['blue']
                    self.create_line(x1 + dash_offset, y, x2, y,
                                     fill=color, width=1, dash=(3, 7))

        # Small circuit nodes
        node_positions = [
            (cx - 60, cy - 40), (cx + 60, cy - 40),
            (cx - 60, cy + 40), (cx + 60, cy + 40),
            (cx - 40, cy - 60), (cx + 40, cy - 60),
        ]
        for nx, ny in node_positions:
            nr = 2 + self.glow_intensity
            self.create_oval(nx - nr, ny - nr, nx + nr, ny + nr,
                             fill=COLORS['cyan_glow'], outline='')

    def _blend_color(self, c1, c2, t):
        t = max(0, min(1, t))
        r1, g1, b1 = int(c1[1:3], 16), int(c1[3:5], 16), int(c1[5:7], 16)
        r2, g2, b2 = int(c2[1:3], 16), int(c2[3:5], 16), int(c2[5:7], 16)
        r = int(r1 + (r2 - r1) * t)
        g = int(g1 + (g2 - g1) * t)
        b = int(b1 + (b2 - b1) * t)
        return f'#{r:02x}{g:02x}{b:02x}'

    def stop(self):
        self.scan_active = False


class CyberSuitePro:
    def __init__(self, root):
        self.root = root
        self.root.title(f"{APP_NAME} v{APP_VERSION}")
        self.root.geometry("1200x700")
        self.root.configure(bg=COLORS['bg_dark'])

        try:
            self.root.iconbitmap('assets/icon.ico')
        except Exception:
            pass

        self.main_frame = ttk.Frame(root, padding="5")
        self.main_frame.pack(fill=tk.BOTH, expand=True)

        self.status_bar = ttk.Label(root, text="Ready",
                                    relief=tk.SUNKEN, anchor=tk.W)
        self.status_bar.pack(side=tk.BOTTOM, fill=tk.X)

        self.notebook = ttk.Notebook(self.main_frame)
        self.notebook.pack(fill=tk.BOTH, expand=True)

        self.monitoring = False
        self.script_path = None
        self.current_sandbox = None
        self.animated_logo = None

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

        bg = COLORS['bg_dark']
        fg = COLORS['text']
        accent = COLORS['green_light']
        card = COLORS['bg_card']

        style.configure('TNotebook', background=bg, borderwidth=0)
        style.configure('TNotebook.Tab', background=card, foreground=fg,
                        padding=[14, 7], font=('Segoe UI', 10, 'bold'))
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
                        foreground=fg, font=('Segoe UI', 10),
                        padding=[10, 5])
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
                        foreground=accent,
                        font=('Segoe UI', 10, 'bold'))

        style.configure('Treeview', background=COLORS['bg_card'],
                        foreground=fg, fieldbackground=COLORS['bg_card'],
                        font=('Courier', 9), rowheight=25)
        style.configure('Treeview.Heading', background=COLORS['bg_hover'],
                        foreground=fg, font=('Segoe UI', 10, 'bold'))
        style.map('Treeview',
                  background=[('selected', COLORS['green_dark'])],
                  foreground=[('selected', COLORS['green_glow'])])

        style.configure('Status.TLabel', background=COLORS['bg_card'],
                        foreground=COLORS['text_dim'],
                        font=('Segoe UI', 9))

    def update_status(self, text, color=None):
        self.status_bar.config(text=text,
                               background=COLORS['bg_card'],
                               foreground=color or COLORS['text_dim'])
        self.root.update_idletasks()

    # ==================== LOG MANAGEMENT TAB ====================

    def create_log_tab(self):
        tab = ttk.Frame(self.notebook)
        self.notebook.add(tab, text="  Log Management  ")

        left_frame = ttk.LabelFrame(tab, text="Log Files", padding=10)
        left_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=5)

        self.log_listbox = tk.Listbox(left_frame, bg=COLORS['bg_card'],
                                      fg=COLORS['text'],
                                      selectmode=tk.SINGLE, height=15,
                                      font=('Courier', 10), relief='flat',
                                      highlightthickness=1,
                                      highlightcolor=COLORS['green_light'],
                                      selectbackground=COLORS['green_dark'],
                                      selectforeground=COLORS['green_glow'])
        self.log_listbox.pack(fill=tk.BOTH, expand=True, pady=5)

        common_logs = [
            '/var/log/auth.log', '/var/log/syslog', '/var/log/kern.log',
            '/var/log/dpkg.log', '/var/log/apache2/access.log',
            '/var/log/apache2/error.log', '/var/log/nginx/access.log',
            '/var/log/nginx/error.log', '/var/log/mysql/mysql.log',
            '/var/log/wtmp', '/var/log/btmp', '/var/log/faillog',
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
            font=('Courier', 10), relief='flat', padx=10, pady=10
        )
        self.log_display.pack(fill=tk.BOTH, expand=True, pady=5)

        self.log_display.tag_config('highlight',
                                   background=COLORS['red'],
                                   foreground=COLORS['text_bright'])
        self.log_display.tag_config('success',
                                   background=COLORS['green'],
                                   foreground=COLORS['text_bright'])
        self.log_display.tag_config('warning',
                                   background=COLORS['yellow'],
                                   foreground=COLORS['bg_dark'])

        search_frame = ttk.Frame(right_frame)
        search_frame.pack(fill=tk.X, pady=5)
        ttk.Label(search_frame, text="Search:").pack(side=tk.LEFT, padx=2)
        self.search_entry = ttk.Entry(search_frame, width=30,
                                      font=('Courier', 10),
                                      bg=COLORS['bg_card'],
                                      fg=COLORS['text'],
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
            self.update_status(f"Added log: {file_path}")

    def refresh_logs(self):
        self.log_listbox.delete(0, tk.END)
        common_logs = ['/var/log/auth.log', '/var/log/syslog',
                      '/var/log/kern.log', '/var/log/dpkg.log']
        for log in common_logs:
            if os.path.exists(log):
                self.log_listbox.insert(tk.END, log)
        self.update_status("Logs refreshed")

    def wipe_log(self):
        selection = self.log_listbox.curselection()
        if not selection:
            messagebox.showwarning("No Selection", "Please select a log file")
            return
        log_path = self.log_listbox.get(selection[0])
        if not messagebox.askyesno("Confirm Wipe",
            f"Wipe {log_path}?\n\nThis is IRREVERSIBLE!"):
            return
        try:
            with open(log_path, 'w') as f:
                f.write('')
            self.update_status(f"Wiped: {log_path}")
            self.log_display.delete(1.0, tk.END)
            self.log_display.insert(1.0,
                f"Log wiped: {log_path}\nTimestamp: {datetime.now()}")
        except PermissionError:
            messagebox.showerror("Permission Denied",
                f"Cannot wipe {log_path}.\nRun with: sudo cyber-suite")
        except Exception as e:
            messagebox.showerror("Error", f"Error: {str(e)}")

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
            messagebox.showerror("Permission Denied",
                f"Cannot read {log_path}.\n\nRun with: sudo cyber-suite")
        except FileNotFoundError:
            messagebox.showerror("File Not Found", f"{log_path} does not exist.")
        except Exception as e:
            messagebox.showerror("Error", f"Error: {str(e)}")

    def search_log(self):
        search_term = self.search_entry.get()
        if not search_term:
            messagebox.showwarning("No Search Term", "Enter a search term")
            return
        content = self.log_display.get(1.0, tk.END)
        lines = content.split('\n')
        matches = [(i+1, l) for i, l in enumerate(lines)
                   if search_term.lower() in l.lower()]
        if matches:
            self.log_display.delete(1.0, tk.END)
            for ln, line in matches[:50]:
                self.log_display.insert(tk.END, f"Line {ln}: {line}\n")
            self.update_status(f"Found {len(matches)} matches")
        else:
            messagebox.showinfo("No Matches", f"No matches for '{search_term}'")

    def toggle_monitoring(self):
        if self.monitoring:
            self.monitoring = False
            self.monitor_btn.config(text="Start Monitoring",
                                    style='Green.TButton')
            self.update_status("Monitoring stopped")
        else:
            selection = self.log_listbox.curselection()
            if not selection:
                messagebox.showwarning("No Selection", "Select a log file")
                return
            log_path = self.log_listbox.get(selection[0])
            self.monitoring = True
            self.monitor_btn.config(text="Stop Monitoring",
                                    style='Red.TButton')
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
                                for pat in ['failed', 'error', 'invalid',
                                           'attack', 'refused']:
                                    if pat in line.lower():
                                        self.log_display.tag_add(
                                            'highlight', "end-2l lineend", tk.END)
                                        break
                                self.log_display.update()
                            time.sleep(0.1)
                except PermissionError:
                    self.root.after(0, lambda: messagebox.showerror(
                        "Permission Denied",
                        "Cannot monitor log.\nRun with: sudo cyber-suite"))
                except Exception as e:
                    self.root.after(0, lambda: self.update_status(
                        f"Monitor error: {str(e)}"))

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
                  font=('Courier', 9),
                  foreground=COLORS['yellow']).pack(side=tk.LEFT, padx=5)
        ttk.Button(select_frame, text="Select Script",
                   command=self.select_script).pack(side=tk.RIGHT, padx=2)

        self.script_display = scrolledtext.ScrolledText(
            left_frame, bg=COLORS['bg_dark'], fg=COLORS['text'],
            insertbackground=COLORS['green_light'], wrap=tk.WORD, height=18,
            font=('Courier', 10), relief='flat', padx=10, pady=10
        )
        self.script_display.pack(fill=tk.BOTH, expand=True, pady=5)

        right_frame = ttk.LabelFrame(tab, text="Analysis Results", padding=10)
        right_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=5)

        btn_frame = ttk.Frame(right_frame)
        btn_frame.pack(fill=tk.X, pady=5)
        ttk.Button(btn_frame, text="Security Scan",
                   style='Red.TButton',
                   command=self.security_scan).pack(side=tk.LEFT, padx=2)
        ttk.Button(btn_frame, text="ShellCheck",
                   style='Blue.TButton',
                   command=self.run_shellcheck).pack(side=tk.LEFT, padx=2)
        ttk.Button(btn_frame, text="Obfuscation",
                   style='Cyan.TButton',
                   command=self.check_obfuscation).pack(side=tk.LEFT, padx=2)
        ttk.Button(btn_frame, text="Score",
                   style='Green.TButton',
                   command=self.score_script).pack(side=tk.LEFT, padx=2)
        ttk.Button(btn_frame, text="Full Report",
                   command=self.full_analysis).pack(side=tk.LEFT, padx=2)

        self.analysis_display = scrolledtext.ScrolledText(
            right_frame, bg=COLORS['bg_dark'], fg=COLORS['text'],
            insertbackground=COLORS['green_light'], wrap=tk.WORD, height=18,
            font=('Courier', 10), relief='flat', padx=10, pady=10
        )
        self.analysis_display.pack(fill=tk.BOTH, expand=True, pady=5)

        self.analysis_display.tag_config('danger', foreground=COLORS['red_glow'])
        self.analysis_display.tag_config('warning', foreground=COLORS['yellow'])
        self.analysis_display.tag_config('success', foreground=COLORS['green_glow'])
        self.analysis_display.tag_config('info', foreground=COLORS['blue_glow'])

    def select_script(self):
        file_path = filedialog.askopenfilename(
            title="Select Script",
            filetypes=[("Script files", "*.sh *.py *.pl *.rb"),
                       ("All files", "*.*")])
        if file_path:
            self.script_path = file_path
            self.script_path_var.set(os.path.basename(file_path))
            try:
                with open(file_path, 'r') as f:
                    self.script_display.delete(1.0, tk.END)
                    self.script_display.insert(1.0, f.read())
                    self.update_status(f"Loaded: {file_path}")
            except Exception as e:
                messagebox.showerror("Error", f"Cannot read: {str(e)}")

    def security_scan(self):
        if not self.script_path:
            messagebox.showwarning("No Script", "Select a script first")
            return
        self.update_status("Running security scan...")
        self.analysis_display.delete(1.0, tk.END)
        self.analysis_display.insert(tk.END, "SECURITY SCAN\n", 'info')
        self.analysis_display.insert(tk.END, "=" * 40 + "\n\n")
        try:
            with open(self.script_path, 'r') as f:
                content = f.read()
        except Exception as e:
            self.analysis_display.insert(tk.END, f"Error: {str(e)}\n", 'danger')
            return

        patterns = {
            'rm -rf /': ('CRITICAL: rm -rf /', 'danger'),
            'rm -rf *': ('HIGH: rm -rf *', 'danger'),
            'dd if=': ('CRITICAL: dd (disk destroyer)', 'danger'),
            ':(){ :|:& };:': ('CRITICAL: Fork bomb!', 'danger'),
            'mkfs': ('HIGH: mkfs (format disk)', 'danger'),
            'shred': ('MEDIUM: shred', 'warning'),
            'bash -i >& /dev/tcp/': ('CRITICAL: Reverse shell!', 'danger'),
            'nc -e': ('CRITICAL: Netcat reverse shell!', 'danger'),
            '/dev/tcp/': ('HIGH: TCP connection', 'warning'),
            'curl.*|.*sh': ('HIGH: Pipe curl to shell', 'danger'),
            'wget.*|.*sh': ('HIGH: Pipe wget to shell', 'danger'),
            'sudo': ('INFO: sudo usage', 'info'),
            'chmod 777': ('WARNING: World-writable', 'warning'),
            'eval': ('WARNING: eval()', 'warning'),
        }
        found = 0
        for pat, (msg, lvl) in patterns.items():
            if pat in content:
                self.analysis_display.insert(tk.END, f"  [{lvl.upper()}] {msg}\n", lvl)
                found += 1

        net = ['curl', 'wget', 'nc', 'ssh', 'telnet', 'scp']
        net_found = [p for p in net if p in content]
        if net_found:
            self.analysis_display.insert(tk.END,
                f"\n  Network: {', '.join(net_found)}\n", 'info')

        self.analysis_display.insert(tk.END, f"\n{'='*40}\n")
        self.analysis_display.insert(tk.END,
            f"Found {found} issues\n",
            'danger' if found > 3 else ('warning' if found > 0 else 'success'))
        self.update_status("Security scan complete")

    def run_shellcheck(self):
        if not self.script_path:
            messagebox.showwarning("No Script", "Select a script first")
            return
        self.update_status("Running ShellCheck...")
        self.analysis_display.delete(1.0, tk.END)
        self.analysis_display.insert(tk.END, "SHELLCHECK\n", 'info')
        self.analysis_display.insert(tk.END, "=" * 40 + "\n\n")
        try:
            r = subprocess.run(['shellcheck', '-f', 'gcc', self.script_path],
                              capture_output=True, text=True, timeout=30)
            if r.stdout:
                self.analysis_display.insert(tk.END, r.stdout)
            if r.returncode == 0:
                self.analysis_display.insert(tk.END, "No issues found!\n", 'success')
        except FileNotFoundError:
            self.analysis_display.insert(tk.END,
                "Install: sudo apt install shellcheck\n", 'warning')
        except subprocess.TimeoutExpired:
            self.analysis_display.insert(tk.END, "Timed out\n", 'warning')
        except Exception as e:
            self.analysis_display.insert(tk.END, f"Error: {str(e)}\n", 'danger')
        self.update_status("ShellCheck complete")

    def check_obfuscation(self):
        if not self.script_path:
            messagebox.showwarning("No Script", "Select a script first")
            return
        self.update_status("Checking obfuscation...")
        self.analysis_display.delete(1.0, tk.END)
        self.analysis_display.insert(tk.END, "OBFUSCATION CHECK\n", 'info')
        self.analysis_display.insert(tk.END, "=" * 40 + "\n\n")
        try:
            with open(self.script_path, 'r') as f:
                content = f.read()
        except Exception as e:
            self.analysis_display.insert(tk.END, f"Error: {str(e)}\n", 'danger')
            return

        obs = {
            'base64': ('Base64 encoding', 'warning'),
            'eval': ('eval()', 'danger'),
            'exec': ('exec()', 'warning'),
            'openssl enc': ('OpenSSL encryption', 'warning'),
            'compress': ('Compression', 'info'),
        }
        found = 0
        for pat, (msg, lvl) in obs.items():
            if pat in content:
                self.analysis_display.insert(tk.END, f"  [{lvl.upper()}] {msg}\n", lvl)
                found += 1
        if found == 0:
            self.analysis_display.insert(tk.END, "No obfuscation detected\n", 'success')
        self.update_status("Obfuscation check complete")

    def score_script(self):
        if not self.script_path:
            messagebox.showwarning("No Script", "Select a script first")
            return
        self.update_status("Calculating score...")
        self.analysis_display.delete(1.0, tk.END)
        self.analysis_display.insert(tk.END, "SECURITY SCORE\n", 'info')
        self.analysis_display.insert(tk.END, "=" * 40 + "\n\n")
        try:
            with open(self.script_path, 'r') as f:
                content = f.read()
        except Exception as e:
            self.analysis_display.insert(tk.END, f"Error: {str(e)}\n", 'danger')
            return

        score = 100
        issues = []
        for p in ['rm -rf /', 'rm -rf *', 'dd if=', ':(){ :|:& };:', 'mkfs', 'shred']:
            if p in content:
                score -= 20
                issues.append(('danger', f"CRITICAL: {p}"))
        for p in ['bash -i >& /dev/tcp/', 'nc -e', '/dev/tcp/']:
            if p in content:
                score -= 25
                issues.append(('danger', f"Reverse shell: {p}"))
        for p in ['base64', 'eval', 'openssl enc']:
            if p in content:
                score -= 10
                issues.append(('warning', f"Obfuscation: {p}"))
        score = max(0, min(100, score))

        self.analysis_display.insert(tk.END, f"SCORE: {score}/100\n\n")
        for lvl, issue in issues:
            self.analysis_display.insert(tk.END, f"  - {issue}\n", lvl)
        if not issues:
            self.analysis_display.insert(tk.END, "No issues found!\n\n", 'success')

        if score >= 80:
            self.analysis_display.insert(tk.END, "RISK: LOW\n", 'success')
        elif score >= 50:
            self.analysis_display.insert(tk.END, "RISK: MEDIUM\n", 'warning')
        else:
            self.analysis_display.insert(tk.END, "RISK: HIGH - DO NOT RUN!\n", 'danger')
        self.update_status(f"Score: {score}/100")

    def full_analysis(self):
        if not self.script_path:
            messagebox.showwarning("No Script", "Select a script first")
            return
        self.update_status("Running full analysis...")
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
                                           font=('Courier', 10),
                                           bg=COLORS['bg_card'],
                                           fg=COLORS['text'],
                                           insertbackground=COLORS['green_light'])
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
        ttk.Checkbutton(opts_frame, text="Verbose",
                        variable=self.verbose_var).pack(side=tk.LEFT, padx=10)

        exec_btn_frame = ttk.Frame(main_frame)
        exec_btn_frame.pack(fill=tk.X, pady=10)
        ttk.Button(exec_btn_frame, text="Pre-Analyze",
                   style='Cyan.TButton',
                   command=self.pre_analyze).pack(side=tk.LEFT, padx=5)
        ttk.Button(exec_btn_frame, text="Run in Sandbox",
                   style='Green.TButton',
                   command=self.run_sandbox).pack(side=tk.LEFT, padx=5)
        ttk.Button(exec_btn_frame, text="Run Real",
                   style='Red.TButton',
                   command=self.run_real).pack(side=tk.LEFT, padx=5)
        ttk.Button(exec_btn_frame, text="Clean Sandbox",
                   command=self.clean_sandbox).pack(side=tk.RIGHT, padx=5)

        output_frame = ttk.LabelFrame(main_frame, text="Execution Output", padding=10)
        output_frame.pack(fill=tk.BOTH, expand=True, pady=10)
        self.exec_output = scrolledtext.ScrolledText(
            output_frame, bg=COLORS['bg_dark'], fg=COLORS['text'],
            insertbackground=COLORS['green_light'], wrap=tk.WORD, height=15,
            font=('Courier', 10), relief='flat', padx=10, pady=10
        )
        self.exec_output.pack(fill=tk.BOTH, expand=True)

    def browse_script(self):
        file_path = filedialog.askopenfilename(
            title="Select Script",
            filetypes=[("Script files", "*.sh *.py *.pl *.rb"),
                       ("All files", "*.*")])
        if file_path:
            self.exec_script_entry.delete(0, tk.END)
            self.exec_script_entry.insert(0, file_path)
            self.script_path = file_path

    def pre_analyze(self):
        script_path = self.exec_script_entry.get()
        if not script_path or not os.path.exists(script_path):
            messagebox.showwarning("No Script", "Select a valid script")
            return
        self.update_status("Pre-analyzing...")
        self.exec_output.delete(1.0, tk.END)
        self.exec_output.insert(tk.END, "PRE-ANALYSIS\n", 'info')
        self.exec_output.insert(tk.END, "=" * 40 + "\n\n")
        try:
            st = os.stat(script_path)
            self.exec_output.insert(tk.END, f"File: {script_path}\n")
            self.exec_output.insert(tk.END, f"Size: {st.st_size:,} bytes\n")
            self.exec_output.insert(tk.END, f"Perms: {oct(st.st_mode)[-3:]}\n")
            self.exec_output.insert(tk.END,
                f"Modified: {datetime.fromtimestamp(st.st_mtime)}\n\n")
        except Exception as e:
            self.exec_output.insert(tk.END, f"Error: {str(e)}\n", 'danger')
            return

        try:
            with open(script_path, 'r') as f:
                content = f.read()
        except Exception as e:
            self.exec_output.insert(tk.END, f"Error: {str(e)}\n", 'danger')
            return

        danger = {'sudo': 'Privilege escalation', 'rm -rf': 'Recursive delete',
                  'dd if=': 'Disk ops', 'mkfs': 'Format', 'chmod 777': 'World-writable'}
        found = [f"  - {d}: {p}" for p, d in danger.items() if p in content]
        if found:
            self.exec_output.insert(tk.END, "DANGEROUS PATTERNS:\n", 'danger')
            self.exec_output.insert(tk.END, "\n".join(found) + "\n\n", 'warning')
        else:
            self.exec_output.insert(tk.END, "No dangerous patterns\n\n", 'success')
        self.update_status("Pre-analysis complete")

    def run_sandbox(self):
        script_path = self.exec_script_entry.get()
        if not script_path or not os.path.exists(script_path):
            messagebox.showwarning("No Script", "Select a valid script")
            return
        self.update_status("Setting up sandbox...")
        self.exec_output.delete(1.0, tk.END)
        self.exec_output.insert(tk.END, "SANDBOX EXECUTION\n", 'info')
        self.exec_output.insert(tk.END, "=" * 40 + "\n\n")
        try:
            sandbox_dir = tempfile.mkdtemp(prefix="cybersuite_", dir=SANDBOX_BASE)
            self.current_sandbox = sandbox_dir
        except PermissionError:
            messagebox.showerror("Permission Denied",
                "Cannot create sandbox.\nRun with: sudo cyber-suite")
            return
        except Exception as e:
            messagebox.showerror("Error", f"Cannot create sandbox: {str(e)}")
            return

        script_name = os.path.basename(script_path)
        sandbox_script = os.path.join(sandbox_dir, script_name)
        try:
            shutil.copy2(script_path, sandbox_script)
            os.chmod(sandbox_script, 0o755)
        except Exception as e:
            self.exec_output.insert(tk.END, f"Copy error: {str(e)}\n", 'danger')
            return

        self.exec_output.insert(tk.END, f"Sandbox: {sandbox_dir}\n")
        self.exec_output.insert(tk.END, f"Script: {sandbox_script}\n\n")
        try:
            timeout = 30 if self.limit_var.get() else None
            ext = os.path.splitext(script_path)[1].lower()
            cmd = ['python3', sandbox_script] if ext == '.py' else ['bash', sandbox_script]
            self.exec_output.insert(tk.END, f"Running: {' '.join(cmd)}\n")
            self.exec_output.insert(tk.END, "-" * 40 + "\n")
            self.exec_output.update()
            self.update_status("Executing in sandbox...")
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
        self.update_status("Sandbox execution complete")

    def run_real(self):
        script_path = self.exec_script_entry.get()
        if not script_path or not os.path.exists(script_path):
            messagebox.showwarning("No Script", "Select a valid script")
            return
        if not messagebox.askyesno("WARNING",
            "Run script with REAL system access?\n\nThis could DAMAGE your system!"):
            return
        if not messagebox.askyesno("Final Confirmation",
            "LAST chance to cancel.\nContinue?"):
            return
        self.update_status("Running (REAL MODE)...")
        self.exec_output.delete(1.0, tk.END)
        self.exec_output.insert(tk.END, "REAL EXECUTION\n", 'danger')
        self.exec_output.insert(tk.END, "=" * 40 + "\n\n")
        try:
            ext = os.path.splitext(script_path)[1].lower()
            cmd = ['python3', script_path] if ext == '.py' else ['bash', script_path]
            r = subprocess.run(cmd, capture_output=True, text=True)
            self.exec_output.insert(tk.END, r.stdout)
            if r.stderr:
                self.exec_output.insert(tk.END, f"\nSTDERR:\n{r.stderr}", 'warning')
            c = 'success' if r.returncode == 0 else 'danger'
            self.exec_output.insert(tk.END, f"\nExit: {r.returncode}\n", c)
        except Exception as e:
            self.exec_output.insert(tk.END, f"\nError: {str(e)}\n", 'danger')
        self.update_status("Real execution complete")

    def clean_sandbox(self):
        if self.current_sandbox and os.path.exists(self.current_sandbox):
            try:
                shutil.rmtree(self.current_sandbox)
                self.current_sandbox = None
                self.update_status("Sandbox cleaned")
            except Exception as e:
                messagebox.showerror("Error", f"Cannot clean: {str(e)}")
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
                   style='Red.TButton',
                   command=self.find_suspicious).pack(side=tk.LEFT, padx=5)
        ttk.Button(ctrl_frame, text="Kill Process",
                   style='Red.TButton',
                   command=self.kill_process).pack(side=tk.LEFT, padx=5)
        ttk.Button(ctrl_frame, text="Show Network",
                   style='Blue.TButton',
                   command=self.show_network).pack(side=tk.LEFT, padx=5)

        process_frame = ttk.LabelFrame(main_frame, text="Running Processes", padding=10)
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

        detail_frame = ttk.LabelFrame(main_frame, text="Process Details", padding=10)
        detail_frame.pack(fill=tk.X, pady=5)
        self.detail_display = scrolledtext.ScrolledText(
            detail_frame, bg=COLORS['bg_dark'], fg=COLORS['text'],
            insertbackground=COLORS['green_light'], wrap=tk.WORD, height=8,
            font=('Courier', 10), relief='flat', padx=10, pady=10
        )
        self.detail_display.pack(fill=tk.X, expand=True)
        self.process_tree.bind('<<TreeviewSelect>>', self.show_process_details)
        self.refresh_processes()

    def refresh_processes(self):
        self.update_status("Loading processes...")
        for item in self.process_tree.get_children():
            self.process_tree.delete(item)
        try:
            r = subprocess.run(['ps', 'aux', '--no-headers'],
                              capture_output=True, text=True)
            count = 0
            for line in r.stdout.split('\n'):
                if line.strip():
                    parts = line.split(None, 10)
                    if len(parts) >= 11:
                        self.process_tree.insert('', 'end', values=(
                            parts[1], parts[0], parts[2], parts[3], parts[10]))
                        count += 1
            self.update_status(f"Loaded {count} processes")
        except Exception as e:
            self.update_status(f"Error: {str(e)}")

    def show_process_details(self, event):
        sel = self.process_tree.selection()
        if not sel:
            return
        vals = self.process_tree.item(sel[0])['values']
        if not vals:
            return
        pid = str(vals[0])
        self.detail_display.delete(1.0, tk.END)
        self.detail_display.insert(tk.END, f"PID {pid}\n", 'info')
        self.detail_display.insert(tk.END, "=" * 40 + "\n\n")
        try:
            r = subprocess.run(['ps', '-p', pid, '-o', 'pid,ppid,user,%cpu,%mem,cmd'],
                              capture_output=True, text=True)
            self.detail_display.insert(tk.END, r.stdout + "\n")
            r = subprocess.run(['lsof', '-p', pid], capture_output=True, text=True)
            self.detail_display.insert(tk.END,
                "Files:\n" + '\n'.join(r.stdout.split('\n')[:5]) + "\n")
            r = subprocess.run(['lsof', '-i', '-P', '-n', '-p', pid],
                              capture_output=True, text=True)
            if r.stdout.strip():
                self.detail_display.insert(tk.END, "Network:\n" + r.stdout, 'info')
        except PermissionError:
            self.detail_display.insert(tk.END, "Need sudo\n", 'danger')
        except Exception as e:
            self.detail_display.insert(tk.END, f"Error: {str(e)}\n", 'danger')

    def find_suspicious(self):
        self.update_status("Scanning suspicious processes...")
        self.detail_display.delete(1.0, tk.END)
        self.detail_display.insert(tk.END, "SUSPICIOUS PROCESSES\n", 'info')
        self.detail_display.insert(tk.END, "=" * 40 + "\n\n")
        try:
            r = subprocess.run(
                'ps aux | grep -E "/tmp|/dev/shm" | grep -v grep',
                shell=True, capture_output=True, text=True)
            if r.stdout.strip():
                self.detail_display.insert(tk.END,
                    "Processes from /tmp:\n", 'warning')
                self.detail_display.insert(tk.END, r.stdout[:500], 'warning')
            else:
                self.detail_display.insert(tk.END,
                    "No suspicious processes found\n", 'success')
            r = subprocess.run('ps aux --sort=-%mem | head -5',
                              shell=True, capture_output=True, text=True)
            self.detail_display.insert(tk.END, "\nTop memory:\n" + r.stdout)
        except Exception as e:
            self.detail_display.insert(tk.END, f"Error: {str(e)}\n", 'danger')
        self.update_status("Scan complete")

    def kill_process(self):
        sel = self.process_tree.selection()
        if not sel:
            messagebox.showwarning("No Selection", "Select a process")
            return
        vals = self.process_tree.item(sel[0])['values']
        if not vals:
            return
        pid = str(vals[0])
        if not messagebox.askyesno("Kill", f"Kill PID {pid}?"):
            return
        try:
            subprocess.run(['kill', '-9', pid], check=True)
            messagebox.showinfo("Success", f"Killed PID {pid}")
            self.refresh_processes()
        except PermissionError:
            messagebox.showerror("Permission Denied",
                f"Cannot kill PID {pid}.\nRun with: sudo cyber-suite")
        except ProcessLookupError:
            messagebox.showerror("Error", f"PID {pid} no longer exists")
            self.refresh_processes()
        except Exception as e:
            messagebox.showerror("Error", str(e))

    def show_network(self):
        self.update_status("Loading network...")
        self.detail_display.delete(1.0, tk.END)
        self.detail_display.insert(tk.END, "NETWORK\n", 'info')
        self.detail_display.insert(tk.END, "=" * 40 + "\n\n")
        try:
            r = subprocess.run(['ss', '-tulpn'], capture_output=True, text=True)
            self.detail_display.insert(tk.END, "Listening:\n" + r.stdout + "\n")
            r = subprocess.run(['ss', '-tupn'], capture_output=True, text=True)
            self.detail_display.insert(tk.END,
                f"Established:\n" + '\n'.join(r.stdout.split('\n')[:15]))
        except PermissionError:
            self.detail_display.insert(tk.END, "Need sudo\n", 'danger')
        except Exception as e:
            self.detail_display.insert(tk.END, f"Error: {str(e)}\n", 'danger')
        self.update_status("Network displayed")

    # ==================== DASHBOARD TAB ====================

    def create_dashboard_tab(self):
        tab = ttk.Frame(self.notebook)
        self.notebook.add(tab, text="  Dashboard  ")

        main_frame = ttk.Frame(tab)
        main_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)

        # Logo and title section
        header_frame = ttk.Frame(main_frame)
        header_frame.pack(fill=tk.X, pady=(0, 10))

        self.animated_logo = AnimatedLogo(header_frame, size=150)
        self.animated_logo.pack(side=tk.LEFT, padx=(0, 20))

        title_frame = ttk.Frame(header_frame)
        title_frame.pack(side=tk.LEFT, fill=tk.Y, anchor='w')

        ttk.Label(title_frame, text=APP_NAME,
                  style='Title.TLabel').pack(anchor='w')
        ttk.Label(title_frame, text=f"v{APP_VERSION} | Sifuna Codex",
                  style='Subtitle.TLabel').pack(anchor='w')
        ttk.Label(title_frame, text="Advanced Security Toolkit",
                  style='Subtitle.TLabel').pack(anchor='w')

        sys_info = ttk.LabelFrame(main_frame, text="System Info", padding=10)
        sys_info.pack(fill=tk.X, pady=5)
        uname = os.uname()
        try:
            user = os.getlogin()
        except Exception:
            user = os.environ.get('USER', 'unknown')
        root_status = 'Yes' if os.geteuid() == 0 else 'No'
        root_color = COLORS['green_glow'] if os.geteuid() == 0 else COLORS['red_light']

        info_frame = ttk.Frame(sys_info)
        info_frame.pack(fill=tk.X)
        sys_text = (f"  Host: {uname.nodename}  |  "
                   f"OS: {uname.sysname} {uname.release}  |  "
                   f"Arch: {uname.machine}  |  "
                   f"User: {user}  |  "
                   f"Root: {root_status}  |  "
                   f"Date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        ttk.Label(info_frame, text=sys_text, font=('Courier', 9)).pack(anchor='w')

        quick_frame = ttk.LabelFrame(main_frame, text="Quick Actions", padding=10)
        quick_frame.pack(fill=tk.X, pady=5)
        quick_btn_frame = ttk.Frame(quick_frame)
        quick_btn_frame.pack(fill=tk.X)
        ttk.Button(quick_btn_frame, text="Wipe All Logs",
                   style='Red.TButton',
                   command=self.quick_wipe_logs).pack(side=tk.LEFT, padx=5)
        ttk.Button(quick_btn_frame, text="Security Audit",
                   style='Green.TButton',
                   command=self.run_audit).pack(side=tk.LEFT, padx=5)
        ttk.Button(quick_btn_frame, text="Find SUID",
                   style='Blue.TButton',
                   command=self.find_suid).pack(side=tk.LEFT, padx=5)
        ttk.Button(quick_btn_frame, text="System Check",
                   style='Cyan.TButton',
                   command=self.check_system).pack(side=tk.LEFT, padx=5)

        self.dashboard_output = scrolledtext.ScrolledText(
            main_frame, bg=COLORS['bg_dark'], fg=COLORS['text'],
            insertbackground=COLORS['green_light'], wrap=tk.WORD, height=8,
            font=('Courier', 10), relief='flat', padx=10, pady=10
        )
        self.dashboard_output.pack(fill=tk.BOTH, expand=True, pady=5)

        self.dashboard_output.tag_config('danger', foreground=COLORS['red_glow'])
        self.dashboard_output.tag_config('warning', foreground=COLORS['yellow'])
        self.dashboard_output.tag_config('success', foreground=COLORS['green_glow'])
        self.dashboard_output.tag_config('info', foreground=COLORS['blue_glow'])

    def quick_wipe_logs(self):
        if not messagebox.askyesno("DANGEROUS",
            "Wipe ALL system logs?\n\nThis is irreversible!"):
            return
        self.update_status("Wiping logs...")
        self.dashboard_output.delete(1.0, tk.END)
        self.dashboard_output.insert(tk.END, "WIPING LOGS\n", 'danger')
        self.dashboard_output.insert(tk.END, "=" * 40 + "\n\n")
        for log in ['/var/log/auth.log', '/var/log/syslog',
                    '/var/log/kern.log', '/var/log/dpkg.log']:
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
        self.update_status("Logs wiped")

    def run_audit(self):
        self.update_status("Running audit...")
        self.dashboard_output.delete(1.0, tk.END)
        self.dashboard_output.insert(tk.END, "SECURITY AUDIT\n", 'info')
        self.dashboard_output.insert(tk.END, "=" * 40 + "\n\n")
        try:
            r = subprocess.run(['find', '/', '-perm', '-4000', '-type', 'f'],
                              capture_output=True, text=True, timeout=10)
            files = [f for f in r.stdout.split('\n') if f.strip()][:10]
            self.dashboard_output.insert(tk.END,
                f"SUID Files ({len(files)} shown):\n", 'info')
            for f in files:
                self.dashboard_output.insert(tk.END, f"  {f}\n")
            self.dashboard_output.insert(tk.END, "\n")
        except subprocess.TimeoutExpired:
            self.dashboard_output.insert(tk.END, "SUID scan timed out\n", 'warning')
        except Exception as e:
            self.dashboard_output.insert(tk.END, f"Error: {str(e)}\n", 'danger')
        self.dashboard_output.insert(tk.END, "Audit complete!\n", 'success')
        self.update_status("Audit complete")

    def find_suid(self):
        self.update_status("Finding SUID files...")
        self.dashboard_output.delete(1.0, tk.END)
        self.dashboard_output.insert(tk.END, "SUID FILES\n", 'info')
        self.dashboard_output.insert(tk.END, "=" * 40 + "\n\n")
        try:
            r = subprocess.run(['find', '/', '-perm', '-4000', '-type', 'f', '-ls'],
                              capture_output=True, text=True, timeout=15)
            self.dashboard_output.insert(tk.END, r.stdout[:1500])
            count = len([f for f in r.stdout.split('\n') if f.strip()])
            self.dashboard_output.insert(tk.END, f"\nFound {count} files\n", 'info')
        except subprocess.TimeoutExpired:
            self.dashboard_output.insert(tk.END, "Timed out\n", 'warning')
        except Exception as e:
            self.dashboard_output.insert(tk.END, f"Error: {str(e)}\n", 'danger')
        self.update_status("SUID scan complete")

    def check_system(self):
        self.update_status("Checking system...")
        self.dashboard_output.delete(1.0, tk.END)
        self.dashboard_output.insert(tk.END, "SYSTEM TOOLS\n", 'info')
        self.dashboard_output.insert(tk.END, "=" * 40 + "\n\n")
        tools = [('shellcheck', 'ShellCheck'), ('nmap', 'Nmap'),
                 ('nikto', 'Nikto'), ('sqlmap', 'SQLMap'),
                 ('hydra', 'Hydra'), ('john', 'John'),
                 ('hashcat', 'Hashcat'), ('metasploit', 'Metasploit')]
        for cmd, name in tools:
            try:
                r = subprocess.run(['which', cmd], capture_output=True, text=True)
                if r.returncode == 0:
                    self.dashboard_output.insert(tk.END,
                        f"  [OK] {name}\n", 'success')
                else:
                    self.dashboard_output.insert(tk.END,
                        f"  [--] {name}\n", 'warning')
            except Exception:
                self.dashboard_output.insert(tk.END,
                    f"  [--] {name}\n", 'warning')
        self.update_status("System check complete")


def main():
    root = tk.Tk()
    app = CyberSuitePro(root)
    root.mainloop()


if __name__ == "__main__":
    main()
