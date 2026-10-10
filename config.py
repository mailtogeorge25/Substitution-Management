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

# CustomTkinter Modern UI & High-DPI Auto-Scaling Engine
try:
    import customtkinter as ctk
    HAS_CUSTOMTKINTER = True
    ctk.set_appearance_mode("Light")
    ctk.set_default_color_theme("blue")
except ImportError:
    ctk = None
    HAS_CUSTOMTKINTER = False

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

# UI Color Scheme & Styling Constants (Modern Flat B2B SaaS Palette)
COLOR_PRIMARY = "#0F172A"       # Dark Slate Header & Shell (#0F172A)
COLOR_SECONDARY = "#2563EB"     # Primary CTA / Deep Blue (#2563EB)
COLOR_ACCENT = "#10B981"        # Emerald Success & Online Status (#10B981)
COLOR_WARNING = "#F59E0B"       # Amber Warning / Pending (#F59E0B)
COLOR_DANGER = "#EF4444"        # Rose Destructive / Danger (#EF4444)
COLOR_BG_LIGHT = "#F8FAFC"      # Clean Slate Canvas Background (#F8FAFC)
COLOR_CARD_BG = "#FFFFFF"       # Crisp White Elevated Card (#FFFFFF)
COLOR_CARD_BORDER = "#E2E8F0"   # Subtle 1px Border Tone (#E2E8F0)
COLOR_INPUT_BORDER = "#CBD5E1"  # Input 1px Border Tone (#CBD5E1)
COLOR_TEXT_MAIN = "#0F172A"     # Deep Heading & Content Text (#0F172A)
COLOR_TEXT_MUTED = "#64748B"    # Muted Label & Secondary Text (#64748B)
COLOR_SIDEBAR = "#0F172A"       # Dark Slate Sidebar (#0F172A)
COLOR_SIDEBAR_HOVER = "#1E293B" # Sidebar Tab Hover Tone (#1E293B)
COLOR_SIDEBAR_ACTIVE = "#2563EB"# Sidebar Active Highlight Pill (#2563EB)
COLOR_SIDEBAR_TEXT = "#F8FAFC"  # High-contrast Sidebar Label (#F8FAFC)
COLOR_SIDEBAR_MUTED = "#94A3B8" # Sidebar Muted Text (#94A3B8)

# Badge & Pill Color Sets
COLOR_BADGE_BLUE_BG = "#EFF6FF"
COLOR_BADGE_BLUE_FG = "#1D4ED8"
COLOR_BADGE_GREEN_BG = "#ECFDF5"
COLOR_BADGE_GREEN_FG = "#065F46"
COLOR_BADGE_AMBER_BG = "#FFFBEB"
COLOR_BADGE_AMBER_FG = "#92400E"
COLOR_BADGE_RED_BG = "#FEF2F2"
COLOR_BADGE_RED_FG = "#991B1B"

# Responsive Modern Sans-serif Typography
FONT_FAMILY = "Segoe UI" if IS_WINDOWS else ("Inter" if not IS_MAC else "Helvetica Neue")
FONT_TITLE = (FONT_FAMILY, 15, "bold")
FONT_HEADER = (FONT_FAMILY, 12, "bold")
FONT_SUBHEADER = (FONT_FAMILY, 10, "bold")
FONT_BODY = (FONT_FAMILY, 10)
FONT_BODY_BOLD = (FONT_FAMILY, 10, "bold")
FONT_SMALL = (FONT_FAMILY, 9)
FONT_KPI_NUM = (FONT_FAMILY, 22, "bold")
FONT_KPI_LABEL = (FONT_FAMILY, 9, "bold")
FONT_MONO = ("Consolas" if IS_WINDOWS else "Courier New", 10)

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

def adjust_color_brightness(hex_color, factor=1.1):
    """Adjust brightness of hex color: factor > 1 lightens, factor < 1 darkens."""
    try:
        hex_color = hex_color.lstrip('#')
        if len(hex_color) == 6:
            r, g, b = tuple(int(hex_color[i:i+2], 16) for i in (0, 2, 4))
            r = min(255, max(0, int(r * factor)))
            g = min(255, max(0, int(g * factor)))
            b = min(255, max(0, int(b * factor)))
            return f"#{r:02x}{g:02x}{b:02x}"
    except Exception:
        pass
    return hex_color

class ModernButton(tk.Button):
    """
    Modern flat SaaS button with automatic hover brightness/color transitions,
    active state highlights, and hand cursor. Fully compatible with Tkinter Button API.
    """
    PRESET_HOVERS = {
        "#2563EB": "#1D4ED8",  # Vibrant Blue -> Deep Blue
        "#3B82F6": "#2563EB",
        "#1D4ED8": "#1E40AF",
        "#0F172A": "#1E293B",  # Dark Slate -> Slate Hover
        "#1E293B": "#334155",
        "#10B981": "#059669",  # Emerald -> Deep Emerald
        "#059669": "#047857",
        "#EF4444": "#DC2626",  # Rose -> Deep Rose
        "#DC2626": "#B91C1C",
        "#F59E0B": "#D97706",  # Amber -> Deep Amber
        "#FFFFFF": "#F1F5F9",  # White -> Light Slate
        "#F8FAFC": "#E2E8F0",
        "#F1F5F9": "#E2E8F0",
        "#FEF2F2": "#FEE2E2",  # Soft Red -> Deeper Soft Red
        "#EFF6FF": "#DBEAFE",  # Soft Blue -> Deeper Soft Blue
        "#ECFDF5": "#D1FAE5",  # Soft Green -> Deeper Soft Green
        "#FFFBEB": "#FEF3C7",  # Soft Amber -> Deeper Soft Amber
        "#E2E8F0": "#CBD5E1",
    }

    def __init__(self, master=None, cnf=None, **kw):
        cnf = cnf or {}
        for k, v in cnf.items():
            kw.setdefault(k, v)

        bg = kw.get("bg") or kw.get("background") or "#F1F5F9"
        fg = kw.get("fg") or kw.get("foreground") or COLOR_TEXT_MAIN

        if "relief" not in kw:
            kw["relief"] = "flat"
        if "bd" not in kw and "borderwidth" not in kw:
            kw["bd"] = 0
        if "cursor" not in kw:
            kw["cursor"] = "hand2"

        self._normal_bg = bg
        self._normal_fg = fg
        self._hover_bg = kw.pop("hover_bg", None)
        if not self._hover_bg:
            self._hover_bg = self._compute_hover_bg(self._normal_bg)

        if "activebackground" not in kw:
            kw["activebackground"] = self._hover_bg
        if "activeforeground" not in kw:
            kw["activeforeground"] = self._normal_fg

        super().__init__(master, **kw)

        self.bind("<Enter>", self._on_enter, add="+")
        self.bind("<Leave>", self._on_leave, add="+")

    def _compute_hover_bg(self, hex_val):
        if not isinstance(hex_val, str) or not hex_val.startswith("#"):
            return hex_val
        key = hex_val.upper()
        if key in self.PRESET_HOVERS:
            return self.PRESET_HOVERS[key]
        try:
            h = key.lstrip("#")
            if len(h) == 6:
                r, g, b = tuple(int(h[i:i+2], 16) for i in (0, 2, 4))
                luminance = 0.299 * r + 0.587 * g + 0.114 * b
                if luminance > 180:
                    return adjust_color_brightness(key, 0.94)
                return adjust_color_brightness(key, 0.88)
        except Exception:
            pass
        return hex_val

    def _on_enter(self, event=None):
        try:
            if str(self["state"]) != "disabled":
                super().configure(bg=self._hover_bg)
        except Exception:
            pass

    def _on_leave(self, event=None):
        try:
            if str(self["state"]) != "disabled":
                super().configure(bg=self._normal_bg)
        except Exception:
            pass

    def configure(self, cnf=None, **kw):
        cnf = cnf or {}
        for k, v in cnf.items():
            kw.setdefault(k, v)
        if "bg" in kw:
            self._normal_bg = kw["bg"]
            if "hover_bg" in kw:
                self._hover_bg = kw.pop("hover_bg")
            else:
                self._hover_bg = self._compute_hover_bg(self._normal_bg)
            if "activebackground" not in kw:
                kw["activebackground"] = self._hover_bg
        elif "background" in kw:
            self._normal_bg = kw["background"]
            if "hover_bg" in kw:
                self._hover_bg = kw.pop("hover_bg")
            else:
                self._hover_bg = self._compute_hover_bg(self._normal_bg)
            if "activebackground" not in kw:
                kw["activebackground"] = self._hover_bg
        if "fg" in kw:
            self._normal_fg = kw["fg"]
        elif "foreground" in kw:
            self._normal_fg = kw["foreground"]
        return super().configure(**kw)

    config = configure

if HAS_CUSTOMTKINTER:
    class BaseWindow(ctk.CTk):
        def __init__(self, *args, **kwargs):
            super().__init__(*args, **kwargs)
            try:
                self.configure(fg_color=COLOR_BG_LIGHT)
            except Exception:
                pass

        def configure(self, *args, **kwargs):
            if "bg" in kwargs:
                kwargs["fg_color"] = kwargs.pop("bg")
            if "background" in kwargs:
                kwargs["fg_color"] = kwargs.pop("background")
            return super().configure(*args, **kwargs)

        config = configure

    class BaseToplevel(ctk.CTkToplevel):
        def __init__(self, *args, **kwargs):
            super().__init__(*args, **kwargs)
            try:
                self.configure(fg_color=COLOR_BG_LIGHT)
            except Exception:
                pass

        def configure(self, *args, **kwargs):
            if "bg" in kwargs:
                kwargs["fg_color"] = kwargs.pop("bg")
            if "background" in kwargs:
                kwargs["fg_color"] = kwargs.pop("background")
            return super().configure(*args, **kwargs)

        config = configure

    class ModernCTkLabel(ctk.CTkLabel):
        SUPPORTED_KWARGS = {
            "master", "width", "height", "corner_radius", "bg_color", "fg_color",
            "text_color", "text_color_disabled", "text", "font", "image", "compound",
            "anchor", "wraplength"
        }
        def __init__(self, master=None, **kwargs):
            self._translate_kwargs(kwargs)
            super().__init__(master, **kwargs)

        def _translate_kwargs(self, kw):
            if "fg" in kw: kw["text_color"] = kw.pop("fg")
            if "foreground" in kw: kw["text_color"] = kw.pop("foreground")
            if "bg" in kw: kw["fg_color"] = kw.pop("bg")
            if "background" in kw: kw["fg_color"] = kw.pop("background")
            unsupported = [k for k in kw if k not in self.SUPPORTED_KWARGS]
            for k in unsupported: kw.pop(k, None)

        def configure(self, require_redraw=False, **kwargs):
            self._translate_kwargs(kwargs)
            return super().configure(require_redraw=require_redraw, **kwargs)

        def config(self, *args, **kwargs):
            return self.configure(**kwargs)

    class ModernCTkFrame(ctk.CTkFrame):
        SUPPORTED_KWARGS = {
            "master", "width", "height", "corner_radius", "border_width",
            "bg_color", "fg_color", "border_color"
        }
        def __init__(self, master=None, **kwargs):
            self._translate_kwargs(kwargs)
            super().__init__(master, **kwargs)

        def _translate_kwargs(self, kw):
            if "bg" in kw: kw["fg_color"] = kw.pop("bg")
            if "background" in kw: kw["fg_color"] = kw.pop("background")
            if "highlightbackground" in kw: kw["border_color"] = kw.pop("highlightbackground")
            if "highlightthickness" in kw: kw["border_width"] = kw.pop("highlightthickness")
            unsupported = [k for k in kw if k not in self.SUPPORTED_KWARGS]
            for k in unsupported: kw.pop(k, None)

        def configure(self, require_redraw=False, **kwargs):
            self._translate_kwargs(kwargs)
            return super().configure(require_redraw=require_redraw, **kwargs)

        config = configure

    class ModernCTkButton(ctk.CTkButton):
        SUPPORTED_KWARGS = {
            "master", "width", "height", "corner_radius", "border_width", "border_spacing",
            "bg_color", "fg_color", "hover_color", "border_color", "text_color", "text_color_disabled",
            "text", "font", "image", "compound", "anchor", "hover", "state", "command", "cursor"
        }
        def __init__(self, master=None, cnf=None, **kw):
            cnf = cnf or {}
            for k, v in cnf.items():
                kw.setdefault(k, v)
            kw.setdefault("width", 0)
            kw.setdefault("corner_radius", 6)
            kw.setdefault("cursor", "hand2")
            self._translate_kwargs(kw)
            super().__init__(master, **kw)

        def _translate_kwargs(self, kw):
            if "bg" in kw: kw["fg_color"] = kw.pop("bg")
            if "background" in kw: kw["fg_color"] = kw.pop("background")
            if "fg" in kw: kw["text_color"] = kw.pop("fg")
            if "foreground" in kw: kw["text_color"] = kw.pop("foreground")
            if "activebackground" in kw: kw["hover_color"] = kw.pop("activebackground")
            if "highlightbackground" in kw and "border_color" not in kw:
                kw["border_color"] = kw.pop("highlightbackground")
            if "highlightcolor" in kw and "border_color" not in kw:
                kw["border_color"] = kw.pop("highlightcolor")
            if "highlightthickness" in kw:
                hw = kw.pop("highlightthickness")
                if hw: kw["border_width"] = hw
            if "bd" in kw or "borderwidth" in kw:
                bd_val = kw.pop("bd", None) or kw.pop("borderwidth", None)
                if bd_val and int(bd_val) > 0 and "border_width" not in kw:
                    kw["border_width"] = int(bd_val)

            unsupported = [k for k in kw if k not in self.SUPPORTED_KWARGS]
            for k in unsupported:
                kw.pop(k, None)

        def configure(self, require_redraw=False, **kw):
            self._translate_kwargs(kw)
            return super().configure(require_redraw=require_redraw, **kw)

        config = configure

    Button = ModernCTkButton
elif IS_MAC:
    class BaseWindow(tk.Tk):
        pass

    class BaseToplevel(tk.Toplevel):
        pass

    class ModernCTkLabel(tk.Label):
        pass

    class ModernCTkFrame(tk.Frame):
        pass

    try:
        import tkmacosx
        class Button(tkmacosx.Button):
            def __init__(self, master=None, cnf={}, **kw):
                if "borderless" not in kw:
                    kw["borderless"] = 1
                super().__init__(master, cnf, **kw)
    except ImportError:
        Button = ModernButton
else:
    class BaseWindow(tk.Tk):
        pass

    class BaseToplevel(tk.Toplevel):
        pass

    class ModernCTkLabel(tk.Label):
        pass

    class ModernCTkFrame(tk.Frame):
        pass

    Button = ModernButton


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

def create_stat_card(parent, title, value="0", icon="", accent_color=None):
    """
    Creates an elevated white card with a refined colored top accent border,
    small uppercase muted label (9pt, bold, #64748B), optional icon badge pill,
    and a large prominent metric (24pt, bold, #0F172A).
    """
    accent = accent_color or COLOR_SECONDARY
    if HAS_CUSTOMTKINTER:
        card = ModernCTkFrame(
            parent,
            fg_color=COLOR_CARD_BG,
            border_width=1,
            border_color=COLOR_CARD_BORDER,
            corner_radius=12
        )
        top_bar = ModernCTkFrame(card, fg_color=accent, height=3, corner_radius=0)
        top_bar.pack(fill="x", side="top")

        content_box = ModernCTkFrame(card, fg_color=COLOR_CARD_BG, corner_radius=0)
        content_box.pack(fill="both", expand=True, padx=16, pady=12)

        top_r = ModernCTkFrame(content_box, fg_color=COLOR_CARD_BG, corner_radius=0)
        top_r.pack(fill="x")

        if icon:
            lbl_ic = ModernCTkLabel(top_r, text=icon, font=ctk.CTkFont(family=FONT_FAMILY, size=11), text_color=COLOR_TEXT_MAIN)
            lbl_ic.pack(side="left", padx=(0, 6))

        lbl_title = ModernCTkLabel(
            top_r,
            text=title.upper(),
            font=ctk.CTkFont(family=FONT_FAMILY, size=9, weight="bold"),
            text_color=COLOR_TEXT_MUTED
        )
        lbl_title.pack(side="left")

        val_fg = accent_color or COLOR_TEXT_MAIN
        lbl_val = ModernCTkLabel(
            content_box,
            text=str(value),
            font=ctk.CTkFont(family=FONT_FAMILY, size=24, weight="bold"),
            text_color=val_fg
        )
        lbl_val.pack(anchor="w", pady=(4, 0))
        return card, lbl_val
    else:
        card = tk.Frame(
            parent,
            bg=COLOR_CARD_BG,
            bd=1,
            relief=tk.SOLID,
            highlightbackground=COLOR_CARD_BORDER,
            highlightthickness=1
        )
        top_bar = tk.Frame(card, bg=accent, height=3)
        top_bar.pack(fill=tk.X, side=tk.TOP)

        content_box = tk.Frame(card, bg=COLOR_CARD_BG, padx=16, pady=12)
        content_box.pack(fill=tk.BOTH, expand=True)

        top_r = tk.Frame(content_box, bg=COLOR_CARD_BG)
        top_r.pack(fill=tk.X)

        if icon:
            lbl_ic = tk.Label(top_r, text=icon, font=(FONT_FAMILY, 9), bg=COLOR_CARD_BG)
            lbl_ic.pack(side=tk.LEFT, padx=(0, 5))

        lbl_title = tk.Label(
            top_r,
            text=title.upper(),
            font=FONT_KPI_LABEL,
            fg=COLOR_TEXT_MUTED,
            bg=COLOR_CARD_BG
        )
        lbl_title.pack(side=tk.LEFT)

        val_fg = accent_color or COLOR_TEXT_MAIN
        lbl_val = tk.Label(
            content_box,
            text=str(value),
            font=(FONT_FAMILY, 24, "bold"),
            fg=val_fg,
            bg=COLOR_CARD_BG
        )
        lbl_val.pack(anchor=tk.W, pady=(4, 0))

        return card, lbl_val


def create_metric_chip(parent, title, value="0", icon="", bg_col=None, fg_col=None, border_col=None):
    """Creates a modern SaaS KPI metric chip."""
    b_bg = bg_col or COLOR_BADGE_BLUE_BG
    b_fg = fg_col or COLOR_BADGE_BLUE_FG
    b_border = border_col or COLOR_CARD_BORDER
    if HAS_CUSTOMTKINTER:
        card = ModernCTkFrame(parent, fg_color=b_bg, border_width=1, border_color=b_border, corner_radius=12)
        content_box = ModernCTkFrame(card, fg_color=b_bg, corner_radius=0)
        content_box.pack(fill="both", expand=True, padx=14, pady=10)
        top_r = ModernCTkFrame(content_box, fg_color=b_bg, corner_radius=0)
        top_r.pack(fill="x")
        if icon:
            lbl_ic = ModernCTkLabel(top_r, text=icon, font=ctk.CTkFont(family=FONT_FAMILY, size=11), text_color=b_fg)
            lbl_ic.pack(side="left", padx=(0, 4))
        lbl_t = ModernCTkLabel(top_r, text=title.upper(), font=ctk.CTkFont(family=FONT_FAMILY, size=9, weight="bold"), text_color=COLOR_TEXT_MUTED if not fg_col else b_fg)
        lbl_t.pack(side="left")
        lbl_val = ModernCTkLabel(content_box, text=str(value), font=ctk.CTkFont(family=FONT_FAMILY, size=22, weight="bold"), text_color=b_fg)
        lbl_val.pack(anchor="w", pady=(2, 0))
        return card, lbl_val
    else:
        card = tk.Frame(parent, bg=b_bg, bd=1, relief=tk.SOLID, highlightbackground=b_border, highlightthickness=1, padx=14, pady=10)
        top_r = tk.Frame(card, bg=b_bg)
        top_r.pack(fill=tk.X)
        if icon:
            lbl_ic = tk.Label(top_r, text=icon, font=(FONT_FAMILY, 9), bg=b_bg)
            lbl_ic.pack(side=tk.LEFT, padx=(0, 4))
        lbl_t = tk.Label(top_r, text=title.upper(), font=FONT_KPI_LABEL, fg=COLOR_TEXT_MUTED if not fg_col else b_fg, bg=b_bg)
        lbl_t.pack(side=tk.LEFT)
        lbl_val = tk.Label(card, text=str(value), font=FONT_KPI_NUM, fg=b_fg, bg=b_bg)
        lbl_val.pack(anchor=tk.W, pady=(2, 0))
        return card, lbl_val

def setup_ttk_styles(root=None):
    """
    Configures modern, flat ttk theme engine with zero 3D bevels,
    custom Treeview styling (36px row height, soft blue highlight, flat header),
    flat Combobox/Entry elements, and elevated Card frames.
    """
    try:
        style = ttk.Style(root)
        
        # Enforce 'clam' theme across all platforms to completely eliminate OS-native 3D bevels
        if "clam" in style.theme_names():
            style.theme_use("clam")
        
        # 1. Base Frames & Panels
        style.configure("TFrame", background=COLOR_BG_LIGHT)
        style.configure("Card.TFrame", background=COLOR_CARD_BG, relief="flat", borderwidth=0)
        
        # 2. Modern Flat Data Grid (Treeview): 36px row height, no exterior double borders
        style.configure("Treeview",
                        font=(FONT_FAMILY, 10),
                        rowheight=36,
                        background=COLOR_CARD_BG,
                        foreground=COLOR_TEXT_MAIN,
                        fieldbackground=COLOR_CARD_BG,
                        borderwidth=0,
                        relief="flat")
        
        # Headers: Light slate background (#F8FAFC), subtle dividers, bold muted text
        style.configure("Treeview.Heading",
                        font=(FONT_FAMILY, 9, "bold"),
                        background=COLOR_BG_LIGHT,
                        foreground=COLOR_TEXT_MUTED,
                        relief="flat",
                        borderwidth=0,
                        padding=(10, 8))
        
        # Selection: Soft blue highlight (#EFF6FF) with crisp dark text (#1D4ED8)
        style.map("Treeview",
                  background=[("selected", "#EFF6FF")],
                  foreground=[("selected", "#1D4ED8")])
        style.map("Treeview.Heading",
                  background=[("active", "#E2E8F0")])
        
        # 3. Modern Flat Combobox
        style.configure("TCombobox",
                        foreground=COLOR_TEXT_MAIN,
                        background=COLOR_CARD_BG,
                        fieldbackground=COLOR_CARD_BG,
                        darkcolor=COLOR_INPUT_BORDER,
                        lightcolor=COLOR_INPUT_BORDER,
                        bordercolor=COLOR_INPUT_BORDER,
                        arrowcolor=COLOR_TEXT_MUTED,
                        insertcolor=COLOR_TEXT_MAIN,
                        relief="flat",
                        borderwidth=1,
                        padding=(8, 6))
        style.map("TCombobox",
                  fieldbackground=[("readonly", COLOR_CARD_BG), ("focus", COLOR_CARD_BG)],
                  bordercolor=[("focus", COLOR_SECONDARY), ("active", COLOR_SECONDARY)],
                  selectbackground=[("readonly", "#EFF6FF")],
                  selectforeground=[("readonly", COLOR_TEXT_MAIN)],
                  foreground=[("readonly", COLOR_TEXT_MAIN)])
        
        # 4. Modern Flat Entry
        style.configure("TEntry",
                        foreground=COLOR_TEXT_MAIN,
                        fieldbackground=COLOR_CARD_BG,
                        bordercolor=COLOR_INPUT_BORDER,
                        lightcolor=COLOR_INPUT_BORDER,
                        darkcolor=COLOR_INPUT_BORDER,
                        insertcolor=COLOR_TEXT_MAIN,
                        relief="flat",
                        borderwidth=1,
                        padding=(8, 6))
        style.map("TEntry",
                  bordercolor=[("focus", COLOR_SECONDARY)])
        
        # 5. Flat Progressbar
        style.configure("Horizontal.TProgressbar",
                        troughcolor="#E2E8F0",
                        background=COLOR_SECONDARY,
                        lightcolor=COLOR_SECONDARY,
                        darkcolor=COLOR_SECONDARY,
                        bordercolor="#E2E8F0",
                        thickness=8)
        
        # 6. Flat Scrollbars
        style.configure("Vertical.TScrollbar",
                        background="#CBD5E1",
                        troughcolor=COLOR_BG_LIGHT,
                        bordercolor=COLOR_BG_LIGHT,
                        arrowcolor="#64748B",
                        relief="flat",
                        borderwidth=0)
        style.configure("Horizontal.TScrollbar",
                        background="#CBD5E1",
                        troughcolor=COLOR_BG_LIGHT,
                        bordercolor=COLOR_BG_LIGHT,
                        arrowcolor="#64748B",
                        relief="flat",
                        borderwidth=0)
        style.map("Vertical.TScrollbar",
                  background=[("active", "#94A3B8")])
        style.map("Horizontal.TScrollbar",
                  background=[("active", "#94A3B8")])
    except Exception as e:
        print(f"TTK style configuration notice: {e}")

# School Timetable Constants
DAYS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday"]
PERIODS = [1, 2, 3, 4, 5, 6, 7, 8, 9]

# Official Bell Schedule Timings (9 Periods & Breaks)
PERIOD_TIMINGS = {
    1: "9:10 - 9:50",
    2: "9:50 - 10:30",
    3: "10:45 - 11:25",
    4: "11:25 - 12:05",
    5: "12:05 - 12:45",
    6: "1:15 - 1:55",
    7: "1:55 - 2:35",
    8: "2:45 - 3:25",
    9: "3:25 - 4:00"
}

BREAK_TIMINGS = {
    "Morning Break": "10:30 - 10:45",
    "Lunch Break": "12:45 - 1:15",
    "Afternoon Break": "2:35 - 2:45"
}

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
HALF_DAY_SESSIONS = ["Morning (Periods 1–5)", "Afternoon (Periods 6–9)"]
MORNING_LAST_PERIOD  = 5   # periods 1-5 are morning
AFTERNOON_FIRST_PERIOD = 6 # periods 6-9 are afternoon

# Physical Education (PE / Sports / PT) Regulated Substitution Policy
# Limits PT substitutions so academic classes remain academically staffed.
ENABLE_PE_UNIVERSAL_SUBSTITUTION = True
MAX_PE_SUBS_PER_TEACHER_PER_DAY = 1  # Strict limit: Max 1 substitution duty per PT teacher per day
MAX_TOTAL_PE_SUBS_PER_DAY = 2        # Strict limit: Max 2 PT substitutions across the entire school per day
PE_RANDOM_MIN_BOOST = 12             # Calibrated moderate boost: Academic faculty are preferred first
PE_RANDOM_MAX_BOOST = 25

# DatePicker Widget Export
from datepicker import DatePickerEntry, CalendarPopup
