import tkinter as tk
from tkinter import ttk, messagebox
import datetime
import config
from config import Button, setup_ttk_styles, PlaceholderEntry, SCHOOL_NAME, DatePickerEntry
import database
import timetable
import leave
import substitution
import reports

class HODDashboard(tk.Tk):
    def __init__(self, user_info, on_logout):
        super().__init__()
        setup_ttk_styles(self)
        self.user_info = user_info
        self.on_logout = on_logout

        self.title("Head of Department / Principal Dashboard - Read Only View")
        self.configure(bg=config.COLOR_BG_LIGHT)

        # Responsive adaptive sizing: fits 1366x768, 1280x720, 1920x1080 and DPI scaled school systems
        config.setup_adaptive_window(
            self,
            base_width=1100,
            base_height=680,
            min_width=820,
            min_height=500,
            allow_resize=True,
            auto_maximize_compact=True
        )

        self.create_header()
        self.create_main_container()

        self.show_overview_tab()

    def center_window(self):
        config.setup_adaptive_window(self, 1100, 680, min_width=820, min_height=500, allow_resize=True)

    def create_header(self):
        header_frame = tk.Frame(self, bg=config.COLOR_PRIMARY, height=54)
        header_frame.pack(fill=tk.X, side=tk.TOP)
        header_frame.pack_propagate(False)

        lbl_title = tk.Label(
            header_frame,
            text=f"{SCHOOL_NAME} - PRINCIPAL & HOD PORTAL (VIEW ONLY)",
            font=config.FONT_HEADER,
            fg="white",
            bg=config.COLOR_PRIMARY
        )
        lbl_title.pack(side=tk.LEFT, padx=15, pady=10)

        btn_logout = Button(
            header_frame,
            text="LOGOUT",
            font=config.FONT_BODY_BOLD,
            bg=config.COLOR_DANGER,
            fg="white",
            bd=0,
            cursor="hand2",
            padx=12,
            pady=3,
            command=self.logout
        )
        btn_logout.pack(side=tk.RIGHT, padx=15, pady=10)

        lbl_user = tk.Label(
            header_frame,
            text=f"Logged in: {self.user_info['username'].upper()} (HOD/Principal)",
            font=config.FONT_BODY,
            fg=config.COLOR_SIDEBAR_TEXT,
            bg=config.COLOR_PRIMARY
        )
        lbl_user.pack(side=tk.RIGHT, padx=12, pady=14)

    def create_main_container(self):
        self.sidebar_frame = tk.Frame(self, bg=config.COLOR_SIDEBAR, width=205)
        self.sidebar_frame.pack(fill=tk.Y, side=tk.LEFT)
        self.sidebar_frame.pack_propagate(False)

        nav_items = [
            ("📋 School Overview", "OVERVIEW", self.show_overview_tab),
            ("👨‍🏫 Teacher Directory", "TEACHERS", self.show_teachers_tab),
            ("📅 Master Timetable", "TIMETABLE", self.show_timetable_tab),
            ("📝 Leave & Substitutions", "REPORTS", self.show_reports_tab)
        ]

        self.nav_buttons = {}
        lbl_nav_title = tk.Label(self.sidebar_frame, text="HOD NAVIGATION", font=config.FONT_SMALL, fg=config.COLOR_TEXT_MUTED, bg=config.COLOR_SIDEBAR)
        lbl_nav_title.pack(anchor=tk.W, padx=15, pady=(15, 8))

        for text, key, cmd in nav_items:
            btn = Button(
                self.sidebar_frame,
                text=f"  {text}",
                font=config.FONT_BODY_BOLD,
                fg=config.COLOR_SIDEBAR_TEXT,
                bg=config.COLOR_SIDEBAR,
                activebackground=config.COLOR_PRIMARY,
                activeforeground="white",
                bd=0,
                anchor="w",
                cursor="hand2",
                pady=8,
                command=cmd
            )
            btn.pack(fill=tk.X, padx=8, pady=2)
            self.nav_buttons[key] = btn

        self.content_frame = tk.Frame(self, bg=config.COLOR_BG_LIGHT)
        self.content_frame.pack(fill=tk.BOTH, expand=True, side=tk.RIGHT, padx=12, pady=12)

    def clear_content(self):
        for widget in self.content_frame.winfo_children():
            widget.destroy()

    def highlight_nav(self, key):
        for k, btn in self.nav_buttons.items():
            if k == key:
                btn.config(bg=config.COLOR_SECONDARY, fg="white")
            else:
                btn.config(bg=config.COLOR_SIDEBAR, fg=config.COLOR_SIDEBAR_TEXT)

    def logout(self):
        if messagebox.askyesno("Logout", "Are you sure you want to logout?", parent=self):
            self.destroy()
            self.on_logout()

    def show_overview_tab(self):
        self.highlight_nav("OVERVIEW")
        self.clear_content()

        lbl_title = tk.Label(self.content_frame, text="School Overview Dashboard", font=config.FONT_TITLE, fg=config.COLOR_TEXT_MAIN, bg=config.COLOR_BG_LIGHT)
        lbl_title.pack(anchor=tk.W, pady=(0, 20))

        # Metrics Cards Frame
        cards_frm = tk.Frame(self.content_frame, bg=config.COLOR_BG_LIGHT)
        cards_frm.pack(fill=tk.X, pady=(0, 20))

        # Metrics
        t_count = database.fetch_one("SELECT COUNT(*) as cnt FROM teachers WHERE status='ACTIVE'")["cnt"]
        tt_count = database.fetch_one("SELECT COUNT(*) as cnt FROM timetable")["cnt"]
        today_str = datetime.date.today().strftime("%Y-%m-%d")
        l_count = database.fetch_one("SELECT COUNT(*) as cnt FROM leave_records WHERE leave_date=%s", (today_str,))["cnt"]
        s_count = database.fetch_one("SELECT COUNT(*) as cnt FROM substitutions WHERE sub_date=%s AND status='CONFIRMED'", (today_str,))["cnt"]

        metrics = [
            ("TOTAL ACTIVE STAFF", str(t_count), config.COLOR_SECONDARY),
            ("TIMETABLE SLOTS", str(tt_count), config.COLOR_ACCENT),
            ("STAFF ON LEAVE TODAY", str(l_count), config.COLOR_WARNING),
            ("SUBSTITUTIONS TODAY", str(s_count), config.COLOR_PRIMARY)
        ]

        for label, val, color in metrics:
            card = tk.Frame(cards_frm, bg=config.COLOR_CARD_BG, bd=1, relief=tk.RIDGE, padx=20, pady=15)
            card.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=5)

            lbl_val = tk.Label(card, text=val, font=("Segoe UI", 22, "bold"), fg=color, bg=config.COLOR_CARD_BG)
            lbl_val.pack()

            lbl_tag = tk.Label(card, text=label, font=config.FONT_SMALL, fg=config.COLOR_TEXT_MUTED, bg=config.COLOR_CARD_BG)
            lbl_tag.pack()

        # Notice Panel
        notice_card = tk.Frame(self.content_frame, bg=config.COLOR_CARD_BG, bd=1, relief=tk.RIDGE, padx=20, pady=20)
        notice_card.pack(fill=tk.BOTH, expand=True)

        lbl_notice_head = tk.Label(notice_card, text="ℹ️ Principal / HOD View-Only Mode Information", font=config.FONT_HEADER, fg=config.COLOR_PRIMARY, bg=config.COLOR_CARD_BG)
        lbl_notice_head.pack(anchor=tk.W, pady=(0, 10))

        msg = (
            "As an HOD or Principal, you have complete view access to all teacher records, master timetable schedules, "
            "leave logs, and substitution reports.\n\n"
            "Modifications (Adding/Deleting teachers or changing master timetable slots) are restricted to Administrator accounts "
            "to prevent accidental database corruption."
        )
        lbl_msg = tk.Label(notice_card, text=msg, font=config.FONT_BODY, fg=config.COLOR_TEXT_MAIN, bg=config.COLOR_CARD_BG, justify=tk.LEFT, wraplength=700)
        lbl_msg.pack(anchor=tk.W)

    def show_teachers_tab(self):
        self.highlight_nav("TEACHERS")
        self.clear_content()

        lbl_title = tk.Label(self.content_frame, text="Teacher Staff Directory (Read Only)", font=config.FONT_TITLE, fg=config.COLOR_TEXT_MAIN, bg=config.COLOR_BG_LIGHT)
        lbl_title.pack(anchor=tk.W, pady=(0, 15))

        table_frame = tk.Frame(self.content_frame, bg=config.COLOR_CARD_BG, bd=1, relief=tk.RIDGE, padx=10, pady=10)
        table_frame.pack(fill=tk.BOTH, expand=True)

        columns = ("id", "name", "subject", "status")
        tree = ttk.Treeview(table_frame, columns=columns, show="headings")

        tree.heading("id", text="Teacher ID")
        tree.heading("name", text="Teacher Name")
        tree.heading("subject", text="Subject")
        tree.heading("status", text="Status")

        tree.column("id", width=120)
        tree.column("name", width=250)
        tree.column("subject", width=200)
        tree.column("status", width=120)

        scrollbar_y = ttk.Scrollbar(table_frame, orient=tk.VERTICAL, command=tree.yview)
        scrollbar_x = ttk.Scrollbar(table_frame, orient=tk.HORIZONTAL, command=tree.xview)
        tree.configure(yscrollcommand=scrollbar_y.set, xscrollcommand=scrollbar_x.set)
        scrollbar_y.pack(side=tk.RIGHT, fill=tk.Y)
        scrollbar_x.pack(side=tk.BOTTOM, fill=tk.X)
        tree.pack(fill=tk.BOTH, expand=True)

        rows = database.fetch_all("SELECT * FROM teachers ORDER BY teacher_id ASC")
        for r in rows:
            tree.insert("", tk.END, values=(r["teacher_id"], r["name"], r["subject"], r["status"]))

    def show_timetable_tab(self):
        self.highlight_nav("TIMETABLE")
        self.clear_content()

        lbl_title = tk.Label(self.content_frame, text="Master Timetable Explorer (Read Only)", font=config.FONT_TITLE, fg=config.COLOR_TEXT_MAIN, bg=config.COLOR_BG_LIGHT)
        lbl_title.pack(anchor=tk.W, pady=(0, 15))

        table_frame = tk.Frame(self.content_frame, bg=config.COLOR_CARD_BG, bd=1, relief=tk.RIDGE, padx=10, pady=10)
        table_frame.pack(fill=tk.BOTH, expand=True)

        columns = ("id", "teacher", "day", "period", "class", "subject", "room")
        tree = ttk.Treeview(table_frame, columns=columns, show="headings")

        tree.heading("id", text="ID")
        tree.heading("teacher", text="Teacher Name")
        tree.heading("day", text="Day")
        tree.heading("period", text="Period")
        tree.heading("class", text="Class-Div")
        tree.heading("subject", text="Subject")
        tree.heading("room", text="Room")

        tree.column("id", width=50)
        tree.column("teacher", width=180)
        tree.column("day", width=100)
        tree.column("period", width=70)
        tree.column("class", width=90)
        tree.column("subject", width=150)
        tree.column("room", width=100)

        scrollbar_y = ttk.Scrollbar(table_frame, orient=tk.VERTICAL, command=tree.yview)
        scrollbar_x = ttk.Scrollbar(table_frame, orient=tk.HORIZONTAL, command=tree.xview)
        tree.configure(yscrollcommand=scrollbar_y.set, xscrollcommand=scrollbar_x.set)
        scrollbar_y.pack(side=tk.RIGHT, fill=tk.Y)
        scrollbar_x.pack(side=tk.BOTTOM, fill=tk.X)
        tree.pack(fill=tk.BOTH, expand=True)

        rows = timetable.get_all_timetables()
        for r in rows:
            tree.insert("", tk.END, values=(r["timetable_id"], f"{r['teacher_id']} - {r['teacher_name']}", r["day"], r["period"], f"{r['class_name']}-{r['division']}", r["subject"], r["room_no"]))

    def show_reports_tab(self):
        self.highlight_nav("REPORTS")
        self.clear_content()

        lbl_title = tk.Label(self.content_frame, text="Daily Substitution Reports (Read Only)", font=config.FONT_TITLE, fg=config.COLOR_TEXT_MAIN, bg=config.COLOR_BG_LIGHT)
        lbl_title.pack(anchor=tk.W, pady=(0, 15))

        top_card = tk.Frame(self.content_frame, bg=config.COLOR_CARD_BG, bd=1, relief=tk.RIDGE, padx=15, pady=12)
        top_card.pack(fill=tk.X, pady=(0, 15))

        lbl_d = tk.Label(top_card, text="Report Date:", font=config.FONT_BODY_BOLD, bg=config.COLOR_CARD_BG)
        lbl_d.pack(side=tk.LEFT, padx=5)

        self.ent_hod_date = DatePickerEntry(top_card, font=config.FONT_BODY, width=12, on_date_change=lambda d: self.load_hod_report())
        self.ent_hod_date.insert(0, datetime.date.today().strftime("%Y-%m-%d"))
        self.ent_hod_date.pack(side=tk.LEFT, padx=5)

        btn_load = Button(top_card, text="View Report", font=config.FONT_BODY_BOLD, bg=config.COLOR_SECONDARY, fg="white", bd=0, command=self.load_hod_report)
        btn_load.pack(side=tk.LEFT, padx=15)

        text_frame = tk.Frame(self.content_frame, bg=config.COLOR_CARD_BG, bd=1, relief=tk.RIDGE, padx=10, pady=10)
        text_frame.pack(fill=tk.BOTH, expand=True)

        self.txt_hod_report = tk.Text(text_frame, font=("Courier New", 10), bg="#0F172A", fg="#F8FAFC", wrap=tk.NONE)
        scrollbar_y = ttk.Scrollbar(text_frame, orient=tk.VERTICAL, command=self.txt_hod_report.yview)
        scrollbar_x = ttk.Scrollbar(text_frame, orient=tk.HORIZONTAL, command=self.txt_hod_report.xview)
        self.txt_hod_report.configure(yscrollcommand=scrollbar_y.set, xscrollcommand=scrollbar_x.set)

        scrollbar_y.pack(side=tk.RIGHT, fill=tk.Y)
        scrollbar_x.pack(side=tk.BOTTOM, fill=tk.X)
        self.txt_hod_report.pack(fill=tk.BOTH, expand=True)

        self.load_hod_report()

    def load_hod_report(self):
        rdate = self.ent_hod_date.get().strip()
        report_content = reports.generate_daily_substitution_report_text(rdate)
        self.txt_hod_report.delete("1.0", tk.END)
        self.txt_hod_report.insert(tk.END, report_content)
