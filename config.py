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

# School Branding
SCHOOL_NAME = "GOOD SHEPHERD'S CENTRAL SCHOOL"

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

class PlaceholderEntry(tk.Entry):
    """
    Modern Entry widget with visible, elegant placeholder text and dark-mode safety.
    Guarantees that placeholders and text are crisp and visible regardless of macOS Light/Dark Mode.
    """
    def __init__(self, master=None, placeholder="", is_password=False, font=None, **kwargs):
        self.placeholder = placeholder
        self.is_password = is_password
        self._has_placeholder = False
        self.default_fg = kwargs.pop("fg", COLOR_TEXT_MAIN)
        self.placeholder_fg = "#94A3B8"  # Slate grey placeholder color

        kwargs.setdefault("bg", COLOR_CARD_BG)
        kwargs.setdefault("insertbackground", COLOR_TEXT_MAIN)
        kwargs.setdefault("relief", "solid")
        kwargs.setdefault("bd", 1)
        kwargs.setdefault("highlightthickness", 1)
        kwargs.setdefault("highlightbackground", "#CBD5E1")
        kwargs.setdefault("highlightcolor", COLOR_SECONDARY)

        super().__init__(master, font=font or FONT_BODY, fg=self.default_fg, **kwargs)

        self.bind("<FocusIn>", self._on_focus_in)
        self.bind("<FocusOut>", self._on_focus_out)

        if placeholder:
            self._put_placeholder()

    def _put_placeholder(self):
        if not super().get():
            self._has_placeholder = True
            if self.is_password:
                self.config(show="")
            self.config(fg=self.placeholder_fg)
            super().delete(0, tk.END)
            super().insert(0, self.placeholder)

    def _on_focus_in(self, event=None):
        if self._has_placeholder:
            super().delete(0, tk.END)
            if self.is_password:
                self.config(show="•")
            self.config(fg=self.default_fg)
            self._has_placeholder = False

    def _on_focus_out(self, event=None):
        if not super().get():
            self._put_placeholder()

    def get(self):
        if self._has_placeholder:
            return ""
        return super().get()

    def delete(self, first, last=None):
        self._has_placeholder = False
        super().delete(first, last)
        if (first == 0 or str(first) == "0") and (last is None or last == tk.END or str(last) == "end") and self.placeholder:
            try:
                if self.focus_get() != self:
                    self._put_placeholder()
            except Exception:
                self._put_placeholder()

    def insert(self, index, string):
        if not string:
            return
        if self._has_placeholder:
            super().delete(0, tk.END)
            if self.is_password:
                self.config(show="•")
            self.config(fg=self.default_fg)
            self._has_placeholder = False
        super().insert(index, string)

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

        # Style standard TEntry and TCombobox to avoid macOS Dark Mode invisible text
        style.configure("TEntry",
                        foreground=COLOR_TEXT_MAIN,
                        fieldbackground=COLOR_CARD_BG,
                        insertcolor=COLOR_TEXT_MAIN)
        style.configure("TCombobox",
                        foreground=COLOR_TEXT_MAIN,
                        fieldbackground=COLOR_CARD_BG,
                        insertcolor=COLOR_TEXT_MAIN)
        style.map("TCombobox",
                  fieldbackground=[("readonly", COLOR_CARD_BG)],
                  selectbackground=[("readonly", COLOR_SECONDARY)],
                  selectforeground=[("readonly", "#FFFFFF")],
                  foreground=[("readonly", COLOR_TEXT_MAIN)])
    except Exception as e:
        print(f"TTK style configuration notice: {e}")

# School Timetable Constants
DAYS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday"]
PERIODS = [1, 2, 3, 4, 5, 6, 7, 8]
CLASSES = ["1", "2", "3", "4", "5", "6", "7", "8", "9", "10", "11", "12"]
DIVISIONS = ["A", "B", "C"]
def normalize_subject(subj):
    """Normalize subject name to handle common synonyms (e.g. Maths and Mathematics are identical)."""
    if not subj:
        return ""
    s = str(subj).strip()
    if s.lower() in ("maths", "mathematics", "math"):
        return "Mathematics"
    return s

def are_same_subject(subj1, subj2):
    """Check if two subject names represent the same subject."""
    if not subj1 or not subj2:
        return False
    return normalize_subject(subj1).lower() == normalize_subject(subj2).lower()

SUBJECTS = [
    "Mathematics", "Physics", "Chemistry", "Biology",
    "Computer Science", "Computer", "IT", "English", "Hindi",
    "Malayalam", "Social Science", "Science", "Environmental Studies",
    "Accountancy", "Music", "Art", "Physical Education", "Library",
    "GK", "VE"
]
# Substitution Rules & Constraints
# Prevent re-substituting an already substituted class slot (Always enforced)
PREVENT_RE_SUBSTITUTION_OF_SLOT = True

# Max substitutions allowed for a single class (e.g. 10-A) in a single day.
# Set to 1 if once a class is substituted in any period, it cannot be substituted again that day.
# Set to None to allow each period of that class to be substituted once (while still blocking re-substituting any period).
MAX_SUBS_PER_CLASS_PER_DAY = None

LEAVE_TYPES = ["Casual Leave", "Sick Leave", "Earned Leave", "Duty Leave", "Other"]

# DatePicker Widget Export
from datepicker import DatePickerEntry, CalendarPopup
