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
IS_WINDOWS = platform.system() == "Windows"

# Windows High-DPI Awareness (Crucial for school PC monitors and high-DPI displays)
if IS_WINDOWS:
    try:
        import ctypes
        # SetProcessDpiAwareness: 1 = System DPI aware, 2 = Per-monitor DPI aware
        try:
            ctypes.windll.shcore.SetProcessDpiAwareness(1)
        except Exception:
            ctypes.windll.user32.SetProcessDPIAware()
    except Exception:
        pass

# UI Color Scheme & Styling Constants (Modern 2026 Enterprise SaaS Palette)
COLOR_PRIMARY = "#0F172A"       # Deep Slate Navy
COLOR_SECONDARY = "#2563EB"     # Royal Blue Accent
COLOR_ACCENT = "#059669"        # Emerald Green
COLOR_WARNING = "#D97706"       # Amber / Orange
COLOR_DANGER = "#DC2626"        # Red
COLOR_BG_LIGHT = "#F8FAFC"      # Clean Slate Off-White
COLOR_CARD_BG = "#FFFFFF"       # Pure white for cards
COLOR_CARD_BORDER = "#E2E8F0"   # Soft clean border
COLOR_TEXT_MAIN = "#0F172A"     # Deep dark text
COLOR_TEXT_MUTED = "#64748B"    # Muted grey text
COLOR_SIDEBAR = "#0F172A"       # Dark sidebar background
COLOR_SIDEBAR_HOVER = "#1E293B" # Sidebar hover background
COLOR_SIDEBAR_TEXT = "#F1F5F9"  # Crisp sidebar text
COLOR_SIDEBAR_MUTED = "#94A3B8" # Sidebar secondary text

# Badge Color Sets
COLOR_BADGE_BLUE_BG = "#EFF6FF"
COLOR_BADGE_BLUE_FG = "#1D4ED8"
COLOR_BADGE_GREEN_BG = "#ECFDF5"
COLOR_BADGE_GREEN_FG = "#065F46"
COLOR_BADGE_AMBER_BG = "#FFFBEB"
COLOR_BADGE_AMBER_FG = "#92400E"
COLOR_BADGE_RED_BG = "#FEF2F2"
COLOR_BADGE_RED_FG = "#991B1B"

# Responsive Font Configurations (Adapts automatically between Windows and macOS)
FONT_FAMILY = "Helvetica Neue" if IS_MAC else "Segoe UI"
FONT_TITLE = (FONT_FAMILY, 15, "bold")
FONT_HEADER = (FONT_FAMILY, 12, "bold")
FONT_SUBHEADER = (FONT_FAMILY, 10, "bold")
FONT_BODY = (FONT_FAMILY, 10)
FONT_BODY_BOLD = (FONT_FAMILY, 10, "bold")
FONT_SMALL = (FONT_FAMILY, 9)

# School Branding
SCHOOL_NAME = "GOOD SHEPHERD'S CENTRAL SCHOOL"

def setup_adaptive_window(window, base_width, base_height, min_width=None, min_height=None, allow_resize=True, auto_maximize_compact=False):
    """
    Dynamically configures window geometry, aspect ratio, min-size, and centering
    to fit any display resolution (e.g. 1366x768, 1280x720, 1920x1080) and scaling.
    Prevents windows or UI buttons from overflowing the screen or hiding behind taskbars.
    """
    window.update_idletasks()
    
    screen_w = window.winfo_screenwidth()
    screen_h = window.winfo_screenheight()

    work_x = 0
    work_y = 0
    usable_w = screen_w
    usable_h = screen_h

    # Query OS-specific work area (excludes taskbar/dock and system panels)
    if IS_WINDOWS:
        try:
            import ctypes
            from ctypes import wintypes
            rect = wintypes.RECT()
            # SPI_GETWORKAREA = 0x0030
            if ctypes.windll.user32.SystemParametersInfoW(0x0030, 0, ctypes.byref(rect), 0):
                work_x = rect.left
                work_y = rect.top
                usable_w = max(480, rect.right - rect.left)
                usable_h = max(380, rect.bottom - rect.top)
            else:
                usable_h = max(380, screen_h - 85)
                usable_w = max(480, screen_w - 20)
        except Exception:
            usable_h = max(380, screen_h - 85)
            usable_w = max(480, screen_w - 20)
    elif IS_MAC:
        usable_h = max(380, screen_h - 75)
        usable_w = max(480, screen_w - 30)
    else:
        usable_h = max(380, screen_h - 80)
        usable_w = max(480, screen_w - 20)

    # Determine optimal responsive dimensions
    target_w = min(base_width, usable_w)
    target_h = min(base_height, usable_h)

    # Calculate default min dimensions if not specified
    if min_width is None:
        min_w = min(target_w, 750)
    else:
        min_w = min(min_width, target_w)

    if min_height is None:
        min_h = min(target_h, 450)
    else:
        min_h = min(min_height, target_h)

    # Set minsize so window cannot be shrunk to unusable state
    window.minsize(min_w, min_h)
    window.resizable(allow_resize, allow_resize)

    # Center window within the visible work area (guarantees no taskbar occlusion)
    x = work_x + max(0, (usable_w - target_w) // 2)
    y = work_y + max(0, (usable_h - target_h) // 2)
    window.geometry(f"{target_w}x{target_h}+{x}+{y}")

    # For compact screens (e.g. 1366x768 or 1280x720 in school computer labs),
    # auto-maximize dashboard windows so they utilize the full monitor cleanly
    if auto_maximize_compact and (screen_w <= 1366 or screen_h <= 768):
        try:
            if platform.system() == "Windows":
                window.state("zoomed")
            elif platform.system() == "Linux":
                window.attributes("-zoomed", True)
        except Exception:
            pass

class ScrollableFrame(tk.Frame):
    """
    A pure-Tkinter scrollable frame that automatically adds a vertical scrollbar
    and binds mousewheel scrolling. Compatible with all platforms.
    """
    def __init__(self, container, bg=None, *args, **kwargs):
        super().__init__(container, bg=bg, *args, **kwargs)
        self.canvas = tk.Canvas(self, bg=bg, bd=0, highlightthickness=0)
        self.scrollbar = ttk.Scrollbar(self, orient="vertical", command=self.canvas.yview)
        self.scrollable_content = tk.Frame(self.canvas, bg=bg)

        self.scrollable_content.bind(
            "<Configure>",
            lambda e: self.canvas.configure(scrollregion=self.canvas.bbox("all"))
        )

        self._canvas_window = self.canvas.create_window((0, 0), window=self.scrollable_content, anchor="nw")

        def _on_canvas_configure(event):
            self.canvas.itemconfig(self._canvas_window, width=event.width)

        self.canvas.bind("<Configure>", _on_canvas_configure)
        self.canvas.configure(yscrollcommand=self.scrollbar.set)

        self.canvas.pack(side="left", fill="both", expand=True)
        self.scrollbar.pack(side="right", fill="y")

        self._bind_mousewheel(self)
        self._bind_mousewheel(self.canvas)
        self._bind_mousewheel(self.scrollable_content)

    def _bind_mousewheel(self, widget):
        widget.bind("<MouseWheel>", self._on_mousewheel, add="+")
        widget.bind("<Button-4>", self._on_mousewheel_linux, add="+")
        widget.bind("<Button-5>", self._on_mousewheel_linux, add="+")

    def _on_mousewheel(self, event):
        if event.delta:
            delta = int(-1 * (event.delta / 120)) if abs(event.delta) >= 120 else int(-1 * event.delta)
            self.canvas.yview_scroll(delta, "units")

    def _on_mousewheel_linux(self, event):
        if event.num == 4:
            self.canvas.yview_scroll(-1, "units")
        elif event.num == 5:
            self.canvas.yview_scroll(1, "units")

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

def create_card_frame(parent, padx=14, pady=12, bg=None, **kwargs):
    """Creates a clean, flat, modern card frame with crisp 1px border."""
    bg_color = bg or COLOR_CARD_BG
    return tk.Frame(parent, bg=bg_color, bd=1, relief=tk.SOLID, highlightbackground=COLOR_CARD_BORDER, highlightthickness=1, padx=padx, pady=pady, **kwargs)

def create_metric_chip(parent, title, value="0", icon="", bg_col=None, fg_col=None, border_col=None):
    """Creates a modern SaaS KPI metric chip."""
    b_bg = bg_col or COLOR_BADGE_BLUE_BG
    b_fg = fg_col or COLOR_BADGE_BLUE_FG
    b_border = border_col or b_bg
    card = tk.Frame(parent, bg=b_bg, bd=1, relief=tk.SOLID, highlightbackground=b_border, highlightthickness=1, padx=12, pady=7)
    top_r = tk.Frame(card, bg=b_bg)
    top_r.pack(fill=tk.X)
    if icon:
        lbl_ic = tk.Label(top_r, text=icon, font=(FONT_FAMILY, 9), bg=b_bg)
        lbl_ic.pack(side=tk.LEFT)
    lbl_t = tk.Label(top_r, text=f" {title}", font=(FONT_FAMILY, 8, "bold"), fg=b_fg, bg=b_bg)
    lbl_t.pack(side=tk.LEFT)
    lbl_val = tk.Label(card, text=str(value), font=(FONT_FAMILY, 15, "bold"), fg=b_fg, bg=b_bg)
    lbl_val.pack(anchor=tk.W, pady=(2, 0))
    return card, lbl_val

def setup_ttk_styles(root=None):
    """Configures clean, modern TTK styling across macOS and Windows."""
    try:
        style = ttk.Style(root)
        if IS_MAC and "clam" in style.theme_names():
            style.theme_use("clam")
        
        # Modern Flat Treeview
        style.configure("Treeview",
                        font=(FONT_FAMILY, 9),
                        rowheight=28,
                        background=COLOR_CARD_BG,
                        foreground=COLOR_TEXT_MAIN,
                        fieldbackground=COLOR_CARD_BG,
                        borderwidth=0)
        style.configure("Treeview.Heading",
                        font=(FONT_FAMILY, 9, "bold"),
                        background="#F1F5F9",
                        foreground="#334155",
                        relief="flat",
                        padding=(6, 6))
        style.map("Treeview",
                  background=[("selected", COLOR_SECONDARY)],
                  foreground=[("selected", "#FFFFFF")])
        style.map("Treeview.Heading",
                  background=[("active", "#E2E8F0")])

        # Modern Progressbar
        style.configure("Horizontal.TProgressbar",
                        troughcolor="#E2E8F0",
                        background=COLOR_ACCENT,
                        lightcolor=COLOR_ACCENT,
                        darkcolor=COLOR_ACCENT,
                        bordercolor="#E2E8F0",
                        thickness=10)

        # Style standard TEntry and TCombobox to avoid macOS Dark Mode invisible text
        style.configure("TEntry",
                        foreground=COLOR_TEXT_MAIN,
                        fieldbackground=COLOR_CARD_BG,
                        insertcolor=COLOR_TEXT_MAIN,
                        padding=4)
        style.configure("TCombobox",
                        foreground=COLOR_TEXT_MAIN,
                        fieldbackground=COLOR_CARD_BG,
                        insertcolor=COLOR_TEXT_MAIN,
                        padding=4)
        style.map("TCombobox",
                  fieldbackground=[("readonly", COLOR_CARD_BG)],
                  selectbackground=[("readonly", COLOR_SECONDARY)],
                  selectforeground=[("readonly", "#FFFFFF")],
                  foreground=[("readonly", COLOR_TEXT_MAIN)])
    except Exception as e:
        print(f"TTK style configuration notice: {e}")

# School Timetable Constants
DAYS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday"]
PERIODS = [1, 2, 3, 4, 5, 6, 7, 8, 9]
CLASSES = ["1", "2", "3", "4", "5", "6", "7", "8", "9", "10", "11", "12"]
DIVISIONS = ["A", "B", "C", "SCI", "COM"]

SUBJECTS = [
    "Maths", "Physics", "Chemistry", "Biology",
    "Computer Science", "Computer", "IT", "English", "Hindi",
    "Malayalam", "Social Science", "Science", "Environmental Studies",
    "Accountancy", "Business", "Business Studies", "Economics",
    "Music", "Art", "Physical Education", "Library",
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
