#!/usr/bin/env python3
"""
Cyber Suite Pro v2.0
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
import math
from datetime import datetime


SANDBOX_BASE = "/opt/cyber-suite-pro/sandbox"
APP_NAME = "Cyber Suite Pro"
APP_VERSION = "2.0"


class AnimatedLogo(tk.Canvas):
    """Animated scanning shield logo with circuit lines."""

    def __init__(self, parent, size=120, **kwargs):
        super().__init__(parent, width=size, height=size,
                         highlightthickness=0, **kwargs)
        self.size = size
        self.cx = size // 2
        self.cy = size // 2
        self.angle = 0
        self.scan_y = 0
        self.pulse = 0
        self.circuit_phase = 0
        self.running = True

        self.colors = {
            'bg': '#0a1628',
            'shield': '#1a5c3a',
            'shield_edge': '#0d4a2e',
            'scan': '#00ff88',
            'circuit': '#1e90ff',
            'glow': '#00cc6a',
            'keyhole': '#ff3333',
            'text': '#00ff88',
        }

        self.animate()

    def draw_shield(self):
        s = self.size
        cx, cy = self.cx, self.cy
        pulse = self.pulse

        shield_points = [
            cx, cy - s * 0.38,
            cx + s * 0.32, cy - s * 0.22,
            cx + s * 0.32, cy + s * 0.1,
            cx, cy + s * 0.4,
            cx - s * 0.32, cy + s * 0.1,
            cx - s * 0.32, cy - s * 0.22,
        ]

        glow_offset = int(2 + pulse * 2)
        glow_points = [
            cx, cy - s * 0.38 - glow_offset,
            cx + s * 0.32 + glow_offset, cy - s * 0.22,
            cx + s * 0.32 + glow_offset, cy + s * 0.1 + glow_offset,
            cx, cy + s * 0.4 + glow_offset,
            cx - s * 0.32 - glow_offset, cy + s * 0.1 + glow_offset,
            cx - s * 0.32 - glow_offset, cy - s * 0.22,
        ]

        self.create_polygon(glow_points, fill='', outline=self.colors['glow'],
                           width=1, tags='glow')

        self.create_polygon(shield_points, fill=self.colors['shield'],
                           outline=self.colors['shield_edge'], width=2,
                           tags='shield')

    def draw_sc_logo(self):
        s = self.size
        cx, cy = self.cx, self.cy
        pulse = self.pulse

        glow_alpha = 0.7 + pulse * 0.3
        g = int(255 * glow_alpha)
        glow_color = f'#00{g:02x}88'

        self.create_text(cx - s * 0.08, cy - s * 0.02,
                        text="S", fill=glow_color,
                        font=('Courier', int(s * 0.28), 'bold'),
                        tags='sc_logo')
        self.create_text(cx + s * 0.1, cy + s * 0.02,
                        text="C", fill=glow_color,
                        font=('Courier', int(s * 0.28), 'bold'),
                        tags='sc_logo')

    def draw_circuit_lines(self):
        s = self.size
        cx, cy = self.cx, self.cy
        phase = self.circuit_phase

        circuits = [
            [(cx - s * 0.5, cy - s * 0.1), (cx - s * 0.35, cy - s * 0.1),
             (cx - s * 0.35, cy + s * 0.05)],
            [(cx + s * 0.5, cy - s * 0.1), (cx + s * 0.35, cy - s * 0.1),
             (cx + s * 0.35, cy + s * 0.05)],
            [(cx - s * 0.4, cy + s * 0.3), (cx - s * 0.35, cy + s * 0.25),
             (cx - s * 0.35, cy + s * 0.15)],
            [(cx + s * 0.4, cy + s * 0.3), (cx + s * 0.35, cy + s * 0.25),
             (cx + s * 0.35, cy + s * 0.15)],
        ]

        for i, points in enumerate(circuits):
            alpha = (math.sin(phase + i * 1.5) + 1) / 2
            r = int(30 * alpha)
            g = int(144 * alpha + 50)
            b = int(255 * alpha)
            color = f'#{r:02x}{g:02x}{b:02x}'

            for j in range(len(points) - 1):
                self.create_line(points[j][0], points[j][1],
                               points[j + 1][0], points[j + 1][1],
                               fill=color, width=1.5, tags='circuit')

            px, py = points[-1]
            dot_size = 2 + alpha * 2
            self.create_oval(px - dot_size, py - dot_size,
                           px + dot_size, py + dot_size,
                           fill=color, outline='', tags='circuit')

    def draw_scan_line(self):
        s = self.size
        cy = self.cy
        scan_y = cy - s * 0.35 + self.scan_y * s * 0.7

        for offset in range(3):
            alpha = 1.0 - offset * 0.3
            g = int(255 * alpha)
            color = f'#00{g:02x}88'

            self.create_line(self.cx - s * 0.3, scan_y + offset,
                           self.cx + s * 0.3, scan_y + offset,
                           fill=color, width=2 - offset * 0.5,
                           tags='scan')

        scan_width = s * 0.6
        for i in range(8):
            x = self.cx - scan_width / 2 + (scan_width / 8) * i
            dot_alpha = (math.sin(self.circuit_phase * 3 + i * 0.8) + 1) / 2
            if dot_alpha > 0.5:
                self.create_oval(x - 1, scan_y - 1, x + 1, scan_y + 1,
                               fill=self.colors['scan'], outline='',
                               tags='scan')

    def draw_text(self):
        s = self.size
        cy = self.cy

        self.create_text(self.cx, cy + s * 0.48,
                        text="SIFUNA CODEX",
                        fill=self.colors['text'],
                        font=('Courier', 6, 'bold'),
                        tags='text')

    def animate(self):
        if not self.running:
            return

        self.delete('all')

        self.angle += 0.05
        self.scan_y = (math.sin(self.angle * 2) + 1) / 2
        self.pulse = (math.sin(self.angle * 3) + 1) / 2
        self.circuit_phase += 0.08

        self.draw_circuit_lines()
        self.draw_shield()
        self.draw_sc_logo()
        self.draw_scan_line()
        self.draw_text()

        self.after(50, self.animate)

    def stop(self):
        self.running = False


class AnimatedButton(tk.Canvas):
    """Button with hover animation effects."""

    def __init__(self, parent, text, command=None, bg='#1a5c3a',
                 hover_bg='#0d7a4e', fg='#ffffff', width=140, height=36,
                 **kwargs):
        super().__init__(parent, width=width, height=height,
                         highlightthickness=0, bg=parent.cget('bg'),
                         cursor='hand2', **kwargs)
        self.command = command
        self.bg = bg
        self.hover_bg = hover_bg
        self.fg = fg
        self.width = width
        self.height = height
        self.current_bg = bg
        self.text = text

        self.rect = self.create_rectangle(2, 2, width - 2, height - 2,
                                          fill=bg, outline='#0d4a2e',
                                          width=1, tags='btn')
        self.label = self.create_text(width // 2, height // 2,
                                      text=text, fill=fg,
                                      font=('Segoe UI', 10, 'bold'),
                                      tags='text')

        self.bind('<Enter>', self.on_hover)
        self.bind('<Leave>', self.on_leave)
        self.bind('<ButtonPress-1>', self.on_press)
        self.bind('<ButtonRelease-1>', self.on_release)

    def on_hover(self, e):
        self.animate_color(self.bg, self.hover_bg)

    def on_leave(self, e):
        self.animate_color(self.current_bg, self.bg)

    def on_press(self, e):
        self.itemconfig(self.rect, outline='#00ff88', width=2)

    def on_release(self, e):
        self.itemconfig(self.rect, outline='#0d4a2e', width=1)
        if self.command:
            self.command()

    def animate_color(self, from_color, to_color):
        r1, g1, b1 = self.hex_to_rgb(from_color)
        r2, g2, b2 = self.hex_to_rgb(to_color)

        steps = 8
        for i in range(steps):
            r = int(r1 + (r2 - r1) * i / steps)
            g = int(g1 + (g2 - g1) * i / steps)
            b = int(b1 + (b2 - b1) * i / steps)
            color = f'#{r:02x}{g:02x}{b:02x}'
            self.itemconfig(self.rect, fill=color)
            self.update_idletasks()
            self.after(15)

        self.current_bg = to_color

    def hex_to_rgb(self, hex_color):
        hex_color = hex_color.lstrip('#')
        return tuple(int(hex_color[i:i + 2], 16) for i in (0, 2, 4))


class PulsingIndicator(tk.Canvas):
    """Pulsing dot indicator for status."""

    def __init__(self, parent, color='#00ff88', size=12, **kwargs):
        super().__init__(parent, width=size, height=size,
                         highlightthickness=0, **kwargs)
        self.color = color
        self.size = size
        self.phase = 0
        self.active = True
        self.animate()

    def animate(self):
        if not self.active:
            return

        self.delete('all')
        cx, cy = self.size // 2, self.size // 2

        pulse = (math.sin(self.phase) + 1) / 2
        r = 2 + pulse * 2

        glow_r = r + 3
        self.create_oval(cx - glow_r, cy - glow_r, cx + glow_r, cy + glow_r,
                        fill='', outline=self.color, width=1)

        self.create_oval(cx - r, cy - r, cx + r, cy + r,
                        fill=self.color, outline='')

        self.phase += 0.15
        self.after(60, self.animate)

    def set_color(self, color):
        self.color = color

    def stop(self):
        self.active = False


class CyberSuitePro:
    def __init__(self, root):
        self.root = root
        self.root.title(f"{APP_NAME} v{APP_VERSION}")
        self.root.geometry("1280x750")
        self.root.configure(bg='#0a1628')

        try:
            self.root.iconbitmap('assets/icon.ico')
        except Exception:
            pass

        self.colors = {
            'bg_dark': '#0a1628',
            'bg_mid': '#0f2035',
            'bg_light': '#152a42',
            'bg_card': '#1a3350',
            'green_dark': '#0d4a2e',
            'green': '#1a5c3a',
            'green_light': '#00cc6a',
            'green_bright': '#00ff88',
            'blue_dark': '#1a3a5c',
            'blue': '#1e6091',
            'blue_light': '#1e90ff',
            'blue_bright': '#4db8ff',
            'red_dark': '#5c1a1a',
            'red': '#8b2020',
            'red_light': '#ff4444',
            'red_bright': '#ff6666',
            'text': '#e0e8f0',
            'text_dim': '#7a8a9a',
            'accent': '#00ff88',
        }

        self.main_frame = tk.Frame(root, bg=self.colors['bg_dark'])
        self.main_frame.pack(fill=tk.BOTH, expand=True)

        self.create_header()

        self.status_frame = tk.Frame(root, bg=self.colors['bg_mid'], height=30)
        self.status_frame.pack(side=tk.BOTTOM, fill=tk.X)
        self.status_frame.pack_propagate(False)

        self.status_indicator = PulsingIndicator(
            self.status_frame, color=self.colors['green_bright'], size=14)
        self.status_indicator.pack(side=tk.LEFT, padx=(10, 5), pady=7)

        self.status_bar = tk.Label(self.status_frame, text="Ready",
                                   bg=self.colors['bg_mid'],
                                   fg=self.colors['text_dim'],
                                   font=('Segoe UI', 9), anchor=tk.W)
        self.status_bar.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=5)

        self.version_label = tk.Label(self.status_frame,
                                      text=f"v{APP_VERSION}",
                                      bg=self.colors['bg_mid'],
                                      fg=self.colors['text_dim'],
                                      font=('Segoe UI', 8))
        self.version_label.pack(side=tk.RIGHT, padx=10)

        self.notebook_frame = tk.Frame(self.main_frame,
                                       bg=self.colors['bg_dark'])
        self.notebook_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=(0, 10))

        style = ttk.Style()
        style.theme_use('clam')

        style.configure('Custom.TNotebook',
                       background=self.colors['bg_dark'],
                       borderwidth=0)
        style.configure('Custom.TNotebook.Tab',
                       background=self.colors['bg_mid'],
                       foreground=self.colors['text'],
                       padding=[16, 8],
                       font=('Segoe UI', 10))
        style.map('Custom.TNotebook.Tab',
                  background=[('selected', self.colors['bg_card']),
                             ('active', self.colors['bg_light'])],
                  foreground=[('selected', self.colors['accent'])])

        self.notebook = ttk.Notebook(self.notebook_frame,
                                     style='Custom.TNotebook')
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

    def create_header(self):
        header = tk.Frame(self.main_frame, bg=self.colors['bg_mid'], height=80)
        header.pack(fill=tk.X)
        header.pack_propagate(False)

        logo_frame = tk.Frame(header, bg=self.colors['bg_mid'])
        logo_frame.pack(side=tk.LEFT, padx=15, pady=10)

        self.animated_logo = AnimatedLogo(logo_frame, size=70,
                                          bg=self.colors['bg_mid'])
        self.animated_logo.pack(side=tk.LEFT)

        text_frame = tk.Frame(header, bg=self.colors['bg_mid'])
        text_frame.pack(side=tk.LEFT, padx=10, pady=15)

        title = tk.Label(text_frame, text=APP_NAME,
                        bg=self.colors['bg_mid'],
                        fg=self.colors['accent'],
                        font=('Segoe UI', 18, 'bold'))
        title.pack(anchor=tk.W)

        subtitle = tk.Label(text_frame,
                           text="Advanced Security Toolkit for Kali Linux",
                           bg=self.colors['bg_mid'],
                           fg=self.colors['text_dim'],
                           font=('Segoe UI', 9))
        subtitle.pack(anchor=tk.W)

        right_frame = tk.Frame(header, bg=self.colors['bg_mid'])
        right_frame.pack(side=tk.RIGHT, padx=20, pady=15)

        self.header_status = PulsingIndicator(right_frame,
                                              color=self.colors['green_bright'],
                                              size=10)
        self.header_status.pack(side=tk.LEFT, padx=(0, 5))

        tk.Label(right_frame, text="SYSTEM ACTIVE",
                bg=self.colors['bg_mid'],
                fg=self.colors['green_bright'],
                font=('Courier', 8, 'bold')).pack(side=tk.LEFT)

    def update_status(self, text, color=None):
        self.status_bar.config(text=text)
        if color:
            self.status_bar.config(fg=color)
        self.root.update_idletasks()

    def make_tab_frame(self, parent, bg=None):
        if bg is None:
            bg = self.colors['bg_dark']
        frame = tk.Frame(parent, bg=bg)
        return frame

    def make_label_frame(self, parent, text, **kwargs):
        bg = kwargs.get('bg', self.colors['bg_card'])
        fg = kwargs.get('fg', self.colors['accent'])

        frame = tk.LabelFrame(parent, text=text, bg=bg,
                             fg=fg, font=('Segoe UI', 10, 'bold'),
                             labelanchor='nw', padx=10, pady=10,
                             highlightbackground=self.colors['green_dark'],
                             highlightthickness=1)
        return frame

    def make_scrolled_text(self, parent, **kwargs):
        bg = kwargs.get('bg', self.colors['bg_dark'])
        fg = kwargs.get('fg', self.colors['text'])

        st = scrolledtext.ScrolledText(parent, bg=bg, fg=fg,
                                       insertbackground=fg,
                                       wrap=tk.WORD,
                                       font=('Courier', 10),
                                       relief='flat', padx=10, pady=10,
                                       highlightbackground=self.colors['bg_light'],
                                       highlightthickness=1)
        st.tag_config('danger', foreground=self.colors['red_bright'])
        st.tag_config('warning', foreground='#ffcc00')
        st.tag_config('success', foreground=self.colors['green_bright'])
        st.tag_config('info', foreground=self.colors['blue_bright'])
        return st

    # ==================== LOG MANAGEMENT TAB ====================

    def create_log_tab(self):
        tab = self.make_tab_frame(self.notebook)
        self.notebook.add(tab, text="  Log Management  ")

        left_frame = self.make_label_frame(tab, "Log Files")
        left_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=5, pady=5)

        self.log_listbox = tk.Listbox(left_frame, bg=self.colors['bg_dark'],
                                      fg=self.colors['text'],
                                      selectmode=tk.SINGLE, height=15,
                                      font=('Courier', 10), relief='flat',
                                      highlightbackground=self.colors['green_dark'],
                                      highlightthickness=1,
                                      selectbackground=self.colors['green_dark'],
                                      selectforeground=self.colors['accent'])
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

        btn_frame = tk.Frame(left_frame, bg=self.colors['bg_card'])
        btn_frame.pack(fill=tk.X, pady=5)

        AnimatedButton(btn_frame, "Add Log", command=self.add_log,
                      bg=self.colors['blue_dark'],
                      hover_bg=self.colors['blue']).pack(side=tk.LEFT, padx=2)
        AnimatedButton(btn_frame, "Refresh", command=self.refresh_logs,
                      bg=self.colors['blue_dark'],
                      hover_bg=self.colors['blue']).pack(side=tk.LEFT, padx=2)

        right_frame = self.make_label_frame(tab, "Log Operations")
        right_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=5, pady=5)

        op_frame = tk.Frame(right_frame, bg=self.colors['bg_card'])
        op_frame.pack(fill=tk.X, pady=5)

        AnimatedButton(op_frame, "View Log", command=self.view_log,
                      bg=self.colors['blue_dark'],
                      hover_bg=self.colors['blue']).pack(side=tk.LEFT, padx=2)
        AnimatedButton(op_frame, "Search", command=self.search_log,
                      bg=self.colors['blue_dark'],
                      hover_bg=self.colors['blue']).pack(side=tk.LEFT, padx=2)
        AnimatedButton(op_frame, "Wipe", command=self.wipe_log,
                      bg=self.colors['red_dark'],
                      hover_bg=self.colors['red'],
                      fg=self.colors['red_bright']).pack(side=tk.LEFT, padx=2)

        self.monitor_btn = AnimatedButton(op_frame, "Start Monitor",
                                          command=self.toggle_monitoring,
                                          bg=self.colors['green_dark'],
                                          hover_bg=self.colors['green'])
        self.monitor_btn.pack(side=tk.LEFT, padx=2)

        self.log_display = self.make_scrolled_text(right_frame)
        self.log_display.pack(fill=tk.BOTH, expand=True, pady=5)

        search_frame = tk.Frame(right_frame, bg=self.colors['bg_card'])
        search_frame.pack(fill=tk.X, pady=5)

        tk.Label(search_frame, text="Search:", bg=self.colors['bg_card'],
                fg=self.colors['text'],
                font=('Segoe UI', 10)).pack(side=tk.LEFT, padx=5)

        self.search_entry = tk.Entry(search_frame, width=30,
                                     bg=self.colors['bg_dark'],
                                     fg=self.colors['text'],
                                     insertbackground=self.colors['accent'],
                                     font=('Courier', 10), relief='flat',
                                     highlightbackground=self.colors['green_dark'],
                                     highlightthickness=1)
        self.search_entry.pack(side=tk.LEFT, padx=5)
        self.search_entry.bind('<Return>', lambda e: self.search_log())

        AnimatedButton(search_frame, "Find", command=self.search_log,
                      bg=self.colors['green_dark'],
                      hover_bg=self.colors['green'],
                      width=70).pack(side=tk.LEFT, padx=2)

    def add_log(self):
        file_path = filedialog.askopenfilename(title="Select Log File")
        if file_path:
            self.log_listbox.insert(tk.END, file_path)
            self.update_status(f"Added: {file_path}")

    def refresh_logs(self):
        self.log_listbox.delete(0, tk.END)
        for log in ['/var/log/auth.log', '/var/log/syslog',
                    '/var/log/kern.log', '/var/log/dpkg.log']:
            if os.path.exists(log):
                self.log_listbox.insert(tk.END, log)
        self.update_status("Logs refreshed")

    def view_log(self):
        selection = self.log_listbox.curselection()
        if not selection:
            messagebox.showwarning("No Selection", "Select a log file")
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
            self.update_status("Permission denied", self.colors['red_bright'])
        except FileNotFoundError:
            messagebox.showerror("Not Found", f"{log_path} does not exist")
        except Exception as e:
            messagebox.showerror("Error", str(e))

    def search_log(self):
        term = self.search_entry.get()
        if not term:
            return

        content = self.log_display.get(1.0, tk.END)
        lines = content.split('\n')
        matches = [(i + 1, l) for i, l in enumerate(lines)
                   if term.lower() in l.lower()]

        if matches:
            self.log_display.delete(1.0, tk.END)
            for num, line in matches[:50]:
                self.log_display.insert(tk.END, f"L{num}: {line}\n")
            self.update_status(f"Found {len(matches)} matches")
        else:
            messagebox.showinfo("No Matches", f"No matches for '{term}'")

    def toggle_monitoring(self):
        if self.monitoring:
            self.monitoring = False
            self.monitor_btn.text = "Start Monitor"
            self.update_status("Monitoring stopped")
        else:
            selection = self.log_listbox.curselection()
            if not selection:
                messagebox.showwarning("No Selection", "Select a log file")
                return

            log_path = self.log_listbox.get(selection[0])
            self.monitoring = True
            self.monitor_btn.text = "Stop Monitor"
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
                                              'attack', 'refused']
                                for p in suspicious:
                                    if p in line.lower():
                                        self.log_display.tag_add(
                                            'warning', "end-2l lineend", tk.END)
                                        break
                                self.log_display.update()
                            time.sleep(0.1)
                except PermissionError:
                    self.root.after(0, lambda: messagebox.showerror(
                        "Permission Denied",
                        "Run with: sudo cyber-suite"))
                except Exception as e:
                    self.root.after(0, lambda: self.update_status(
                        f"Error: {e}", self.colors['red_bright']))

            threading.Thread(target=monitor, daemon=True).start()

    # ==================== SCRIPT ANALYSIS TAB ====================

    def create_script_tab(self):
        tab = self.make_tab_frame(self.notebook)
        self.notebook.add(tab, text="  Script Analysis  ")

        left_frame = self.make_label_frame(tab, "Script Source")
        left_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=5, pady=5)

        select_frame = tk.Frame(left_frame, bg=self.colors['bg_card'])
        select_frame.pack(fill=tk.X, pady=5)

        self.script_path_var = tk.StringVar(value="No script selected")
        tk.Label(select_frame, textvariable=self.script_path_var,
                bg=self.colors['bg_card'], fg=self.colors['warning'],
                font=('Courier', 9)).pack(side=tk.LEFT, padx=5)

        AnimatedButton(select_frame, "Select", command=self.select_script,
                      bg=self.colors['blue_dark'],
                      hover_bg=self.colors['blue'],
                      width=80).pack(side=tk.RIGHT, padx=2)

        self.script_display = self.make_scrolled_text(left_frame)
        self.script_display.pack(fill=tk.BOTH, expand=True, pady=5)

        right_frame = self.make_label_frame(tab, "Analysis Results")
        right_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=5, pady=5)

        btn_frame = tk.Frame(right_frame, bg=self.colors['bg_card'])
        btn_frame.pack(fill=tk.X, pady=5)

        AnimatedButton(btn_frame, "Scan", command=self.security_scan,
                      bg=self.colors['red_dark'],
                      hover_bg=self.colors['red'],
                      width=80).pack(side=tk.LEFT, padx=2)
        AnimatedButton(btn_frame, "ShellCheck", command=self.run_shellcheck,
                      bg=self.colors['blue_dark'],
                      hover_bg=self.colors['blue'],
                      width=90).pack(side=tk.LEFT, padx=2)
        AnimatedButton(btn_frame, "Obfuscation", command=self.check_obfuscation,
                      bg=self.colors['blue_dark'],
                      hover_bg=self.colors['blue'],
                      width=100).pack(side=tk.LEFT, padx=2)
        AnimatedButton(btn_frame, "Score", command=self.score_script,
                      bg=self.colors['green_dark'],
                      hover_bg=self.colors['green'],
                      width=70).pack(side=tk.LEFT, padx=2)
        AnimatedButton(btn_frame, "Full Report", command=self.full_analysis,
                      bg=self.colors['green_dark'],
                      hover_bg=self.colors['green'],
                      width=100).pack(side=tk.LEFT, padx=2)

        self.analysis_display = self.make_scrolled_text(right_frame)
        self.analysis_display.pack(fill=tk.BOTH, expand=True, pady=5)

    def select_script(self):
        file_path = filedialog.askopenfilename(
            title="Select Script",
            filetypes=[("Scripts", "*.sh *.py *.pl *.rb"), ("All", "*.*")])
        if file_path:
            self.script_path = file_path
            self.script_path_var.set(os.path.basename(file_path))
            try:
                with open(file_path, 'r') as f:
                    self.script_display.delete(1.0, tk.END)
                    self.script_display.insert(1.0, f.read())
                    self.update_status(f"Loaded: {file_path}")
            except Exception as e:
                messagebox.showerror("Error", str(e))

    def security_scan(self):
        if not self.script_path:
            messagebox.showwarning("No Script", "Select a script first")
            return

        self.update_status("Scanning...")
        self.analysis_display.delete(1.0, tk.END)
        self.analysis_display.insert(tk.END, "SECURITY SCAN\n", 'info')
        self.analysis_display.insert(tk.END, "=" * 40 + "\n\n")

        try:
            with open(self.script_path, 'r') as f:
                content = f.read()
        except Exception as e:
            self.analysis_display.insert(tk.END, f"Error: {e}\n", 'danger')
            return

        patterns = {
            'rm -rf /': ('CRITICAL: rm -rf /', 'danger'),
            'rm -rf *': ('HIGH: rm -rf *', 'danger'),
            'dd if=': ('CRITICAL: dd (disk destroyer)', 'danger'),
            ':(){ :|:& };:': ('CRITICAL: Fork bomb!', 'danger'),
            'mkfs': ('HIGH: mkfs (format disk)', 'danger'),
            'bash -i >& /dev/tcp/': ('CRITICAL: Reverse shell!', 'danger'),
            'nc -e': ('CRITICAL: Netcat reverse shell!', 'danger'),
            '/dev/tcp/': ('HIGH: TCP connection', 'warning'),
            'curl.*|.*sh': ('HIGH: Pipe curl to shell', 'danger'),
            'wget.*|.*sh': ('HIGH: Pipe wget to shell', 'danger'),
            'sudo': ('INFO: sudo usage', 'info'),
            'chmod 777': ('WARNING: World-writable', 'warning'),
            'eval': ('WARNING: eval() usage', 'warning'),
        }

        findings = 0
        for pat, (msg, level) in patterns.items():
            if pat in content:
                self.analysis_display.insert(tk.END, f"  [{level}] {msg}\n", level)
                findings += 1

        net = ['curl', 'wget', 'nc', 'ssh', 'telnet', 'scp']
        found_net = [p for p in net if p in content]
        if found_net:
            self.analysis_display.insert(tk.END,
                f"\n  Network: {', '.join(found_net)}\n", 'info')

        self.analysis_display.insert(tk.END, f"\n{'=' * 40}\n")
        self.analysis_display.insert(tk.END,
            f"Total findings: {findings}\n",
            'danger' if findings > 3 else 'success')
        self.update_status(f"Scan complete: {findings} findings")

    def run_shellcheck(self):
        if not self.script_path:
            messagebox.showwarning("No Script", "Select a script first")
            return

        self.update_status("Running ShellCheck...")
        self.analysis_display.delete(1.0, tk.END)
        self.analysis_display.insert(tk.END, "SHELLCHECK\n", 'info')
        self.analysis_display.insert(tk.END, "=" * 40 + "\n\n")

        try:
            result = subprocess.run(['shellcheck', self.script_path],
                                    capture_output=True, text=True, timeout=30)
            if result.stdout:
                self.analysis_display.insert(tk.END, result.stdout)
            if result.returncode == 0:
                self.analysis_display.insert(tk.END, "No issues!\n", 'success')
        except FileNotFoundError:
            self.analysis_display.insert(tk.END,
                "Not installed. Run: sudo apt install shellcheck\n", 'danger')
        except subprocess.TimeoutExpired:
            self.analysis_display.insert(tk.END, "Timed out\n", 'warning')
        except Exception as e:
            self.analysis_display.insert(tk.END, f"Error: {e}\n", 'danger')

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
            self.analysis_display.insert(tk.END, f"Error: {e}\n", 'danger')
            return

        patterns = {
            'base64': ('Base64 encoding', 'warning'),
            'eval': ('eval() detected', 'danger'),
            'exec': ('exec() detected', 'warning'),
            'openssl enc': ('OpenSSL encryption', 'warning'),
            'compress': ('Compression', 'info'),
        }

        found = 0
        for pat, (msg, level) in patterns.items():
            if pat in content:
                self.analysis_display.insert(tk.END, f"  [{level}] {msg}\n", level)
                found += 1

        if found == 0:
            self.analysis_display.insert(tk.END, "Clean!\n", 'success')
        else:
            self.analysis_display.insert(tk.END, f"\n{found} indicators\n", 'warning')

        self.update_status("Obfuscation check complete")

    def score_script(self):
        if not self.script_path:
            messagebox.showwarning("No Script", "Select a script first")
            return

        self.update_status("Scoring...")
        self.analysis_display.delete(1.0, tk.END)
        self.analysis_display.insert(tk.END, "SECURITY SCORE\n", 'info')
        self.analysis_display.insert(tk.END, "=" * 40 + "\n\n")

        try:
            with open(self.script_path, 'r') as f:
                content = f.read()
        except Exception as e:
            self.analysis_display.insert(tk.END, f"Error: {e}\n", 'danger')
            return

        score = 100
        issues = []

        for p in ['rm -rf /', 'rm -rf *', 'dd if=', ':(){ :|:& };:', 'mkfs']:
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

        if issues:
            for level, issue in issues:
                self.analysis_display.insert(tk.END, f"  - {issue}\n", level)
            self.analysis_display.insert(tk.END, "\n")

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

        self.analysis_display.delete(1.0, tk.END)
        for name, func in [("SECURITY SCAN", self.security_scan),
                           ("SHELLCHECK", self.run_shellcheck),
                           ("OBFUSCATION", self.check_obfuscation),
                           ("SCORE", self.score_script)]:
            self.analysis_display.insert(tk.END,
                f"\n{'=' * 40}\n{name}\n{'=' * 40}\n\n")
            func()
            self.root.update_idletasks()

        self.update_status("Full analysis complete")

    # ==================== EXECUTION TAB ====================

    def create_execution_tab(self):
        tab = self.make_tab_frame(self.notebook)
        self.notebook.add(tab, text="  Safe Execution  ")

        main = tk.Frame(tab, bg=self.colors['bg_dark'])
        main.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        top = tk.Frame(main, bg=self.colors['bg_dark'])
        top.pack(fill=tk.X, pady=5)

        tk.Label(top, text="Script:", bg=self.colors['bg_dark'],
                fg=self.colors['text'],
                font=('Segoe UI', 10)).pack(side=tk.LEFT, padx=5)

        self.exec_script_entry = tk.Entry(top, width=50,
                                          bg=self.colors['bg_mid'],
                                          fg=self.colors['text'],
                                          insertbackground=self.colors['accent'],
                                          font=('Courier', 10), relief='flat',
                                          highlightbackground=self.colors['green_dark'],
                                          highlightthickness=1)
        self.exec_script_entry.pack(side=tk.LEFT, padx=5, fill=tk.X, expand=True)

        AnimatedButton(top, "Browse", command=self.browse_script,
                      bg=self.colors['blue_dark'],
                      hover_bg=self.colors['blue'],
                      width=80).pack(side=tk.LEFT, padx=2)

        opts = self.make_label_frame(main, "Options")
        opts.pack(fill=tk.X, pady=5)

        self.sandbox_var = tk.BooleanVar(value=True)
        self.limit_var = tk.BooleanVar(value=True)
        self.verbose_var = tk.BooleanVar(value=True)

        for text, var in [("Sandbox Mode", self.sandbox_var),
                          ("Time Limit (30s)", self.limit_var),
                          ("Verbose", self.verbose_var)]:
            tk.Checkbutton(opts, text=text, variable=var,
                          bg=self.colors['bg_card'],
                          fg=self.colors['text'],
                          selectcolor=self.colors['bg_dark'],
                          activebackground=self.colors['bg_card'],
                          font=('Segoe UI', 10)).pack(side=tk.LEFT, padx=10)

        btn_frame = tk.Frame(main, bg=self.colors['bg_dark'])
        btn_frame.pack(fill=tk.X, pady=5)

        AnimatedButton(btn_frame, "Pre-Analyze", command=self.pre_analyze,
                      bg=self.colors['blue_dark'],
                      hover_bg=self.colors['blue']).pack(side=tk.LEFT, padx=5)
        AnimatedButton(btn_frame, "Run Sandbox", command=self.run_sandbox,
                      bg=self.colors['green_dark'],
                      hover_bg=self.colors['green']).pack(side=tk.LEFT, padx=5)
        AnimatedButton(btn_frame, "Run Real", command=self.run_real,
                      bg=self.colors['red_dark'],
                      hover_bg=self.colors['red'],
                      fg=self.colors['red_bright']).pack(side=tk.LEFT, padx=5)
        AnimatedButton(btn_frame, "Clean", command=self.clean_sandbox,
                      bg=self.colors['bg_light'],
                      hover_bg=self.colors['bg_card'],
                      width=70).pack(side=tk.RIGHT, padx=5)

        out_frame = self.make_label_frame(main, "Output")
        out_frame.pack(fill=tk.BOTH, expand=True, pady=5)

        self.exec_output = self.make_scrolled_text(out_frame)
        self.exec_output.pack(fill=tk.BOTH, expand=True)

    def browse_script(self):
        path = filedialog.askopenfilename(
            title="Select Script",
            filetypes=[("Scripts", "*.sh *.py *.pl *.rb"), ("All", "*.*")])
        if path:
            self.exec_script_entry.delete(0, tk.END)
            self.exec_script_entry.insert(0, path)
            self.script_path = path

    def pre_analyze(self):
        path = self.exec_script_entry.get()
        if not path or not os.path.exists(path):
            messagebox.showwarning("No Script", "Select a valid script")
            return

        self.update_status("Pre-analyzing...")
        self.exec_output.delete(1.0, tk.END)
        self.exec_output.insert(tk.END, "PRE-ANALYSIS\n", 'info')
        self.exec_output.insert(tk.END, "=" * 40 + "\n\n")

        try:
            stat = os.stat(path)
            self.exec_output.insert(tk.END, f"File: {path}\n")
            self.exec_output.insert(tk.END, f"Size: {stat.st_size:,} bytes\n")
            self.exec_output.insert(tk.END, f"Perms: {oct(stat.st_mode)[-3:]}\n")
            self.exec_output.insert(tk.END,
                f"Modified: {datetime.fromtimestamp(stat.st_mtime)}\n\n")
        except Exception as e:
            self.exec_output.insert(tk.END, f"Error: {e}\n", 'danger')
            return

        try:
            with open(path, 'r') as f:
                content = f.read()
            dangers = {'sudo': 'Privilege escalation', 'rm -rf': 'Recursive delete',
                       'dd if=': 'Disk ops', 'chmod 777': 'World-writable'}
            found = [f"  - {d}: {p}" for p, d in dangers.items() if p in content]
            if found:
                self.exec_output.insert(tk.END, "DANGEROUS:\n", 'danger')
                self.exec_output.insert(tk.END, "\n".join(found) + "\n\n", 'warning')
            else:
                self.exec_output.insert(tk.END, "No dangers found\n\n", 'success')
        except Exception:
            pass

        self.update_status("Pre-analysis complete")

    def run_sandbox(self):
        path = self.exec_script_entry.get()
        if not path or not os.path.exists(path):
            messagebox.showwarning("No Script", "Select a valid script")
            return

        self.update_status("Setting up sandbox...")
        self.exec_output.delete(1.0, tk.END)
        self.exec_output.insert(tk.END, "SANDBOX EXECUTION\n", 'info')
        self.exec_output.insert(tk.END, "=" * 40 + "\n\n")

        try:
            sandbox = tempfile.mkdtemp(prefix="cybersuite_", dir=SANDBOX_BASE)
            self.current_sandbox = sandbox
        except PermissionError:
            messagebox.showerror("Permission Denied",
                "Run with: sudo cyber-suite")
            return
        except Exception as e:
            messagebox.showerror("Error", str(e))
            return

        script_name = os.path.basename(path)
        sandbox_script = os.path.join(sandbox, script_name)

        try:
            shutil.copy2(path, sandbox_script)
            os.chmod(sandbox_script, 0o755)
        except Exception as e:
            self.exec_output.insert(tk.END, f"Error: {e}\n", 'danger')
            return

        self.exec_output.insert(tk.END, f"Sandbox: {sandbox}\n")
        self.exec_output.insert(tk.END, f"Script: {sandbox_script}\n\n")

        try:
            timeout = 30 if self.limit_var.get() else None
            ext = os.path.splitext(path)[1].lower()
            cmd = ['python3', sandbox_script] if ext == '.py' else ['bash', sandbox_script]

            self.exec_output.insert(tk.END, f"Running: {' '.join(cmd)}\n")
            self.exec_output.insert(tk.END, "-" * 40 + "\n")
            self.exec_output.update()

            result = subprocess.run(cmd, capture_output=True, text=True,
                                    timeout=timeout, cwd=sandbox)

            self.exec_output.insert(tk.END, result.stdout)
            if result.stderr:
                self.exec_output.insert(tk.END, f"\nSTDERR:\n{result.stderr}", 'warning')

            color = 'success' if result.returncode == 0 else 'danger'
            self.exec_output.insert(tk.END, f"\n{'=' * 40}\n")
            self.exec_output.insert(tk.END, f"Exit: {result.returncode}\n", color)

        except subprocess.TimeoutExpired:
            self.exec_output.insert(tk.END, "\nTIMEOUT!\n", 'danger')
        except Exception as e:
            self.exec_output.insert(tk.END, f"\nError: {e}\n", 'danger')

        self.update_status("Sandbox complete")

    def run_real(self):
        path = self.exec_script_entry.get()
        if not path or not os.path.exists(path):
            messagebox.showwarning("No Script", "Select a valid script")
            return

        if not messagebox.askyesno("WARNING",
            "Run with REAL system access?\nThis could DAMAGE your system!"):
            return

        self.update_status("Running (REAL)...")
        self.exec_output.delete(1.0, tk.END)
        self.exec_output.insert(tk.END, "REAL EXECUTION\n", 'danger')
        self.exec_output.insert(tk.END, "=" * 40 + "\n\n")

        try:
            ext = os.path.splitext(path)[1].lower()
            cmd = ['python3', path] if ext == '.py' else ['bash', path]
            result = subprocess.run(cmd, capture_output=True, text=True)

            self.exec_output.insert(tk.END, result.stdout)
            if result.stderr:
                self.exec_output.insert(tk.END, f"\nSTDERR:\n{result.stderr}", 'warning')

            color = 'success' if result.returncode == 0 else 'danger'
            self.exec_output.insert(tk.END, f"\nExit: {result.returncode}\n", color)
        except Exception as e:
            self.exec_output.insert(tk.END, f"Error: {e}\n", 'danger')

        self.update_status("Real execution complete")

    def clean_sandbox(self):
        if self.current_sandbox and os.path.exists(self.current_sandbox):
            try:
                shutil.rmtree(self.current_sandbox)
                self.current_sandbox = None
                self.update_status("Sandbox cleaned")
            except Exception as e:
                messagebox.showerror("Error", str(e))
        else:
            self.update_status("No sandbox to clean")

    # ==================== PROCESS MANAGEMENT TAB ====================

    def create_process_tab(self):
        tab = self.make_tab_frame(self.notebook)
        self.notebook.add(tab, text="  Process Management  ")

        main = tk.Frame(tab, bg=self.colors['bg_dark'])
        main.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        ctrl = tk.Frame(main, bg=self.colors['bg_dark'])
        ctrl.pack(fill=tk.X, pady=5)

        AnimatedButton(ctrl, "Refresh", command=self.refresh_processes,
                      bg=self.colors['blue_dark'],
                      hover_bg=self.colors['blue']).pack(side=tk.LEFT, padx=5)
        AnimatedButton(ctrl, "Suspicious", command=self.find_suspicious,
                      bg=self.colors['red_dark'],
                      hover_bg=self.colors['red']).pack(side=tk.LEFT, padx=5)
        AnimatedButton(ctrl, "Kill", command=self.kill_process,
                      bg=self.colors['red_dark'],
                      hover_bg=self.colors['red'],
                      fg=self.colors['red_bright']).pack(side=tk.LEFT, padx=5)
        AnimatedButton(ctrl, "Network", command=self.show_network,
                      bg=self.colors['blue_dark'],
                      hover_bg=self.colors['blue']).pack(side=tk.LEFT, padx=5)

        pf = self.make_label_frame(main, "Processes")
        pf.pack(fill=tk.BOTH, expand=True, pady=5)

        columns = ('PID', 'User', 'CPU%', 'MEM%', 'Command')
        self.process_tree = ttk.Treeview(pf, columns=columns,
                                         show='headings', height=15)
        for col in columns:
            self.process_tree.heading(col, text=col)
            self.process_tree.column(col, width=100)

        style = ttk.Style()
        style.configure('.Treeview', background=self.colors['bg_dark'],
                       foreground=self.colors['text'],
                       fieldbackground=self.colors['bg_dark'],
                       font=('Courier', 9), rowheight=25)
        style.configure('Treeview.Heading',
                       background=self.colors['bg_card'],
                       foreground=self.colors['text'],
                       font=('Segoe UI', 10, 'bold'))

        scrollbar = ttk.Scrollbar(pf, orient=tk.VERTICAL,
                                  command=self.process_tree.yview)
        self.process_tree.configure(yscrollcommand=scrollbar.set)
        self.process_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        df = self.make_label_frame(main, "Details")
        df.pack(fill=tk.X, pady=5)

        self.detail_display = self.make_scrolled_text(df)
        self.detail_display.pack(fill=tk.X)

        self.process_tree.bind('<<TreeviewSelect>>', self.show_process_details)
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
                parts = line.split(None, 10)
                if len(parts) >= 11:
                    self.process_tree.insert('', 'end', values=(
                        parts[1], parts[0], parts[2], parts[3], parts[10]))
                    count += 1
            self.update_status(f"{count} processes loaded")
        except Exception as e:
            self.update_status(f"Error: {e}", self.colors['red_bright'])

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
                "Files:\n" + '\n'.join(r.stdout.split('\n')[:5]) + "\n\n")

            r = subprocess.run(['lsof', '-i', '-P', '-n', '-p', pid],
                               capture_output=True, text=True)
            if r.stdout.strip():
                self.detail_display.insert(tk.END, "Network:\n" + r.stdout, 'info')
        except PermissionError:
            self.detail_display.insert(tk.END, "Permission denied\n", 'danger')
        except Exception as e:
            self.detail_display.insert(tk.END, f"Error: {e}\n", 'danger')

    def find_suspicious(self):
        self.update_status("Scanning...")
        self.detail_display.delete(1.0, tk.END)
        self.detail_display.insert(tk.END, "SUSPICIOUS PROCESSES\n", 'danger')
        self.detail_display.insert(tk.END, "=" * 40 + "\n\n")

        try:
            r = subprocess.run(
                'ps aux | grep -E "/tmp|/dev/shm" | grep -v grep',
                shell=True, capture_output=True, text=True)
            if r.stdout.strip():
                self.detail_display.insert(tk.END,
                    "Processes from /tmp:\n", 'warning')
                self.detail_display.insert(tk.END, r.stdout[:500] + "\n\n", 'warning')
            else:
                self.detail_display.insert(tk.END,
                    "No /tmp processes\n", 'success')

            r = subprocess.run('ps aux --sort=-%mem | head -5',
                               shell=True, capture_output=True, text=True)
            self.detail_display.insert(tk.END, "Top memory:\n")
            self.detail_display.insert(tk.END, r.stdout + "\n")
        except Exception as e:
            self.detail_display.insert(tk.END, f"Error: {e}\n", 'danger')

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
            messagebox.showinfo("Done", f"Killed {pid}")
            self.refresh_processes()
        except PermissionError:
            messagebox.showerror("Denied",
                "Run with: sudo cyber-suite")
        except ProcessLookupError:
            messagebox.showerror("Error", f"PID {pid} not found")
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
            lines = r.stdout.split('\n')
            self.detail_display.insert(tk.END,
                f"Established ({len(lines)-1}):\n")
            for line in lines[:20]:
                self.detail_display.insert(tk.END, line + "\n")
        except PermissionError:
            self.detail_display.insert(tk.END, "Permission denied\n", 'danger')
        except Exception as e:
            self.detail_display.insert(tk.END, f"Error: {e}\n", 'danger')

        self.update_status("Network displayed")

    # ==================== DASHBOARD TAB ====================

    def create_dashboard_tab(self):
        tab = self.make_tab_frame(self.notebook)
        self.notebook.add(tab, text="  Dashboard  ")

        main = tk.Frame(tab, bg=self.colors['bg_dark'])
        main.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)

        title_frame = tk.Frame(main, bg=self.colors['bg_dark'])
        title_frame.pack(fill=tk.X, pady=(0, 20))

        tk.Label(title_frame, text=APP_NAME,
                bg=self.colors['bg_dark'], fg=self.colors['accent'],
                font=('Segoe UI', 24, 'bold')).pack(anchor=tk.W)
        tk.Label(title_frame, text=f"v{APP_VERSION} | Security Dashboard",
                bg=self.colors['bg_dark'], fg=self.colors['text_dim'],
                font=('Segoe UI', 10)).pack(anchor=tk.W)

        sys_info = self.make_label_frame(main, "System")
        sys_info.pack(fill=tk.X, pady=5)

        uname = os.uname()
        try:
            user = os.getlogin()
        except Exception:
            user = os.environ.get('USER', 'unknown')

        root_status = "Yes" if os.geteuid() == 0 else "No"
        root_color = self.colors['green_bright'] if os.geteuid() == 0 else self.colors['red_bright']

        info_frame = tk.Frame(sys_info, bg=self.colors['bg_card'])
        info_frame.pack(fill=tk.X)

        labels = [
            (f"Hostname:     {uname.nodename}", self.colors['text']),
            (f"OS:           {uname.sysname} {uname.release}", self.colors['text']),
            (f"Architecture: {uname.machine}", self.colors['text']),
            (f"User:         {user}", self.colors['text']),
            (f"Root:         {root_status}", root_color),
            (f"Date:         {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}", self.colors['text_dim']),
        ]

        for text, color in labels:
            tk.Label(info_frame, text=f"  {text}", bg=self.colors['bg_card'],
                    fg=color, font=('Courier', 10)).pack(anchor=tk.W)

        quick = self.make_label_frame(main, "Quick Actions")
        quick.pack(fill=tk.X, pady=5)

        qf = tk.Frame(quick, bg=self.colors['bg_card'])
        qf.pack(fill=tk.X)

        AnimatedButton(qf, "Wipe Logs", command=self.quick_wipe_logs,
                      bg=self.colors['red_dark'],
                      hover_bg=self.colors['red']).pack(side=tk.LEFT, padx=5)
        AnimatedButton(qf, "Audit", command=self.run_audit,
                      bg=self.colors['green_dark'],
                      hover_bg=self.colors['green']).pack(side=tk.LEFT, padx=5)
        AnimatedButton(qf, "SUID", command=self.find_suid,
                      bg=self.colors['blue_dark'],
                      hover_bg=self.colors['blue']).pack(side=tk.LEFT, padx=5)
        AnimatedButton(qf, "System Check", command=self.check_system,
                      bg=self.colors['blue_dark'],
                      hover_bg=self.colors['blue']).pack(side=tk.LEFT, padx=5)

        self.dashboard_output = self.make_scrolled_text(main)
        self.dashboard_output.pack(fill=tk.BOTH, expand=True, pady=5)

    def quick_wipe_logs(self):
        if not messagebox.askyesno("WARNING",
            "Wipe ALL logs? This is irreversible!"):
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
                        f"Denied: {log}\n", 'danger')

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
                f"SUID ({len(files)} shown):\n", 'info')
            for f in files:
                self.dashboard_output.insert(tk.END, f"  {f}\n")
            self.dashboard_output.insert(tk.END, "\n")
        except subprocess.TimeoutExpired:
            self.dashboard_output.insert(tk.END, "SUID timed out\n\n", 'warning')
        except Exception as e:
            self.dashboard_output.insert(tk.END, f"Error: {e}\n\n", 'danger')

        try:
            r = subprocess.run(
                ['find', '/', '-perm', '-o+w', '-type', 'f',
                 '-not', '-path', '/proc/*', '-not', '-path', '/sys/*'],
                capture_output=True, text=True, timeout=10)
            files = [f for f in r.stdout.split('\n') if f.strip()][:5]
            self.dashboard_output.insert(tk.END,
                f"World-writable ({len(files)}):\n", 'warning')
            for f in files:
                self.dashboard_output.insert(tk.END, f"  {f}\n")
        except Exception:
            pass

        self.dashboard_output.insert(tk.END, "\nAudit complete!\n", 'success')
        self.update_status("Audit complete")

    def find_suid(self):
        self.update_status("Finding SUID...")
        self.dashboard_output.delete(1.0, tk.END)
        self.dashboard_output.insert(tk.END, "SUID FILES\n", 'info')
        self.dashboard_output.insert(tk.END, "=" * 40 + "\n\n")

        try:
            r = subprocess.run(['find', '/', '-perm', '-4000', '-type', 'f', '-ls'],
                               capture_output=True, text=True, timeout=15)
            self.dashboard_output.insert(tk.END, r.stdout[:1500])
            count = len([f for f in r.stdout.split('\n') if f.strip()])
            self.dashboard_output.insert(tk.END, f"\n{count} files\n", 'info')
        except subprocess.TimeoutExpired:
            self.dashboard_output.insert(tk.END, "Timed out\n", 'warning')
        except Exception as e:
            self.dashboard_output.insert(tk.END, f"Error: {e}\n", 'danger')

        self.update_status("SUID complete")

    def check_system(self):
        self.update_status("Checking system...")
        self.dashboard_output.delete(1.0, tk.END)
        self.dashboard_output.insert(tk.END, "SYSTEM CHECK\n", 'info')
        self.dashboard_output.insert(tk.END, "=" * 40 + "\n\n")

        tools = [
            ('shellcheck', 'ShellCheck'), ('nmap', 'Nmap'),
            ('nikto', 'Nikto'), ('sqlmap', 'SQLMap'),
            ('hydra', 'Hydra'), ('john', 'John'),
            ('hashcat', 'Hashcat'), ('metasploit', 'Metasploit'),
        ]

        for cmd, name in tools:
            try:
                r = subprocess.run(['which', cmd], capture_output=True, text=True)
                status = 'success' if r.returncode == 0 else 'warning'
                mark = '[+]' if r.returncode == 0 else '[-]'
                self.dashboard_output.insert(tk.END,
                    f"  {mark} {name}\n", status)
            except Exception:
                self.dashboard_output.insert(tk.END, f"  [-] {name}\n", 'warning')

        self.dashboard_output.insert(tk.END, "\n")
        self.update_status("System check complete")


def main():
    root = tk.Tk()
    CyberSuitePro(root)
    root.mainloop()


if __name__ == "__main__":
    main()
