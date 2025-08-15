import tkinter as tk
from tkinter import messagebox
import json
import subprocess
import os
import sys

if getattr(sys, 'frozen', False): 
    BASE_DIR = os.path.dirname(sys.executable)
else: 
    BASE_DIR = os.path.abspath(".")

CONFIG_PATH = os.path.join(BASE_DIR, "config.json")
SCRIPT_PATH = os.path.join(BASE_DIR, "automate.exe")

def load_config():
    with open(CONFIG_PATH, 'r', encoding='utf-8') as f:
        return json.load(f)

def save_config(config):
    with open(CONFIG_PATH, 'w', encoding='utf-8') as f:
        json.dump(config, f, indent=2)

def start_script():
    global proc
    proc = subprocess.Popen([SCRIPT_PATH])

def stop_script():
    global proc
    if proc and proc.poll() is None:
        subprocess.run(["taskkill", "/F", "/T", "/PID", str(proc.pid)])
        messagebox.showinfo("Script Stopped", "Automate.exe was stopped")

def restart_script():
    stop_script()
    start_script()

def on_toggle():
    config = load_config()
    config['debugged_mode'] = var.get()
    save_config(config)

root = tk.Tk()
root.title("Automate Debug Config")
root.geometry("400x175")

var = tk.BooleanVar()
config = load_config()

if config.get('debugged_mode', True) != False:
    config['debugged_mode'] = False
    save_config(config)

var.set(config['debugged_mode'])

debug_frame = tk.Frame(root)
debug_frame.pack(pady=10)

tk.Label(debug_frame, text="Debugged Mode:", font=("Segoe UI", 12)).pack(side="left", padx=(0, 10))
tk.Checkbutton(debug_frame, text="Enable", variable=var, command=on_toggle, font=("Segoe UI", 12)).pack(side="left")

button_frame = tk.Frame(root)
button_frame.pack(pady=20, fill="x", expand=True)

tk.Button(
    button_frame, text="Start Script", command=start_script,
    font=("Segoe UI", 12), height=2, width=5
).pack(side="left", padx=10, ipadx=10, ipady=10, fill="x", expand=True)

tk.Button(
    button_frame, text="Restart Script", command=restart_script,
    font=("Segoe UI", 12), height=2, width=5
).pack(side="left", padx=10, ipadx=10, ipady=10, fill="x", expand=True)

tk.Button(
    button_frame, text="Stop Script", command=stop_script,
    font=("Segoe UI", 12), height=2, width=5
).pack(side="left", padx=10, ipadx=10, ipady=10, fill="x", expand=True)

proc = None

root.mainloop()