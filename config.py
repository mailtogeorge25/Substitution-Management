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

# Font Configurations
FONT_TITLE = ("Segoe UI", 18, "bold")
FONT_HEADER = ("Segoe UI", 14, "bold")
FONT_SUBHEADER = ("Segoe UI", 11, "bold")
FONT_BODY = ("Segoe UI", 10)
FONT_BODY_BOLD = ("Segoe UI", 10, "bold")
FONT_SMALL = ("Segoe UI", 9)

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
LEAVE_TYPES = ["Casual Leave", "Sick Leave", "Earned Leave", "Duty Leave", "Other"]
