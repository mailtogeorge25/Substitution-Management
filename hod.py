import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import datetime
import os
import config
from config import Button, setup_ttk_styles, PlaceholderEntry, SCHOOL_NAME, DatePickerEntry
import database
import timetable
import leave
import substitution
import reports

class HODDashboard(config.BaseWindow):
    def __init__(self, user_info, on_logout):
        super().__init__()
        setup_ttk_styles(self)
        self.user_info = user_info
        self.on_logout = on_logout

        self.title(f"{SCHOOL_NAME} — Office of the Principal & Executive Audit Suite")
        self.configure(bg=config.COLOR_BG_LIGHT)

        # Responsive adaptive sizing: fits 1366x768, 1280x720, 1920x1080 and DPI scaled systems
        config.setup_adaptive_window(
            self,
            base_width=1160,
            base_height=700,
            min_width=900,
            min_height=520,
            allow_resize=True,
            auto_maximize_compact=True
        )

        self.period_timings = {
            1: "08:30 - 09:15",
            2: "09:15 - 09:55",
            3: "10:10 - 10:50",
            4: "10:50 - 11:30",
            5: "11:30 - 12:10",
            6: "12:40 - 01:20",
            7: "01:20 - 02:00",
            8: "02:00 - 02:40",
            9: "02:40 - 03:20"
        }

        self.create_header()
        self.create_main_container()

        self.show_overview_tab()

    def create_header(self):
        header_frame = tk.Frame(self, bg=config.COLOR_PRIMARY, height=60)
        header_frame.pack(fill=tk.X, side=tk.TOP)
        header_frame.pack_propagate(False)

        brand_left = tk.Frame(header_frame, bg=config.COLOR_PRIMARY)
        brand_left.pack(side=tk.LEFT, padx=16, pady=8)

        lbl_crest = tk.Label(
            brand_left,
            text="🏫 GSCS",
            font=(config.FONT_FAMILY, 10, "bold"),
            fg="#38BDF8",
            bg="#1E293B",
            padx=8,
            pady=4
        )
        lbl_crest.pack(side=tk.LEFT, padx=(0, 12))

        title_col = tk.Frame(brand_left, bg=config.COLOR_PRIMARY)
        title_col.pack(side=tk.LEFT)

        lbl_title = tk.Label(
            title_col,
            text=SCHOOL_NAME,
            font=(config.FONT_FAMILY, 12, "bold"),
            fg="#FFFFFF",
            bg=config.COLOR_PRIMARY
        )
        lbl_title.pack(anchor=tk.W)

        lbl_sub = tk.Label(
            title_col,
            text="Executive Suite • Office of the Principal & HOD Audit",
            font=(config.FONT_FAMILY, 8),
            fg="#93C5FD",
            bg=config.COLOR_PRIMARY
        )
        lbl_sub.pack(anchor=tk.W)

        btn_logout = Button(
            header_frame,
            text="🚪 Logout",
            font=config.FONT_SMALL,
            bg=config.COLOR_DANGER,
            fg="white",
            bd=0,
            cursor="hand2",
            padx=12,
            pady=4,
            command=self.logout
        )
        btn_logout.pack(side=tk.RIGHT, padx=16, pady=14)

        user_chip = tk.Frame(
            header_frame,
            bg="#1E293B",
            bd=1,
            relief=tk.SOLID,
            highlightbackground="#334155",
            highlightthickness=1,
            padx=10,
            pady=4
        )
        user_chip.pack(side=tk.RIGHT, padx=10, pady=14)

        u_role_label = "Principal" if self.user_info.get("role") in ("PRINCIPAL", "HOD") else "Executive"
        lbl_u_icon = tk.Label(
            user_chip,
            text=f"👤 {self.user_info['username'].upper()} ({u_role_label})",
            font=config.FONT_SMALL,
            fg="#F8FAFC",
            bg="#1E293B"
        )
        lbl_u_icon.pack(side=tk.LEFT)

        today_str = datetime.date.today().strftime("%a, %d %b %Y")
        lbl_date = tk.Label(
            header_frame,
            text=f"📅 {today_str}",
            font=config.FONT_SMALL,
            fg="#94A3B8",
            bg=config.COLOR_PRIMARY
        )
        lbl_date.pack(side=tk.RIGHT, padx=12, pady=18)

    def create_main_container(self):
        self.sidebar_frame = tk.Frame(self, bg=config.COLOR_SIDEBAR, width=225)
        self.sidebar_frame.pack(fill=tk.Y, side=tk.LEFT)
        self.sidebar_frame.pack_propagate(False)

        nav_items = [
            ("📊 Executive Overview", "OVERVIEW", self.show_overview_tab),
            ("📑 Principal Reports", "REPORTS", self.show_reports_tab),
            ("👨‍🏫 Faculty Directory", "TEACHERS", self.show_teachers_tab),
            ("📅 Master Timetable", "TIMETABLE", self.show_timetable_tab)
        ]

        self.nav_buttons = {}
        lbl_nav_title = tk.Label(
            self.sidebar_frame,
            text="EXECUTIVE NAVIGATION",
            font=(config.FONT_FAMILY, 8, "bold"),
            fg="#64748B",
            bg=config.COLOR_SIDEBAR
        )
        lbl_nav_title.pack(anchor=tk.W, padx=18, pady=(16, 8))

        for text, key, cmd in nav_items:
            btn = Button(
                self.sidebar_frame,
                text=f"  {text}",
                font=config.FONT_BODY_BOLD,
                fg=config.COLOR_SIDEBAR_TEXT,
                bg=config.COLOR_SIDEBAR,
                activebackground=config.COLOR_SIDEBAR_HOVER,
                activeforeground="white",
                bd=0,
                anchor="w",
                cursor="hand2",
                pady=9,
                command=cmd
            )
            btn.pack(fill=tk.X, padx=10, pady=2)
            self.nav_buttons[key] = btn

            def on_enter(e, b=btn, k=key):
                if getattr(self, "current_tab", None) != k:
                    b.config(bg=config.COLOR_SIDEBAR_HOVER, fg="#FFFFFF")
            def on_leave(e, b=btn, k=key):
                if getattr(self, "current_tab", None) != k:
                    b.config(bg=config.COLOR_SIDEBAR, fg=config.COLOR_SIDEBAR_TEXT)
            btn.bind("<Enter>", on_enter)
            btn.bind("<Leave>", on_leave)

        # Bottom Status Card
        bot_stat = tk.Frame(
            self.sidebar_frame,
            bg="#1E293B",
            bd=1,
            relief=tk.SOLID,
            highlightbackground="#334155",
            highlightthickness=1,
            padx=10,
            pady=8
        )
        bot_stat.pack(side=tk.BOTTOM, fill=tk.X, padx=10, pady=12)

        lbl_stat_head = tk.Label(
            bot_stat,
            text="👁️ Principal Audit Access",
            font=(config.FONT_FAMILY, 8, "bold"),
            fg="#38BDF8",
            bg="#1E293B"
        )
        lbl_stat_head.pack(anchor=tk.W)

        lbl_stat_sub = tk.Label(
            bot_stat,
            text="Read-Only Institutional View",
            font=(config.FONT_FAMILY, 7),
            fg="#94A3B8",
            bg="#1E293B"
        )
        lbl_stat_sub.pack(anchor=tk.W)

        self.content_frame = tk.Frame(self, bg=config.COLOR_BG_LIGHT)
        self.content_frame.pack(fill=tk.BOTH, expand=True, side=tk.RIGHT, padx=14, pady=14)

    def clear_content(self):
        for widget in self.content_frame.winfo_children():
            widget.destroy()

    def highlight_nav(self, key):
        self.current_tab = key
        for k, btn in self.nav_buttons.items():
            if k == key:
                btn.config(bg=config.COLOR_SECONDARY, fg="white")
            else:
                btn.config(bg=config.COLOR_SIDEBAR, fg=config.COLOR_SIDEBAR_TEXT)

    def logout(self):
        if messagebox.askyesno("Logout", "Are you sure you want to sign out of the Principal Suite?", parent=self):
            self.destroy()
            self.on_logout()

    # ─────────────────────────────────────────────────────────────────────────
    # TAB 1: EXECUTIVE OVERVIEW
    # ─────────────────────────────────────────────────────────────────────────
    def show_overview_tab(self):
        self.highlight_nav("OVERVIEW")
        self.clear_content()

        lbl_title = tk.Label(self.content_frame, text="📊 Executive Operations Overview", font=config.FONT_TITLE, fg=config.COLOR_TEXT_MAIN, bg=config.COLOR_BG_LIGHT)
        lbl_title.pack(anchor=tk.W, pady=(0, 2))
        lbl_sub = tk.Label(self.content_frame, text="Real-time faculty attendance, active substitution assignments, and institutional health metrics", font=config.FONT_SMALL, fg=config.COLOR_TEXT_MUTED, bg=config.COLOR_BG_LIGHT)
        lbl_sub.pack(anchor=tk.W, pady=(0, 16))

        # Metrics Row
        cards_frm = tk.Frame(self.content_frame, bg=config.COLOR_BG_LIGHT)
        cards_frm.pack(fill=tk.X, pady=(0, 16))

        today_str = datetime.date.today().strftime("%Y-%m-%d")
        t_count = database.fetch_one("SELECT COUNT(*) as cnt FROM teachers WHERE status='ACTIVE'")["cnt"]
        l_count = database.fetch_one("SELECT COUNT(*) as cnt FROM leave_records WHERE leave_date=%s", (today_str,))["cnt"]
        s_count = database.fetch_one("SELECT COUNT(*) as cnt FROM substitutions WHERE sub_date=%s AND status='CONFIRMED'", (today_str,))["cnt"]
        tt_count = database.fetch_one("SELECT COUNT(*) as cnt FROM timetable")["cnt"]
        present_count = max(0, t_count - l_count)
        rate = round((present_count / t_count * 100), 1) if t_count else 100.0

        k1, _ = config.create_metric_chip(cards_frm, "FACULTY PRESENT", f"{present_count} / {t_count}", "👥", "#ECFDF5", "#065F46", "#A7F3D0")
        k1.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 4))

        k2, _ = config.create_metric_chip(cards_frm, "ON LEAVE TODAY", str(l_count), "🛑", "#FFFBEB", "#92400E", "#FDE68A")
        k2.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=4)

        k3, _ = config.create_metric_chip(cards_frm, "SUBSTITUTIONS TODAY", str(s_count), "⚡", "#EFF6FF", "#1D4ED8", "#BFDBFE")
        k3.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=4)

        k4, _ = config.create_metric_chip(cards_frm, "MASTER SLOTS", str(tt_count), "📅", "#F5F3FF", "#6D28D9", "#DDD6FE")
        k4.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(4, 0))

        # Institutional Audit Notice & Quick Actions Card
        notice_card = tk.Frame(self.content_frame, bg=config.COLOR_CARD_BG, bd=1, relief=tk.SOLID, highlightbackground=config.COLOR_CARD_BORDER, highlightthickness=1, padx=22, pady=18)
        notice_card.pack(fill=tk.BOTH, expand=True)

        lbl_notice_head = tk.Label(notice_card, text="🛡️ Executive Principal Supervision Suite", font=config.FONT_HEADER, fg=config.COLOR_PRIMARY, bg=config.COLOR_CARD_BG)
        lbl_notice_head.pack(anchor=tk.W, pady=(0, 6))

        audit_msg = (
            f"Institutional Status for {datetime.date.today().strftime('%A, %d %B %Y')}:\n\n"
            f"• Faculty Attendance Rate: {rate}%\n"
            f"• Absences Recorded: {l_count} teachers\n"
            f"• Active Substitution Assignments: {s_count} periods covered\n\n"
            "This Principal Suite enables high-level audit and monitoring of all faculty schedules, teacher absences, "
            "and daily substitutions across all classes from Nursery to Class 12.\n"
            "All data is synchronized live with the MySQL school database and the faculty mobile web portal."
        )
        lbl_msg = tk.Label(notice_card, text=audit_msg, font=config.FONT_BODY, fg=config.COLOR_TEXT_MAIN, bg=config.COLOR_CARD_BG, justify=tk.LEFT)
        lbl_msg.pack(anchor=tk.W, pady=(0, 16))

        btn_row = tk.Frame(notice_card, bg=config.COLOR_CARD_BG)
        btn_row.pack(anchor=tk.W)

        Button(
            btn_row,
            text="📑 View Today's Master Substitution Report",
            font=config.FONT_BODY_BOLD,
            bg="#1E4F91",
            fg="white",
            bd=0,
            cursor="hand2",
            padx=14,
            pady=7,
            command=self.show_reports_tab
        ).pack(side=tk.LEFT, padx=(0, 10))

        Button(
            btn_row,
            text="👨‍🏫 Inspect Faculty Directory",
            font=config.FONT_BODY,
            bg="#F1F5F9",
            fg=config.COLOR_TEXT_MAIN,
            bd=1,
            relief="solid",
            highlightbackground="#CBD5E1",
            highlightthickness=1,
            cursor="hand2",
            padx=12,
            pady=7,
            command=self.show_teachers_tab
        ).pack(side=tk.LEFT)

    # ─────────────────────────────────────────────────────────────────────────
    # TAB 2: REDESIGNED PRINCIPAL REPORTS SECTION
    # ─────────────────────────────────────────────────────────────────────────
    def show_reports_tab(self):
        self.highlight_nav("REPORTS")
        self.clear_content()

        # Title & Subtitle
        lbl_title = tk.Label(self.content_frame, text="📑 Principal Executive Reports & Audit Ledger", font=config.FONT_TITLE, fg=config.COLOR_TEXT_MAIN, bg=config.COLOR_BG_LIGHT)
        lbl_title.pack(anchor=tk.W, pady=(0, 2))
        lbl_sub = tk.Label(self.content_frame, text="Institutional substitution ledger, faculty absence logs, and workload distribution", font=config.FONT_SMALL, fg=config.COLOR_TEXT_MUTED, bg=config.COLOR_BG_LIGHT)
        lbl_sub.pack(anchor=tk.W, pady=(0, 12))

        # Date Control Toolbar
        top_card = tk.Frame(self.content_frame, bg=config.COLOR_CARD_BG, bd=1, relief=tk.SOLID, highlightbackground=config.COLOR_CARD_BORDER, highlightthickness=1, padx=14, pady=10)
        top_card.pack(fill=tk.X, pady=(0, 12))

        tk.Label(top_card, text="📅 Audit Date:", font=config.FONT_BODY_BOLD, bg=config.COLOR_CARD_BG).pack(side=tk.LEFT, padx=(0, 6))

        today_iso = datetime.date.today().strftime("%Y-%m-%d")
        self.ent_hod_date = DatePickerEntry(top_card, font=config.FONT_BODY, width=12, on_date_change=lambda d: self.load_hod_report())
        self.ent_hod_date.insert(0, today_iso)
        self.ent_hod_date.pack(side=tk.LEFT, padx=(0, 8))

        Button(
            top_card, text="Today", font=config.FONT_SMALL,
            bg="#EFF6FF", fg="#1D4ED8", bd=1, relief="solid", highlightbackground="#BFDBFE",
            cursor="hand2", padx=8, pady=3,
            command=lambda: self.set_report_date(today_iso)
        ).pack(side=tk.LEFT, padx=3)

        yesterday_iso = (datetime.date.today() - datetime.timedelta(days=1)).strftime("%Y-%m-%d")
        Button(
            top_card, text="Yesterday", font=config.FONT_SMALL,
            bg="#F1F5F9", fg=config.COLOR_TEXT_MAIN, bd=1, relief="solid", highlightbackground="#CBD5E1",
            cursor="hand2", padx=8, pady=3,
            command=lambda: self.set_report_date(yesterday_iso)
        ).pack(side=tk.LEFT, padx=3)

        Button(
            top_card, text="🔄 Refresh", font=config.FONT_SMALL,
            bg="#F1F5F9", fg=config.COLOR_TEXT_MAIN, bd=1, relief="solid", highlightbackground="#CBD5E1",
            cursor="hand2", padx=8, pady=3,
            command=self.load_hod_report
        ).pack(side=tk.LEFT, padx=3)

        # Right Export Actions
        Button(
            top_card, text="📄 Export PDF", font=config.FONT_BODY_BOLD,
            bg="#DC2626", fg="#FFFFFF", bd=0, cursor="hand2", padx=12, pady=4,
            command=self.export_pdf_report
        ).pack(side=tk.RIGHT, padx=(6, 0))

        Button(
            top_card, text="📊 Export Colourful Excel", font=config.FONT_BODY_BOLD,
            bg="#059669", fg="#FFFFFF", bd=0, cursor="hand2", padx=12, pady=4,
            command=self.export_excel_report
        ).pack(side=tk.RIGHT, padx=(6, 0))

        Button(
            top_card, text="📥 Export A4 CSV", font=config.FONT_BODY_BOLD,
            bg="#1E4F91", fg="#FFFFFF", bd=0, cursor="hand2", padx=12, pady=4,
            command=self.export_csv_report
        ).pack(side=tk.RIGHT, padx=(6, 0))

        Button(
            top_card, text="📄 Export Text", font=config.FONT_BODY,
            bg="#F1F5F9", fg=config.COLOR_TEXT_MAIN, bd=1, relief="solid", highlightbackground="#CBD5E1",
            cursor="hand2", padx=10, pady=4,
            command=self.export_txt_report
        ).pack(side=tk.RIGHT)

        # Dynamic KPI Summary Strip for Selected Date
        self.kpi_strip_frame = tk.Frame(self.content_frame, bg=config.COLOR_BG_LIGHT)
        self.kpi_strip_frame.pack(fill=tk.X, pady=(0, 10))

        # Notebook with 4 Tabs: 1. Duty Ledger, 2. Leave Registry, 3. Workload Balance, 4. Document Preview
        style = ttk.Style()
        style.configure("Principal.TNotebook", background=config.COLOR_BG_LIGHT)
        style.configure("Principal.TNotebook.Tab", font=(config.FONT_FAMILY, 9, "bold"), padding=[12, 6])

        self.report_notebook = ttk.Notebook(self.content_frame, style="Principal.TNotebook")
        self.report_notebook.pack(fill=tk.BOTH, expand=True)

        # Tab 1: Master Duty Ledger (Table View)
        tab_duties = tk.Frame(self.report_notebook, bg=config.COLOR_CARD_BG, padx=8, pady=8)
        self.report_notebook.add(tab_duties, text="⚡ Master Duty Ledger")

        duties_cols = ("period", "timing", "class", "subject", "absent", "substitute", "room", "status", "ack", "notes")
        self.tree_duties = ttk.Treeview(tab_duties, columns=duties_cols, show="headings", selectmode="browse")
        self.tree_duties.heading("period", text="Period")
        self.tree_duties.heading("timing", text="Bell Timing")
        self.tree_duties.heading("class", text="Class-Div")
        self.tree_duties.heading("subject", text="Subject")
        self.tree_duties.heading("absent", text="Absent Faculty")
        self.tree_duties.heading("substitute", text="Substitute Teacher")
        self.tree_duties.heading("room", text="Room")
        self.tree_duties.heading("status", text="Status")
        self.tree_duties.heading("ack", text="Faculty Ack")
        self.tree_duties.heading("notes", text="Assignment Details / Notes")

        self.tree_duties.column("period", width=65, anchor="center")
        self.tree_duties.column("timing", width=100, anchor="center")
        self.tree_duties.column("class", width=80, anchor="center")
        self.tree_duties.column("subject", width=120, anchor="w")
        self.tree_duties.column("absent", width=140, anchor="w")
        self.tree_duties.column("substitute", width=150, anchor="w")
        self.tree_duties.column("room", width=80, anchor="center")
        self.tree_duties.column("status", width=85, anchor="center")
        self.tree_duties.column("ack", width=110, anchor="center")
        self.tree_duties.column("notes", width=220, anchor="w")

        sb_dy = ttk.Scrollbar(tab_duties, orient=tk.VERTICAL, command=self.tree_duties.yview)
        sb_dx = ttk.Scrollbar(tab_duties, orient=tk.HORIZONTAL, command=self.tree_duties.xview)
        self.tree_duties.configure(yscrollcommand=sb_dy.set, xscrollcommand=sb_dx.set)
        sb_dy.pack(side=tk.RIGHT, fill=tk.Y)
        sb_dx.pack(side=tk.BOTTOM, fill=tk.X)
        self.tree_duties.pack(fill=tk.BOTH, expand=True)

        # Tab 2: Faculty Leave Registry
        tab_leaves = tk.Frame(self.report_notebook, bg=config.COLOR_CARD_BG, padx=8, pady=8)
        self.report_notebook.add(tab_leaves, text="📋 Faculty Leave Registry")

        leaves_cols = ("tid", "name", "subject", "type", "reason", "status")
        self.tree_leaves = ttk.Treeview(tab_leaves, columns=leaves_cols, show="headings", selectmode="browse")
        self.tree_leaves.heading("tid", text="Staff ID")
        self.tree_leaves.heading("name", text="Faculty Name")
        self.tree_leaves.heading("subject", text="Department / Subject")
        self.tree_leaves.heading("type", text="Leave Category")
        self.tree_leaves.heading("reason", text="Reason Stated")
        self.tree_leaves.heading("status", text="Status")

        self.tree_leaves.column("tid", width=90, anchor="center")
        self.tree_leaves.column("name", width=180, anchor="w")
        self.tree_leaves.column("subject", width=140, anchor="w")
        self.tree_leaves.column("type", width=120, anchor="center")
        self.tree_leaves.column("reason", width=240, anchor="w")
        self.tree_leaves.column("status", width=90, anchor="center")

        sb_ly = ttk.Scrollbar(tab_leaves, orient=tk.VERTICAL, command=self.tree_leaves.yview)
        sb_lx = ttk.Scrollbar(tab_leaves, orient=tk.HORIZONTAL, command=self.tree_leaves.xview)
        self.tree_leaves.configure(yscrollcommand=sb_ly.set, xscrollcommand=sb_lx.set)
        sb_ly.pack(side=tk.RIGHT, fill=tk.Y)
        sb_lx.pack(side=tk.BOTTOM, fill=tk.X)
        self.tree_leaves.pack(fill=tk.BOTH, expand=True)

        # Tab 3: Workload Balance Tally
        tab_workload = tk.Frame(self.report_notebook, bg=config.COLOR_CARD_BG, padx=8, pady=8)
        self.report_notebook.add(tab_workload, text="📊 Workload Distribution")

        wl_cols = ("tid", "name", "subject", "count", "classes")
        self.tree_wl = ttk.Treeview(tab_workload, columns=wl_cols, show="headings", selectmode="browse")
        self.tree_wl.heading("tid", text="Staff ID")
        self.tree_wl.heading("name", text="Faculty Name")
        self.tree_wl.heading("subject", text="Primary Subject")
        self.tree_wl.heading("count", text="Substitutions Today")
        self.tree_wl.heading("classes", text="Classes Substituted")

        self.tree_wl.column("tid", width=90, anchor="center")
        self.tree_wl.column("name", width=180, anchor="w")
        self.tree_wl.column("subject", width=140, anchor="w")
        self.tree_wl.column("count", width=130, anchor="center")
        self.tree_wl.column("classes", width=300, anchor="w")

        sb_wy = ttk.Scrollbar(tab_workload, orient=tk.VERTICAL, command=self.tree_wl.yview)
        sb_wx = ttk.Scrollbar(tab_workload, orient=tk.HORIZONTAL, command=self.tree_wl.xview)
        self.tree_wl.configure(yscrollcommand=sb_wy.set, xscrollcommand=sb_wx.set)
        sb_wy.pack(side=tk.RIGHT, fill=tk.Y)
        sb_wx.pack(side=tk.BOTTOM, fill=tk.X)
        self.tree_wl.pack(fill=tk.BOTH, expand=True)

        # Tab 4: Official Document Preview (Plaintext)
        tab_doc = tk.Frame(self.report_notebook, bg=config.COLOR_CARD_BG, padx=8, pady=8)
        self.report_notebook.add(tab_doc, text="📄 Official Document Preview")

        self.txt_hod_report = tk.Text(tab_doc, font=("Courier New", 9), bg="#0F172A", fg="#F8FAFC", wrap=tk.NONE)
        sb_ty = ttk.Scrollbar(tab_doc, orient=tk.VERTICAL, command=self.txt_hod_report.yview)
        sb_tx = ttk.Scrollbar(tab_doc, orient=tk.HORIZONTAL, command=self.txt_hod_report.xview)
        self.txt_hod_report.configure(yscrollcommand=sb_ty.set, xscrollcommand=sb_tx.set)
        sb_ty.pack(side=tk.RIGHT, fill=tk.Y)
        sb_tx.pack(side=tk.BOTTOM, fill=tk.X)
        self.txt_hod_report.pack(fill=tk.BOTH, expand=True)

        self.load_hod_report()

    def set_report_date(self, date_str):
        self.ent_hod_date.delete(0, tk.END)
        self.ent_hod_date.insert(0, date_str)
        self.load_hod_report()

    def load_hod_report(self):
        rdate = self.ent_hod_date.get().strip()
        if not rdate:
            rdate = datetime.date.today().strftime("%Y-%m-%d")

        # 1. Update KPI Strip
        for w in self.kpi_strip_frame.winfo_children():
            w.destroy()

        t_count = database.fetch_one("SELECT COUNT(*) as cnt FROM teachers WHERE status='ACTIVE'")["cnt"]
        leaves = database.fetch_all("""
            SELECT l.*, t.name as teacher_name, t.subject
            FROM leave_records l
            JOIN teachers t ON l.teacher_id = t.teacher_id
            WHERE l.leave_date = %s
            ORDER BY t.name ASC
        """, (rdate,)) or []
        subs = substitution.get_substitutions_by_date(rdate) or []

        l_count = len(leaves)
        s_count = len(subs)
        present = max(0, t_count - l_count)
        rate = round((present / t_count * 100), 1) if t_count else 100.0

        c1, _ = config.create_metric_chip(self.kpi_strip_frame, "FACULTY ATTENDANCE", f"{present}/{t_count} ({rate}%)", "👥", "#ECFDF5", "#065F46", "#A7F3D0")
        c1.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 4))

        c2, _ = config.create_metric_chip(self.kpi_strip_frame, "LEAVES RECORDED", str(l_count), "🛑", "#FFFBEB", "#92400E", "#FDE68A")
        c2.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=4)

        c3, _ = config.create_metric_chip(self.kpi_strip_frame, "ACTIVE SUBSTITUTIONS", str(s_count), "⚡", "#EFF6FF", "#1D4ED8", "#BFDBFE")
        c3.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=4)

        c4, _ = config.create_metric_chip(self.kpi_strip_frame, "DUTY COVERAGE", "100%", "🛡️", "#F5F3FF", "#6D28D9", "#DDD6FE")
        c4.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(4, 0))

        # 2. Populate Duty Ledger Treeview
        for row in self.tree_duties.get_children():
            self.tree_duties.delete(row)

        for s in subs:
            p = s.get("period", 1)
            timing = self.period_timings.get(p, "")
            c_label = f"Class {s.get('class_name')}-{s.get('division')}"
            ack_status = "✅ Confirmed" if s.get("teacher_confirmed") else "⏳ Pending Ack"
            self.tree_duties.insert("", tk.END, values=(
                f"P{p}",
                timing,
                c_label,
                s.get("subject", ""),
                s.get("absent_teacher_name", ""),
                s.get("substitute_teacher_name", ""),
                s.get("room_no") or "Main Bldg",
                s.get("status", "CONFIRMED"),
                ack_status,
                s.get("reason_assigned") or ""
            ))

        # 3. Populate Leaves Registry Treeview
        for row in self.tree_leaves.get_children():
            self.tree_leaves.delete(row)

        for l in leaves:
            self.tree_leaves.insert("", tk.END, values=(
                l.get("teacher_id", ""),
                l.get("teacher_name", ""),
                l.get("subject", ""),
                l.get("leave_type", "Leave"),
                l.get("reason") or "Personal Leave",
                l.get("status", "APPROVED")
            ))

        # 4. Populate Workload Balance Treeview
        for row in self.tree_wl.get_children():
            self.tree_wl.delete(row)

        workload = {}
        for s in subs:
            tid = s.get("substitute_teacher_id")
            tname = s.get("substitute_teacher_name", tid)
            tsubj = s.get("substitute_subject", "")
            cl = f"{s.get('class_name')}-{s.get('division')}"
            if tid not in workload:
                workload[tid] = {"name": tname, "subject": tsubj, "count": 0, "classes": []}
            workload[tid]["count"] += 1
            if cl not in workload[tid]["classes"]:
                workload[tid]["classes"].append(cl)

        for tid, info in workload.items():
            self.tree_wl.insert("", tk.END, values=(
                tid,
                info["name"],
                info["subject"],
                info["count"],
                ", ".join(info["classes"])
            ))

        # 5. Populate Text Preview
        report_content = reports.generate_daily_substitution_report_text(rdate)
        self.txt_hod_report.delete("1.0", tk.END)
        self.txt_hod_report.insert(tk.END, report_content)

    def export_pdf_report(self):
        rdate = self.ent_hod_date.get().strip() or datetime.date.today().strftime("%Y-%m-%d")
        initial_file = f"GSCS_Substitution_Report_{rdate}.pdf"
        filepath = filedialog.asksaveasfilename(
            parent=self,
            title="Export Publication-Grade Colourful Principal PDF (.pdf)",
            initialfile=initial_file,
            defaultextension=".pdf",
            filetypes=[
                ("PDF Document (*.pdf)", "*.pdf"),
                ("All Files", "*.*")
            ]
        )
        if not filepath:
            return

        ok, msg = reports.export_range_report_pdf(rdate, rdate, filepath)
        if ok:
            messagebox.showinfo("Export Successful", f"Colourful A4 Landscape PDF saved successfully to:\n\n{filepath}", parent=self)
        else:
            messagebox.showerror("Export Failed", f"Could not save PDF report: {msg}", parent=self)

    def export_excel_report(self):
        rdate = self.ent_hod_date.get().strip() or datetime.date.today().strftime("%Y-%m-%d")
        initial_file = f"GSCS_Substitution_Report_{rdate}.xlsx"
        filepath = filedialog.asksaveasfilename(
            parent=self,
            title="Export Colourful Principal Excel Workbook (.xlsx)",
            initialfile=initial_file,
            defaultextension=".xlsx",
            filetypes=[
                ("Excel Spreadsheet (*.xlsx)", "*.xlsx"),
                ("All Files", "*.*")
            ]
        )
        if not filepath:
            return

        ok, msg = reports.export_range_report_excel(rdate, rdate, filepath)
        if ok:
            messagebox.showinfo("Export Successful", f"Colourful A4 Excel report saved successfully to:\n\n{filepath}", parent=self)
        else:
            messagebox.showerror("Export Failed", f"Could not save Excel report: {msg}", parent=self)

    def export_csv_report(self):
        rdate = self.ent_hod_date.get().strip() or datetime.date.today().strftime("%Y-%m-%d")
        initial_file = f"GSCS_Substitution_Report_{rdate}.csv"
        filepath = filedialog.asksaveasfilename(
            parent=self,
            title="Export Official A4 Principal Report (CSV / Excel)",
            initialfile=initial_file,
            defaultextension=".csv",
            filetypes=[
                ("A4 CSV File (*.csv)", "*.csv"),
                ("Excel Spreadsheet (*.xlsx)", "*.xlsx"),
                ("All Files", "*.*")
            ]
        )
        if not filepath:
            return

        if filepath.lower().endswith(".xlsx"):
            ok, msg = reports.export_range_report_excel(rdate, rdate, filepath)
        else:
            ok, msg = reports.export_substitution_report_csv(rdate, filepath)

        if ok:
            messagebox.showinfo("Export Successful", f"Official A4 printable report saved successfully to:\n\n{filepath}", parent=self)
        else:
            messagebox.showerror("Export Failed", f"Could not save report: {msg}", parent=self)

    def export_txt_report(self):
        rdate = self.ent_hod_date.get().strip() or datetime.date.today().strftime("%Y-%m-%d")
        initial_file = f"GSCS_Substitution_Notice_{rdate}.txt"
        filepath = filedialog.asksaveasfilename(
            parent=self,
            title="Export Principal Substitution Text Report",
            initialfile=initial_file,
            defaultextension=".txt",
            filetypes=[("Text Files", "*.txt"), ("All Files", "*.*")]
        )
        if not filepath:
            return

        ok, msg = reports.export_substitution_report_txt(rdate, filepath)
        if ok:
            messagebox.showinfo("Export Successful", f"Official substitution notice saved to:\n\n{filepath}", parent=self)
        else:
            messagebox.showerror("Export Failed", f"Could not save text report: {msg}", parent=self)

    # ─────────────────────────────────────────────────────────────────────────
    # TAB 3: TEACHER DIRECTORY
    # ─────────────────────────────────────────────────────────────────────────
    def show_teachers_tab(self):
        self.highlight_nav("TEACHERS")
        self.clear_content()

        lbl_title = tk.Label(self.content_frame, text="👨‍🏫 Institutional Faculty Directory", font=config.FONT_TITLE, fg=config.COLOR_TEXT_MAIN, bg=config.COLOR_BG_LIGHT)
        lbl_title.pack(anchor=tk.W, pady=(0, 2))
        lbl_sub = tk.Label(self.content_frame, text="Searchable faculty directory, departments, and active teaching statuses", font=config.FONT_SMALL, fg=config.COLOR_TEXT_MUTED, bg=config.COLOR_BG_LIGHT)
        lbl_sub.pack(anchor=tk.W, pady=(0, 14))

        # Search Bar
        search_card = tk.Frame(self.content_frame, bg=config.COLOR_CARD_BG, bd=1, relief=tk.SOLID, highlightbackground=config.COLOR_CARD_BORDER, highlightthickness=1, padx=12, pady=8)
        search_card.pack(fill=tk.X, pady=(0, 10))

        tk.Label(search_card, text="🔍 Search Faculty:", font=config.FONT_BODY_BOLD, bg=config.COLOR_CARD_BG).pack(side=tk.LEFT, padx=(0, 6))
        ent_search = tk.Entry(search_card, font=config.FONT_BODY, width=28, bd=1, relief="solid")
        ent_search.pack(side=tk.LEFT, padx=6)

        table_frame = tk.Frame(self.content_frame, bg=config.COLOR_CARD_BG, bd=1, relief=tk.SOLID, highlightbackground=config.COLOR_CARD_BORDER, highlightthickness=1, padx=8, pady=8)
        table_frame.pack(fill=tk.BOTH, expand=True)

        columns = ("id", "name", "subject", "username", "status")
        tree = ttk.Treeview(table_frame, columns=columns, show="headings")

        tree.heading("id", text="Staff ID")
        tree.heading("name", text="Faculty Full Name")
        tree.heading("subject", text="Primary Department / Subject")
        tree.heading("username", text="System Username")
        tree.heading("status", text="Account Status")

        tree.column("id", width=100, anchor="center")
        tree.column("name", width=240, anchor="w")
        tree.column("subject", width=200, anchor="w")
        tree.column("username", width=140, anchor="center")
        tree.column("status", width=120, anchor="center")

        scrollbar_y = ttk.Scrollbar(table_frame, orient=tk.VERTICAL, command=tree.yview)
        scrollbar_x = ttk.Scrollbar(table_frame, orient=tk.HORIZONTAL, command=tree.xview)
        tree.configure(yscrollcommand=scrollbar_y.set, xscrollcommand=scrollbar_x.set)
        scrollbar_y.pack(side=tk.RIGHT, fill=tk.Y)
        scrollbar_x.pack(side=tk.BOTTOM, fill=tk.X)
        tree.pack(fill=tk.BOTH, expand=True)

        all_teachers = database.fetch_all("SELECT * FROM teachers ORDER BY teacher_id ASC") or []

        def render_teachers(filter_txt=""):
            for row in tree.get_children():
                tree.delete(row)
            ft = filter_txt.strip().lower()
            for r in all_teachers:
                if not ft or ft in r["name"].lower() or ft in r["teacher_id"].lower() or ft in r["subject"].lower():
                    tree.insert("", tk.END, values=(r["teacher_id"], r["name"], r["subject"], r.get("username", ""), r["status"]))

        ent_search.bind("<KeyRelease>", lambda e: render_teachers(ent_search.get()))
        render_teachers()

    # ─────────────────────────────────────────────────────────────────────────
    # TAB 4: MASTER TIMETABLE EXPLORER
    # ─────────────────────────────────────────────────────────────────────────
    def show_timetable_tab(self):
        self.highlight_nav("TIMETABLE")
        self.clear_content()

        lbl_title = tk.Label(self.content_frame, text="📅 Master Institutional Timetable Explorer", font=config.FONT_TITLE, fg=config.COLOR_TEXT_MAIN, bg=config.COLOR_BG_LIGHT)
        lbl_title.pack(anchor=tk.W, pady=(0, 2))
        lbl_sub = tk.Label(self.content_frame, text="Full school schedule audit across all periods and grades (Read-Only Mode)", font=config.FONT_SMALL, fg=config.COLOR_TEXT_MUTED, bg=config.COLOR_BG_LIGHT)
        lbl_sub.pack(anchor=tk.W, pady=(0, 14))

        # Filter bar
        filter_card = tk.Frame(self.content_frame, bg=config.COLOR_CARD_BG, bd=1, relief=tk.SOLID, highlightbackground=config.COLOR_CARD_BORDER, highlightthickness=1, padx=12, pady=8)
        filter_card.pack(fill=tk.X, pady=(0, 10))

        tk.Label(filter_card, text="Day Filter:", font=config.FONT_BODY_BOLD, bg=config.COLOR_CARD_BG).pack(side=tk.LEFT, padx=(0, 4))
        day_cb = ttk.Combobox(filter_card, values=["All Days", "Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday"], state="readonly", width=12)
        day_cb.set("All Days")
        day_cb.pack(side=tk.LEFT, padx=6)

        tk.Label(filter_card, text="Class Filter:", font=config.FONT_BODY_BOLD, bg=config.COLOR_CARD_BG).pack(side=tk.LEFT, padx=(12, 4))
        class_cb = ttk.Combobox(filter_card, values=["All Classes"] + [str(i) for i in range(1, 13)], state="readonly", width=12)
        class_cb.set("All Classes")
        class_cb.pack(side=tk.LEFT, padx=6)

        table_frame = tk.Frame(self.content_frame, bg=config.COLOR_CARD_BG, bd=1, relief=tk.SOLID, highlightbackground=config.COLOR_CARD_BORDER, highlightthickness=1, padx=8, pady=8)
        table_frame.pack(fill=tk.BOTH, expand=True)

        columns = ("id", "teacher", "day", "period", "timing", "class", "subject", "room")
        tree = ttk.Treeview(table_frame, columns=columns, show="headings")

        tree.heading("id", text="Slot ID")
        tree.heading("teacher", text="Faculty Name")
        tree.heading("day", text="Day")
        tree.heading("period", text="Period")
        tree.heading("timing", text="Bell Timing")
        tree.heading("class", text="Class-Div")
        tree.heading("subject", text="Subject")
        tree.heading("room", text="Location")

        tree.column("id", width=70, anchor="center")
        tree.column("teacher", width=180, anchor="w")
        tree.column("day", width=100, anchor="center")
        tree.column("period", width=65, anchor="center")
        tree.column("timing", width=110, anchor="center")
        tree.column("class", width=90, anchor="center")
        tree.column("subject", width=160, anchor="w")
        tree.column("room", width=110, anchor="center")

        scrollbar_y = ttk.Scrollbar(table_frame, orient=tk.VERTICAL, command=tree.yview)
        scrollbar_x = ttk.Scrollbar(table_frame, orient=tk.HORIZONTAL, command=tree.xview)
        tree.configure(yscrollcommand=scrollbar_y.set, xscrollcommand=scrollbar_x.set)
        scrollbar_y.pack(side=tk.RIGHT, fill=tk.Y)
        scrollbar_x.pack(side=tk.BOTTOM, fill=tk.X)
        tree.pack(fill=tk.BOTH, expand=True)

        all_tt_rows = timetable.get_all_timetables() or []

        def render_tt(*args):
            for row in tree.get_children():
                tree.delete(row)
            sel_day = day_cb.get()
            sel_class = class_cb.get()
            for r in all_tt_rows:
                if sel_day != "All Days" and r["day"] != sel_day:
                    continue
                if sel_class != "All Classes" and str(r["class_name"]) != sel_class:
                    continue
                timing = self.period_timings.get(r["period"], "")
                tree.insert("", tk.END, values=(
                    r["timetable_id"],
                    f"{r['teacher_id']} - {r['teacher_name']}",
                    r["day"],
                    f"P{r['period']}",
                    timing,
                    f"{r['class_name']}-{r['division']}",
                    r["subject"],
                    r["room_no"]
                ))

        day_cb.bind("<<ComboboxSelected>>", render_tt)
        class_cb.bind("<<ComboboxSelected>>", render_tt)
        render_tt()
