# Automate Notifier (pyAutoGUI) - Linux Setup Guide

This project automates sending messages to LINE groups using Python and pyAutoGUI.  
**This guide covers setup for Linux environments.**

---

## 1. Prerequisites

- **Python 3.8+** (recommended: Python 3.10 or newer)
- **pip** (Python package manager)
- **LINE Desktop** installed and logged in
- **X11 Desktop Environment** (required for GUI automation)

---

## 2. System Dependencies

Install the following system packages:

```bash
sudo apt-get update
sudo apt-get install -y python3 python3-pip python3-tk python3-dev wmctrl xdotool
```

- `python3-tk` is required for the GUI launcher.
- `wmctrl` and `xdotool` are used for window management on Linux.

---

## 3. Clone the Repository

```bash
git clone https://lm.tcctech.us/Line-notify/automate-notifier-pyAutoGUI.git
cd automate-notifier-pyAutoGUI
```

---

## 4. Create and Activate a Python Virtual Environment

```bash
python3 -m venv .venv
source venv/bin/activate
```

---

## 5. Install Python Dependencies

```bash
pip install --upgrade pip
pip install -r requirements.txt
```

---

## 6. Configuration

- Edit `config.json` to match your environment (e.g., `backend_api` URL, asset paths, etc.).
- Ensure `"os": "linux"` is set in `config.json`.

---

## 7. Assets

- The `assets/` folder contains required images for screen detection.
- Make sure all image paths in `config.json` are correct.

---

## 8. Running the Application

### Option 1: GUI Launcher

```bash
python gui_launcher.py
```
- This opens a simple GUI to start/stop the automation script and toggle debug mode.

### Option 2: Direct Script

```bash
python automate.py
```

## 9. Uninstall

To remove the virtual environment and dependencies:

```bash
deactivate
rm -rf venv
```
