import os
import json

# Database Default Configuration
DB_CONFIG_FILE = os.path.join(os.path.dirname(__file__), "db_config.json")

DEFAULT_DB_CONFIG = {
    "host": "localhost",
    "user": "root",
    "password": "mysql",
    "database": "school_management_db",
    "port": 3306
}

def get_db_config():
    """Load DB configuration from JSON file or return defaults."""
    if os.path.exists(DB_CONFIG_FILE):
        try:
            with open(DB_CONFIG_FILE, "r") as f:
                config = json.load(f)
                return config
        except Exception:
            return DEFAULT_DB_CONFIG.copy()
    return DEFAULT_DB_CONFIG.copy()

def save_db_config(config):
    """Save DB configuration to JSON file."""
    try:
        with open(DB_CONFIG_FILE, "w") as f:
            json.dump(config, f, indent=4)
        return True
    except Exception as e:
        print(f"Error saving DB config: {e}")
        return False

import platform
import tkinter as tk
from tkinter import ttk

IS_MAC = platform.system() == "Darwin"

# UI Color Scheme & Styling Constants
COLOR_PRIMARY = "#1E293B"       # Dark Navy Slate
COLOR_SECONDARY = "#3B82F6"     # Bright Blue Accent
COLOR_ACCENT = "#10B981"        # Emerald Green
COLOR_WARNING = "#F59E0B"       # Amber / Orange
COLOR_DANGER = "#EF4444"        # Red
COLOR_BG_LIGHT = "#F8FAFC"      # Off white background
COLOR_CARD_BG = "#FFFFFF"       # Pure white for cards
COLOR_TEXT_MAIN = "#0F172A"     # Deep dark text
COLOR_TEXT_MUTED = "#64748B"    # Muted grey text
COLOR_SIDEBAR = "#0F172A"       # Dark sidebar background
COLOR_SIDEBAR_TEXT = "#E2E8F0" # Light sidebar text

# Font Configurations (Adapts automatically between Windows and macOS)
FONT_FAMILY = "Helvetica Neue" if IS_MAC else "Segoe UI"
FONT_TITLE = (FONT_FAMILY, 18, "bold")
FONT_HEADER = (FONT_FAMILY, 14, "bold")
FONT_SUBHEADER = (FONT_FAMILY, 11, "bold")
FONT_BODY = (FONT_FAMILY, 10)
FONT_BODY_BOLD = (FONT_FAMILY, 10, "bold")
FONT_SMALL = (FONT_FAMILY, 9)

# Cross-platform Button (Ensures full bg/fg color rendering on macOS & Windows)
if IS_MAC:
    try:
        import tkmacosx
        class Button(tkmacosx.Button):
            def __init__(self, master=None, cnf={}, **kw):
                if "borderless" not in kw:
                    kw["borderless"] = 1
                super().__init__(master, cnf, **kw)
    except ImportError:
        Button = tk.Button
else:
    Button = tk.Button

def setup_ttk_styles(root=None):
    """Configures clean, consistent TTK styling across macOS and Windows."""
    try:
        style = ttk.Style(root)
        if IS_MAC and "clam" in style.theme_names():
            style.theme_use("clam")
        style.configure("Treeview",
                        font=FONT_BODY,
                        rowheight=26,
                        background=COLOR_CARD_BG,
                        foreground=COLOR_TEXT_MAIN,
                        fieldbackground=COLOR_CARD_BG)
        style.configure("Treeview.Heading",
                        font=FONT_BODY_BOLD,
                        background="#E2E8F0",
                        foreground=COLOR_TEXT_MAIN)
        style.map("Treeview",
                  background=[("selected", COLOR_SECONDARY)],
                  foreground=[("selected", "#FFFFFF")])
    except Exception as e:
        print(f"TTK style configuration notice: {e}")

# School Timetable Constants
DAYS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday"]
PERIODS = [1, 2, 3, 4, 5, 6, 7, 8]
CLASSES = ["1", "2", "3", "4", "5", "6", "7", "8", "9", "10", "11", "12"]
DIVISIONS = ["A", "B", "C"]
SUBJECTS = [
    "Mathematics", "Physics", "Chemistry", "Biology",
    "Computer Science", "English", "Social Science", "Hindi",
    "Physical Education", "Science", "Environmental Studies"
]
# Substitution Rules & Constraints
# Prevent re-substituting an already substituted class slot (Always enforced)
PREVENT_RE_SUBSTITUTION_OF_SLOT = True

# Max substitutions allowed for a single class (e.g. 10-A) in a single day.
# Set to 1 if once a class is substituted in any period, it cannot be substituted again that day.
# Set to None to allow each period of that class to be substituted once (while still blocking re-substituting any period).
MAX_SUBS_PER_CLASS_PER_DAY = None

LEAVE_TYPES = ["Casual Leave", "Sick Leave", "Earned Leave", "Duty Leave", "Other"]
