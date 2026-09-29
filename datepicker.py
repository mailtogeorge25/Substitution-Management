import calendar
import datetime
import tkinter as tk
from tkinter import ttk
import config

class CalendarPopup(tk.Toplevel):
    """
    A lightweight, elegant floating calendar popup window for date selection.
    """
    def __init__(self, parent_widget, current_date=None, on_select_callback=None):
        super().__init__(parent_widget.winfo_toplevel())
        self.parent_widget = parent_widget
        self.on_select_callback = on_select_callback

        self.title("Select Date")
        self.resizable(False, False)
        self.configure(bg=config.COLOR_CARD_BG)

        # Parse initial date or default to today
        today = datetime.date.today()
        if isinstance(current_date, (datetime.date, datetime.datetime)):
            self.selected_date = current_date
            self.view_year = current_date.year
            self.view_month = current_date.month
        elif isinstance(current_date, str) and current_date.strip():
            try:
                dt = datetime.datetime.strptime(current_date.strip(), "%Y-%m-%d").date()
                self.selected_date = dt
                self.view_year = dt.year
                self.view_month = dt.month
            except ValueError:
                self.selected_date = today
                self.view_year = today.year
                self.view_month = today.month
        else:
            self.selected_date = today
            self.view_year = today.year
            self.view_month = today.month

        self.today = today

        # Position right under parent widget
        self.transient(parent_widget.winfo_toplevel())
        self._calculate_position()

        # Build UI components
        self._build_header()
        self._build_weekdays()
        self._build_calendar_grid()

        # Keyboard & Focus bindings
        self.bind("<Escape>", lambda e: self.destroy())
        self.focus_set()

    def _calculate_position(self):
        self.update_idletasks()
        try:
            x = self.parent_widget.winfo_rootx()
            y = self.parent_widget.winfo_rooty() + self.parent_widget.winfo_height() + 2

            # Clamp within screen bounds so popup never falls off-screen or below taskbar
            sw = self.winfo_screenwidth()
            sh = self.winfo_screenheight()
            w = self.winfo_reqwidth() or 220
            h = self.winfo_reqheight() or 240

            if x + w > sw:
                x = max(10, sw - w - 10)
            if y + h > sh:
                # Open above the widget if it would clip below the screen
                y = max(10, self.parent_widget.winfo_rooty() - h - 2)
        except Exception:
            x, y = 200, 200
        self.geometry(f"+{x}+{y}")

    def _build_header(self):
        hdr = tk.Frame(self, bg=config.COLOR_PRIMARY, padx=8, pady=6)
        hdr.pack(fill=tk.X)

        btn_prev = tk.Label(hdr, text="◀", font=("Arial", 11, "bold"), fg="white", bg=config.COLOR_PRIMARY, cursor="hand2", padx=6)
        btn_prev.pack(side=tk.LEFT)
        btn_prev.bind("<Button-1>", lambda e: self._change_month(-1))

        month_name = calendar.month_name[self.view_month]
        self.lbl_month_year = tk.Label(
            hdr,
            text=f"{month_name} {self.view_year}",
            font=config.FONT_BODY_BOLD,
            fg="white",
            bg=config.COLOR_PRIMARY
        )
        self.lbl_month_year.pack(side=tk.LEFT, expand=True)

        btn_next = tk.Label(hdr, text="▶", font=("Arial", 11, "bold"), fg="white", bg=config.COLOR_PRIMARY, cursor="hand2", padx=6)
        btn_next.pack(side=tk.RIGHT)
        btn_next.bind("<Button-1>", lambda e: self._change_month(1))

    def _build_weekdays(self):
        wk_frame = tk.Frame(self, bg="#F1F5F9", padx=6, pady=4)
        wk_frame.pack(fill=tk.X)

        days = ["Mo", "Tu", "We", "Th", "Fr", "Sa", "Su"]
        for i, d in enumerate(days):
            fg = "#DC2626" if d in ("Sa", "Su") else config.COLOR_TEXT_MAIN
            lbl = tk.Label(wk_frame, text=d, font=("Arial", 9, "bold"), fg=fg, bg="#F1F5F9", width=4)
            lbl.grid(row=0, column=i, padx=1)

    def _build_calendar_grid(self):
        if hasattr(self, "grid_frame") and self.grid_frame:
            self.grid_frame.destroy()

        self.grid_frame = tk.Frame(self, bg=config.COLOR_CARD_BG, padx=6, pady=6)
        self.grid_frame.pack(fill=tk.BOTH, expand=True)

        # Get month matrix (weeks starting on Monday = 0)
        cal = calendar.monthcalendar(self.view_year, self.view_month)

        for r_idx, week in enumerate(cal):
            for c_idx, day_num in enumerate(week):
                if day_num == 0:
                    lbl_empty = tk.Label(self.grid_frame, text="", width=4, bg=config.COLOR_CARD_BG)
                    lbl_empty.grid(row=r_idx, column=c_idx, padx=1, pady=1)
                else:
                    is_today = (self.view_year == self.today.year and self.view_month == self.today.month and day_num == self.today.day)
                    is_selected = (self.view_year == self.selected_date.year and self.view_month == self.selected_date.month and day_num == self.selected_date.day)

                    if is_selected:
                        bg = config.COLOR_SECONDARY
                        fg = "white"
                        font_style = ("Arial", 10, "bold")
                    elif is_today:
                        bg = "#FEF3C7"  # Warm amber/yellow for today
                        fg = "#B45309"
                        font_style = ("Arial", 10, "bold")
                    else:
                        bg = config.COLOR_CARD_BG
                        fg = "#DC2626" if c_idx in (5, 6) else config.COLOR_TEXT_MAIN
                        font_style = ("Arial", 10)

                    btn_day = tk.Label(
                        self.grid_frame,
                        text=str(day_num),
                        font=font_style,
                        bg=bg,
                        fg=fg,
                        width=4,
                        relief="solid" if is_today and not is_selected else "flat",
                        bd=1 if is_today and not is_selected else 0,
                        cursor="hand2"
                    )
                    btn_day.grid(row=r_idx, column=c_idx, padx=1, pady=1)

                    # Hover effect
                    if not is_selected:
                        btn_day.bind("<Enter>", lambda e, b=btn_day: b.configure(bg="#E2E8F0"))
                        btn_day.bind("<Leave>", lambda e, b=btn_day, orig_bg=bg: b.configure(bg=orig_bg))

                    btn_day.bind("<Button-1>", lambda e, d=day_num: self._select_day(d))

        # Bottom Bar with "Today" and "Close"
        if not hasattr(self, "bbar"):
            self.bbar = tk.Frame(self, bg="#F8FAFC", padx=6, pady=4)
            self.bbar.pack(fill=tk.X)

            btn_today = tk.Label(self.bbar, text="Today", font=("Arial", 9, "bold"), fg=config.COLOR_PRIMARY, bg="#F8FAFC", cursor="hand2")
            btn_today.pack(side=tk.LEFT, padx=6)
            btn_today.bind("<Button-1>", lambda e: self._select_today())

            btn_close = tk.Label(self.bbar, text="Close", font=("Arial", 9), fg=config.COLOR_TEXT_MUTED, bg="#F8FAFC", cursor="hand2")
            btn_close.pack(side=tk.RIGHT, padx=6)
            btn_close.bind("<Button-1>", lambda e: self.destroy())

    def _change_month(self, delta):
        new_m = self.view_month + delta
        if new_m < 1:
            self.view_month = 12
            self.view_year -= 1
        elif new_m > 12:
            self.view_month = 1
            self.view_year += 1
        else:
            self.view_month = new_m

        self.lbl_month_year.config(text=f"{calendar.month_name[self.view_month]} {self.view_year}")
        self._build_calendar_grid()

    def _select_day(self, day_num):
        chosen_date = datetime.date(self.view_year, self.view_month, day_num)
        date_str = chosen_date.strftime("%Y-%m-%d")
        if self.on_select_callback:
            self.on_select_callback(date_str)
        self.destroy()

    def _select_today(self):
        date_str = self.today.strftime("%Y-%m-%d")
        if self.on_select_callback:
            self.on_select_callback(date_str)
        self.destroy()


class DatePickerEntry(tk.Frame):
    """
    Modern DatePicker composite widget containing a text Entry and interactive Calendar Picker button.
    Functions as a drop-in replacement for tk.Entry / PlaceholderEntry.
    """
    def __init__(self, master=None, placeholder="YYYY-MM-DD", font=None, width=14, on_date_change=None, **kwargs):
        self.bg_color = kwargs.pop("bg", config.COLOR_CARD_BG)
        super().__init__(
            master,
            bg=self.bg_color,
            highlightthickness=1,
            highlightbackground="#CBD5E1",
            highlightcolor=config.COLOR_SECONDARY,
            **kwargs
        )
        self.on_date_change = on_date_change

        # Inner text entry
        self.entry = config.PlaceholderEntry(
            self,
            placeholder=placeholder,
            font=font or config.FONT_BODY,
            width=width,
            bd=0,
            highlightthickness=0,
            bg=self.bg_color
        )
        self.entry.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(4, 2), pady=2)

        # Calendar Icon Button
        self.cal_btn = tk.Label(
            self,
            text="📅",
            font=("Arial", 11),
            bg=self.bg_color,
            fg=config.COLOR_PRIMARY,
            cursor="hand2",
            padx=4
        )
        self.cal_btn.pack(side=tk.RIGHT, padx=(0, 4), pady=2)

        self.cal_btn.bind("<Button-1>", lambda e: self.open_calendar())
        self.cal_btn.bind("<Enter>", lambda e: self.cal_btn.config(bg="#E2E8F0"))
        self.cal_btn.bind("<Leave>", lambda e: self.cal_btn.config(bg=self.bg_color))

        # Also open calendar on double-clicking entry
        self.entry.bind("<Double-1>", lambda e: self.open_calendar())

    def open_calendar(self):
        val = self.get().strip()
        CalendarPopup(self, current_date=val, on_select_callback=self._on_calendar_selected)

    def _on_calendar_selected(self, date_str):
        self.set_date(date_str)
        if self.on_date_change:
            self.on_date_change(date_str)

    def set_date(self, date_val):
        if isinstance(date_val, (datetime.date, datetime.datetime)):
            date_str = date_val.strftime("%Y-%m-%d")
        else:
            date_str = str(date_val)
        self.entry.delete(0, tk.END)
        self.entry.insert(0, date_str)

    # Entry interface proxies
    def get(self):
        return self.entry.get()

    def insert(self, index, string):
        self.entry.insert(index, string)

    def delete(self, first, last=None):
        self.entry.delete(first, last)

    def bind(self, sequence=None, func=None, add=None):
        return self.entry.bind(sequence, func, add)

    def config(self, **kwargs):
        if "state" in kwargs:
            st = kwargs.pop("state")
            self.entry.config(state=st)
        super().config(**kwargs)

    configure = config
