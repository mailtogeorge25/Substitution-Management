import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import datetime
import config
from config import Button, setup_ttk_styles, PlaceholderEntry, SCHOOL_NAME, DatePickerEntry
import database
import timetable
import leave
import substitution
import reports
from substitution_dialogs import AutoSubstitutionProgressDialog

class AdminDashboard(config.BaseWindow):
    def __init__(self, user_info, on_logout):
        super().__init__()
        setup_ttk_styles(self)
        self.user_info = user_info
        self.on_logout = on_logout

        self.title("School Staff Management & Substitution System - Administrator Portal")
        self.configure(bg=config.COLOR_BG_LIGHT)

        # Responsive adaptive sizing: fits 1366x768, 1280x720, 1920x1080 and DPI scaled school systems
        config.setup_adaptive_window(
            self,
            base_width=1180,
            base_height=670,
            min_width=820,
            min_height=480,
            allow_resize=True,
            auto_maximize_compact=True
        )

        # State Variables
        self.current_tab = "TEACHERS"
        self.selected_leave_affected_slots = []
        self.current_sub_candidates = []
        self.active_sub_slot = None

        # Build UI
        self.create_header()
        self.create_main_container()

        # Load initial tab
        self.show_teachers_tab()

    def center_window(self):
        config.setup_adaptive_window(self, 1180, 670, min_width=820, min_height=480, allow_resize=True)

    def create_header(self):
        # Crisp solid white top bar (#FFFFFF) with subtle 1px divider (#E2E8F0)
        header_frame = tk.Frame(self, bg=config.COLOR_CARD_BG, height=58, bd=1, relief=tk.SOLID, highlightbackground=config.COLOR_CARD_BORDER, highlightthickness=1)
        header_frame.pack(fill=tk.X, side=tk.TOP)
        header_frame.pack_propagate(False)

        # Left Brand Block with Modern Emblem Badge
        brand_left = tk.Frame(header_frame, bg=config.COLOR_CARD_BG)
        brand_left.pack(side=tk.LEFT, padx=16, pady=8)

        lbl_crest = tk.Label(
            brand_left,
            text="🏫 GSCS",
            font=(config.FONT_FAMILY, 9, "bold"),
            fg="#2563EB",
            bg="#EFF6FF",
            padx=8,
            pady=3
        )
        lbl_crest.pack(side=tk.LEFT, padx=(0, 10))

        title_col = tk.Frame(brand_left, bg=config.COLOR_CARD_BG)
        title_col.pack(side=tk.LEFT)

        lbl_title = tk.Label(
            title_col,
            text=SCHOOL_NAME,
            font=(config.FONT_FAMILY, 11, "bold"),
            fg=config.COLOR_TEXT_MAIN,
            bg=config.COLOR_CARD_BG
        )
        lbl_title.pack(anchor=tk.W)

        lbl_portal = tk.Label(
            title_col,
            text="Staff Management & Automated Substitution Suite",
            font=(config.FONT_FAMILY, 8),
            fg=config.COLOR_TEXT_MUTED,
            bg=config.COLOR_CARD_BG
        )
        lbl_portal.pack(anchor=tk.W)

        # Right User & Logout Block
        btn_logout = Button(
            header_frame,
            text="Logout",
            font=config.FONT_BODY_BOLD,
            bg="#FEF2F2",
            fg=config.COLOR_DANGER,
            activebackground=config.COLOR_DANGER,
            activeforeground="#FFFFFF",
            bd=1,
            relief="solid",
            highlightbackground="#FECACA",
            highlightthickness=1,
            cursor="hand2",
            padx=12,
            pady=4,
            command=self.logout
        )
        btn_logout.pack(side=tk.RIGHT, padx=16, pady=12)

        # User status chip (elevated pill with live green status badge "● Online")
        user_chip = tk.Frame(
            header_frame,
            bg="#F8FAFC",
            bd=1,
            relief=tk.SOLID,
            highlightbackground=config.COLOR_CARD_BORDER,
            highlightthickness=1,
            padx=10,
            pady=4
        )
        user_chip.pack(side=tk.RIGHT, padx=10, pady=12)

        lbl_u_icon = tk.Label(
            user_chip,
            text=f"👤 {self.user_info['username'].upper()}",
            font=config.FONT_SMALL,
            fg=config.COLOR_TEXT_MAIN,
            bg="#F8FAFC"
        )
        lbl_u_icon.pack(side=tk.LEFT, padx=(0, 6))

        lbl_dot = tk.Label(
            user_chip,
            text="● Online",
            font=(config.FONT_FAMILY, 8, "bold"),
            fg=config.COLOR_ACCENT,
            bg="#F8FAFC"
        )
        lbl_dot.pack(side=tk.LEFT)

        # Current Date Display
        today_str = datetime.date.today().strftime("%a, %d %b %Y")
        lbl_date = tk.Label(
            header_frame,
            text=f"📅 {today_str}",
            font=config.FONT_SMALL,
            fg=config.COLOR_TEXT_MUTED,
            bg=config.COLOR_CARD_BG
        )
        lbl_date.pack(side=tk.RIGHT, padx=12, pady=16)

    def create_main_container(self):
        # Sidebar
        self.sidebar_frame = tk.Frame(self, bg=config.COLOR_SIDEBAR, width=220)
        self.sidebar_frame.pack(fill=tk.Y, side=tk.LEFT)
        self.sidebar_frame.pack_propagate(False)

        # Nav Buttons
        nav_items = [
            ("👨‍🏫 Teachers Directory", "TEACHERS", self.show_teachers_tab),
            ("📅 Enter Timetable", "TIMETABLE", self.show_timetable_tab),
            ("📝 Mark Leave", "LEAVE", self.show_leave_tab),
            ("⚡ Auto Substitution", "SUBSTITUTION", self.show_substitution_tab),
            ("📊 Daily Reports", "REPORTS", self.show_reports_tab),
            ("🔍 Master Search", "SEARCH", self.show_search_tab)
        ]

        self.nav_buttons = {}
        lbl_nav_title = tk.Label(
            self.sidebar_frame,
            text="NAVIGATION MENU",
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
                pady=8,
                command=cmd
            )
            btn.pack(fill=tk.X, padx=10, pady=2)
            self.nav_buttons[key] = btn

            def on_enter(e, b=btn, k=key):
                if self.current_tab != k:
                    b.config(bg=config.COLOR_SIDEBAR_HOVER, fg="#FFFFFF")
            def on_leave(e, b=btn, k=key):
                if self.current_tab != k:
                    b.config(bg=config.COLOR_SIDEBAR, fg=config.COLOR_SIDEBAR_TEXT)
            btn.bind("<Enter>", on_enter)
            btn.bind("<Leave>", on_leave)

        # Bottom Sidebar Status Card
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
            text="🛡️ CBSE Engine Active",
            font=(config.FONT_FAMILY, 8, "bold"),
            fg="#10B981",
            bg="#1E293B"
        )
        lbl_stat_head.pack(anchor=tk.W)

        lbl_stat_sub = tk.Label(
            bot_stat,
            text="Zero-Collision Workload Mode",
            font=(config.FONT_FAMILY, 7),
            fg="#94A3B8",
            bg="#1E293B"
        )
        lbl_stat_sub.pack(anchor=tk.W)

        # Content Frame
        self.content_frame = tk.Frame(self, bg=config.COLOR_BG_LIGHT)
        self.content_frame.pack(fill=tk.BOTH, expand=True, side=tk.RIGHT, padx=12, pady=12)

    def clear_content(self):
        for widget in self.content_frame.winfo_children():
            widget.destroy()

    def highlight_nav(self, key):
        self.current_tab = key
        for k, btn in self.nav_buttons.items():
            if k == key:
                btn.config(bg=config.COLOR_SECONDARY, fg="#FFFFFF")
            else:
                btn.config(bg=config.COLOR_SIDEBAR, fg=config.COLOR_SIDEBAR_TEXT)

    def logout(self):
        if messagebox.askyesno("Logout", "Are you sure you want to logout?", parent=self):
            self.destroy()
            self.on_logout()

    # =========================================================================
    # =========================================================================
    # 1. TEACHERS DIRECTORY & FACULTY MANAGEMENT MODULE
    # =========================================================================
    def show_teachers_tab(self):
        self.highlight_nav("TEACHERS")
        self.clear_content()

        # Top Header & Subtitle
        header_frame = tk.Frame(self.content_frame, bg=config.COLOR_BG_LIGHT)
        header_frame.pack(fill=tk.X, pady=(0, 6))

        lbl_title = tk.Label(
            header_frame,
            text="👨‍🏫 Teachers Directory & Faculty Management",
            font=config.FONT_TITLE,
            fg=config.COLOR_TEXT_MAIN,
            bg=config.COLOR_BG_LIGHT
        )
        lbl_title.pack(anchor=tk.W)

        lbl_sub = tk.Label(
            header_frame,
            text="Maintain teacher profiles, department allocations, workload capacity, and weekly timetable schedules",
            font=config.FONT_SMALL,
            fg=config.COLOR_TEXT_MUTED,
            bg=config.COLOR_BG_LIGHT
        )
        lbl_sub.pack(anchor=tk.W, pady=(1, 0))

        # ─────────────────────────────────────────────────────────────
        # Top KPI Metric Cards: Total Faculty, Present Today, On Leave, Active Substitutions
        # ─────────────────────────────────────────────────────────────
        kpi_row = tk.Frame(self.content_frame, bg=config.COLOR_BG_LIGHT)
        kpi_row.pack(fill=tk.X, pady=(4, 10))

        k1, self.lbl_kpi_total = config.create_stat_card(kpi_row, "TOTAL FACULTY", "0", "👥", accent_color="#1E4F91")
        k1.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 5))

        k2, self.lbl_kpi_present = config.create_stat_card(kpi_row, "PRESENT TODAY", "0", "✅", accent_color="#10B981")
        k2.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=5)

        k3, self.lbl_kpi_leave = config.create_stat_card(kpi_row, "ON LEAVE", "0", "📋", accent_color="#EF4444")
        k3.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=5)

        k4, self.lbl_kpi_subs = config.create_stat_card(kpi_row, "ACTIVE SUBS", "0", "🔁", accent_color="#F59E0B")
        k4.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(5, 0))

        # ─────────────────────────────────────────────────────────────
        # Modern Search & Filter Toolbar
        # ─────────────────────────────────────────────────────────────
        toolbar_card = config.create_card_frame(self.content_frame, padx=12, pady=10)
        toolbar_card.pack(fill=tk.X, pady=(0, 10))

        tb_inner = tk.Frame(toolbar_card, bg=config.COLOR_CARD_BG)
        tb_inner.pack(fill=tk.X)

        # Left controls: Search Input & Department Dropdown Filter
        left_filters = tk.Frame(tb_inner, bg=config.COLOR_CARD_BG)
        left_filters.pack(side=tk.LEFT, fill=tk.X, expand=True)

        self.ent_teacher_search = PlaceholderEntry(
            left_filters,
            placeholder="🔍 Search teachers by name or Staff ID...",
            font=config.FONT_BODY,
            width=32
        )
        self.ent_teacher_search.pack(side=tk.LEFT, padx=(0, 8))
        self.ent_teacher_search.bind("<KeyRelease>", lambda e: self.load_teachers_tree())

        lbl_dept = tk.Label(left_filters, text="Department:", font=config.FONT_BODY_BOLD, fg=config.COLOR_TEXT_MUTED, bg=config.COLOR_CARD_BG)
        lbl_dept.pack(side=tk.LEFT, padx=(4, 4))

        dept_values = ["All Departments"] + list(config.SUBJECTS)
        self.cmb_teacher_dept = ttk.Combobox(
            left_filters,
            values=dept_values,
            state="readonly",
            font=config.FONT_BODY,
            width=18
        )
        self.cmb_teacher_dept.set("All Departments")
        self.cmb_teacher_dept.pack(side=tk.LEFT, padx=(0, 8))
        self.cmb_teacher_dept.bind("<<ComboboxSelected>>", lambda e: self.load_teachers_tree())

        # Right Action Buttons: + Add Teacher (Primary), View Timetable, Edit, Delete, Refresh
        right_actions = tk.Frame(tb_inner, bg=config.COLOR_CARD_BG)
        right_actions.pack(side=tk.RIGHT)

        btn_add = Button(
            right_actions,
            text="+ Add Teacher",
            font=config.FONT_BODY_BOLD,
            bg="#1E4F91",
            fg="#FFFFFF",
            activebackground="#1769E0",
            activeforeground="#FFFFFF",
            bd=0,
            cursor="hand2",
            padx=10,
            pady=4,
            command=self.open_add_teacher_dialog
        )
        btn_add.pack(side=tk.LEFT, padx=3)

        btn_view_tt = Button(
            right_actions,
            text="📅 View Timetable",
            font=config.FONT_BODY_BOLD,
            bg="#F1F5F9",
            fg=config.COLOR_TEXT_MAIN,
            activebackground="#E2E8F0",
            activeforeground=config.COLOR_TEXT_MAIN,
            bd=1,
            relief="solid",
            highlightbackground="#CBD5E1",
            highlightthickness=1,
            cursor="hand2",
            padx=8,
            pady=4,
            command=self.view_selected_teacher_timetable
        )
        btn_view_tt.pack(side=tk.LEFT, padx=3)

        btn_edit = Button(
            right_actions,
            text="✏️ Edit",
            font=config.FONT_BODY,
            bg="#F8FAFC",
            fg=config.COLOR_TEXT_MAIN,
            activebackground="#E2E8F0",
            activeforeground=config.COLOR_TEXT_MAIN,
            bd=1,
            relief="solid",
            highlightbackground="#E2E8F0",
            highlightthickness=1,
            cursor="hand2",
            padx=8,
            pady=4,
            command=self.open_edit_selected_teacher_dialog
        )
        btn_edit.pack(side=tk.LEFT, padx=3)

        btn_del = Button(
            right_actions,
            text="🗑️ Delete",
            font=config.FONT_BODY,
            bg="#FEF2F2",
            fg=config.COLOR_DANGER,
            activebackground=config.COLOR_DANGER,
            activeforeground="#FFFFFF",
            bd=1,
            relief="solid",
            highlightbackground="#FECACA",
            highlightthickness=1,
            cursor="hand2",
            padx=8,
            pady=4,
            command=self.delete_selected_teacher
        )
        btn_del.pack(side=tk.LEFT, padx=3)

        btn_ref = Button(
            right_actions,
            text="🔄",
            font=config.FONT_BODY_BOLD,
            bg="#F8FAFC",
            fg=config.COLOR_TEXT_MUTED,
            activebackground="#E2E8F0",
            activeforeground=config.COLOR_TEXT_MAIN,
            bd=1,
            relief="solid",
            highlightbackground="#E2E8F0",
            highlightthickness=1,
            cursor="hand2",
            padx=6,
            pady=4,
            command=self.load_teachers_tree
        )
        btn_ref.pack(side=tk.LEFT, padx=(3, 0))

        # ─────────────────────────────────────────────────────────────
        # Responsive Data Table / Faculty Grid
        # ─────────────────────────────────────────────────────────────
        table_card = config.create_card_frame(self.content_frame, padx=10, pady=10)
        table_card.pack(fill=tk.BOTH, expand=True)

        columns = ("id", "name", "subject", "workload", "status")
        self.teachers_tree = ttk.Treeview(table_card, columns=columns, show="headings", selectmode="browse")

        self.teachers_tree.heading("id", text="Staff ID", anchor=tk.W)
        self.teachers_tree.heading("name", text="Full Name", anchor=tk.W)
        self.teachers_tree.heading("subject", text="Department / Subject", anchor=tk.W)
        self.teachers_tree.heading("workload", text="Weekly Load", anchor=tk.CENTER)
        self.teachers_tree.heading("status", text="Status", anchor=tk.CENTER)

        self.teachers_tree.column("id", width=100, anchor=tk.W)
        self.teachers_tree.column("name", width=230, anchor=tk.W)
        self.teachers_tree.column("subject", width=180, anchor=tk.W)
        self.teachers_tree.column("workload", width=150, anchor=tk.CENTER)
        self.teachers_tree.column("status", width=130, anchor=tk.CENTER)

        # Status Tag Badges
        self.teachers_tree.tag_configure("available_pill", foreground="#059669")
        self.teachers_tree.tag_configure("assigned_sub_pill", foreground="#D97706")
        self.teachers_tree.tag_configure("on_leave_pill", foreground="#DC2626")

        scrollbar_y = ttk.Scrollbar(table_card, orient=tk.VERTICAL, command=self.teachers_tree.yview)
        scrollbar_x = ttk.Scrollbar(table_card, orient=tk.HORIZONTAL, command=self.teachers_tree.xview)
        self.teachers_tree.configure(yscrollcommand=scrollbar_y.set, xscrollcommand=scrollbar_x.set)

        scrollbar_y.pack(side=tk.RIGHT, fill=tk.Y)
        scrollbar_x.pack(side=tk.BOTTOM, fill=tk.X)
        self.teachers_tree.pack(fill=tk.BOTH, expand=True)

        # Double-click or Return to view timetable
        self.teachers_tree.bind("<Double-1>", lambda e: self.view_selected_teacher_timetable())
        self.teachers_tree.bind("<Return>", lambda e: self.view_selected_teacher_timetable())

        # Footer Hint
        hint_lbl = tk.Label(
            self.content_frame,
            text="💡 Tip: Double-click any teacher row to view their full weekly timetable schedule.",
            font=config.FONT_SMALL,
            fg=config.COLOR_TEXT_MUTED,
            bg=config.COLOR_BG_LIGHT
        )
        hint_lbl.pack(anchor=tk.W, pady=(6, 0))

        # Initial Load
        self.load_teachers_tree()

    def load_teachers_tree(self):
        for row in self.teachers_tree.get_children():
            self.teachers_tree.delete(row)

        import datetime
        today_str = datetime.date.today().strftime("%Y-%m-%d")

        # 1. Update KPI Cards
        t_total_row = database.fetch_one("SELECT COUNT(*) as cnt FROM teachers")
        t_total = t_total_row.get("cnt", 0) if isinstance(t_total_row, dict) else 0

        leave_row = database.fetch_one("SELECT COUNT(DISTINCT teacher_id) as cnt FROM leave_records WHERE leave_date=%s", (today_str,))
        on_leave = leave_row.get("cnt", 0) if isinstance(leave_row, dict) else 0
        present_today = max(0, t_total - on_leave)

        sub_row = database.fetch_one("SELECT COUNT(*) as cnt FROM substitutions WHERE sub_date=%s", (today_str,))
        active_subs = sub_row.get("cnt", 0) if isinstance(sub_row, dict) else 0

        if hasattr(self, "lbl_kpi_total") and self.lbl_kpi_total:
            try:
                self.lbl_kpi_total.configure(text=str(t_total))
                self.lbl_kpi_present.configure(text=str(present_today))
                self.lbl_kpi_leave.configure(text=str(on_leave))
                self.lbl_kpi_subs.configure(text=str(active_subs))
            except Exception:
                pass

        # 2. Query Workloads & Status Sets
        workloads = {}
        wl_rows = database.fetch_all("SELECT teacher_id, COUNT(*) as cnt FROM timetable GROUP BY teacher_id") or []
        for r in wl_rows:
            if isinstance(r, dict) and "teacher_id" in r:
                workloads[r["teacher_id"]] = r.get("cnt", 0)

        leave_set = set()
        l_rows = database.fetch_all("SELECT DISTINCT teacher_id FROM leave_records WHERE leave_date=%s", (today_str,)) or []
        for r in l_rows:
            if isinstance(r, dict) and "teacher_id" in r:
                leave_set.add(r["teacher_id"])

        sub_set = set()
        s_rows = database.fetch_all("SELECT DISTINCT substitute_teacher_id FROM substitutions WHERE sub_date=%s", (today_str,)) or []
        for r in s_rows:
            if isinstance(r, dict) and "substitute_teacher_id" in r:
                sub_set.add(r["substitute_teacher_id"])

        # 3. Filtered Query
        search_query = self.ent_teacher_search.get().strip() if hasattr(self, "ent_teacher_search") else ""
        selected_dept = self.cmb_teacher_dept.get() if hasattr(self, "cmb_teacher_dept") else "All Departments"

        conds = []
        params = []

        if search_query:
            conds.append("(name LIKE %s OR teacher_id LIKE %s OR username LIKE %s OR subject LIKE %s)")
            params.extend([f"%{search_query}%", f"%{search_query}%", f"%{search_query}%", f"%{search_query}%"])

        if selected_dept and selected_dept != "All Departments":
            conds.append("subject = %s")
            params.append(selected_dept)

        if conds:
            sql = f"SELECT * FROM teachers WHERE {' AND '.join(conds)} ORDER BY teacher_id ASC"
            rows = database.fetch_all(sql, tuple(params))
        else:
            rows = database.fetch_all("SELECT * FROM teachers ORDER BY teacher_id ASC")

        for r in (rows or []):
            tid = r["teacher_id"]
            name = r["name"]
            subj = r["subject"]
            periods = workloads.get(tid, 0)
            load_txt = f"{periods}/28 Periods"

            if tid in leave_set:
                disp_st = "● On Leave"
                tag_name = "on_leave_pill"
            elif tid in sub_set:
                disp_st = "● Assigned Sub"
                tag_name = "assigned_sub_pill"
            else:
                disp_st = "● Available"
                tag_name = "available_pill"

            self.teachers_tree.insert("", tk.END, values=(
                tid, name, subj, load_txt, disp_st
            ), tags=(tag_name,))

    def view_selected_teacher_timetable(self):
        selected = self.teachers_tree.selection()
        if not selected:
            messagebox.showinfo("Select Teacher", "Please select a teacher from the table to view their timetable.", parent=self)
            return

        vals = self.teachers_tree.item(selected[0], "values")
        tid = vals[0]
        name = vals[1]
        subj = vals[2]
        self.open_teacher_timetable_modal(tid, name, subj)

    def open_teacher_timetable_modal(self, teacher_id, teacher_name, subject):
        dlg = config.BaseToplevel(self)
        dlg.title(f"Weekly Timetable — {teacher_name} ({teacher_id})")
        dlg.configure(bg=config.COLOR_BG_LIGHT)
        dlg.transient(self)
        dlg.grab_set()

        config.setup_adaptive_window(dlg, base_width=980, base_height=560, min_width=800, min_height=480, allow_resize=True)

        # Header Banner
        top_banner = tk.Frame(dlg, bg="#1E4F91", padx=20, pady=12)
        top_banner.pack(fill=tk.X)

        tk.Label(
            top_banner,
            text=f"📅 Weekly Timetable: {teacher_name}",
            font=(config.FONT_FAMILY, 14, "bold"),
            fg="#FFFFFF",
            bg="#1E4F91"
        ).pack(anchor=tk.W)

        tk.Label(
            top_banner,
            text=f"Staff ID: {teacher_id}   •   Department / Subject: {subject}",
            font=(config.FONT_FAMILY, 10),
            fg="#BFDBFE",
            bg="#1E4F91"
        ).pack(anchor=tk.W, pady=(2, 0))

        # Body Grid
        content = tk.Frame(dlg, bg=config.COLOR_BG_LIGHT, padx=16, pady=12)
        content.pack(fill=tk.BOTH, expand=True)

        slots = timetable.get_teacher_timetable(teacher_id) or []
        slot_map = {}
        for s in slots:
            slot_map[(s["day"], s["period"])] = s

        grid_frame = tk.Frame(content, bg=config.COLOR_CARD_BORDER, bd=1, relief=tk.SOLID)
        grid_frame.pack(fill=tk.BOTH, expand=True)

        # Header Row
        tk.Label(
            grid_frame, text="Day / Period", font=(config.FONT_FAMILY, 9, "bold"),
            bg="#F1F5F9", fg=config.COLOR_TEXT_MAIN, padx=8, pady=4, bd=1, relief=tk.SOLID
        ).grid(row=0, column=0, sticky="nsew")

        for p in config.PERIODS:
            grid_frame.columnconfigure(p, weight=1)
            p_hdr = tk.Frame(grid_frame, bg="#F1F5F9", bd=1, relief=tk.SOLID, padx=3, pady=3)
            p_hdr.grid(row=0, column=p, sticky="nsew")
            tk.Label(p_hdr, text=f"Period {p}", font=(config.FONT_FAMILY, 9, "bold"), bg="#F1F5F9", fg=config.COLOR_TEXT_MAIN).pack()
            timing = config.PERIOD_TIMINGS.get(p, "")
            tk.Label(p_hdr, text=timing, font=(config.FONT_FAMILY, 7), bg="#F1F5F9", fg=config.COLOR_TEXT_MUTED).pack()

        days = config.DAYS
        total_scheduled = len(slots)

        for r_idx, day in enumerate(days, start=1):
            grid_frame.rowconfigure(r_idx, weight=1)
            tk.Label(
                grid_frame, text=day[:3].upper(), font=(config.FONT_FAMILY, 9, "bold"),
                bg="#F8FAFC", fg=config.COLOR_TEXT_MUTED, padx=8, pady=4, bd=1, relief=tk.SOLID
            ).grid(row=r_idx, column=0, sticky="nsew")

            for p in config.PERIODS:
                cell = slot_map.get((day, p))
                if cell:
                    c_text = f"Class {cell['class_name']}-{cell['division']}\n{cell['subject']}"
                    lbl_cell = tk.Label(
                        grid_frame,
                        text=c_text,
                        font=(config.FONT_FAMILY, 8, "bold"),
                        bg="#EFF6FF",
                        fg="#1D4ED8",
                        padx=3,
                        pady=3,
                        bd=1,
                        relief=tk.SOLID
                    )
                else:
                    lbl_cell = tk.Label(
                        grid_frame,
                        text="- Free -",
                        font=(config.FONT_FAMILY, 8),
                        bg="#FFFFFF",
                        fg="#94A3B8",
                        padx=3,
                        pady=3,
                        bd=1,
                        relief=tk.SOLID
                    )
                lbl_cell.grid(row=r_idx, column=p, sticky="nsew")

        # Bottom Bar
        foot = tk.Frame(dlg, bg=config.COLOR_BG_LIGHT, padx=16, pady=10)
        foot.pack(fill=tk.X)

        tk.Label(
            foot,
            text=f"Total Weekly Load: {total_scheduled} Periods / 28 Standard Capacity",
            font=(config.FONT_FAMILY, 10, "bold"),
            fg="#10B981" if total_scheduled <= 28 else "#EF4444",
            bg=config.COLOR_BG_LIGHT
        ).pack(side=tk.LEFT)

        Button(
            foot,
            text="Close Window",
            font=config.FONT_BODY_BOLD,
            bg="#1E4F91",
            fg="#FFFFFF",
            activebackground="#1769E0",
            activeforeground="#FFFFFF",
            bd=0,
            cursor="hand2",
            padx=12,
            pady=4,
            command=dlg.destroy
        ).pack(side=tk.RIGHT)

    def open_add_teacher_dialog(self):
        dlg = config.BaseToplevel(self)
        dlg.title("Add New Faculty Member")
        dlg.configure(bg=config.COLOR_BG_LIGHT)
        dlg.transient(self)
        dlg.grab_set()

        config.setup_adaptive_window(dlg, base_width=440, base_height=490, min_width=380, min_height=430, allow_resize=True)

        head = tk.Frame(dlg, bg="#1E4F91", padx=16, pady=12)
        head.pack(fill=tk.X)
        tk.Label(head, text="➕ Register New Faculty Member", font=(config.FONT_FAMILY, 12, "bold"), fg="#FFFFFF", bg="#1E4F91").pack(anchor=tk.W)

        body = tk.Frame(dlg, bg=config.COLOR_BG_LIGHT, padx=24, pady=14)
        body.pack(fill=tk.BOTH, expand=True)

        fields = [
            ("Teacher ID:", "tid", "e.g. T048"),
            ("Full Name:", "name", "e.g. Dr. Robert Vance"),
            ("Username:", "uname", "e.g. rvance"),
            ("Password:", "pass", "e.g. pass123"),
            ("Primary Subject / Department:", "subject", None)
        ]

        entries = {}
        for lbl_txt, key, placeholder in fields:
            tk.Label(body, text=lbl_txt, font=config.FONT_BODY_BOLD, fg=config.COLOR_TEXT_MAIN, bg=config.COLOR_BG_LIGHT).pack(anchor=tk.W, pady=(4, 1))
            if key == "subject":
                ent = ttk.Combobox(body, values=config.SUBJECTS, font=config.FONT_BODY)
                if config.SUBJECTS:
                    ent.set(config.SUBJECTS[0])
            else:
                ent = PlaceholderEntry(body, placeholder=placeholder or "", is_password=(key == "pass"), font=config.FONT_BODY)
            ent.pack(fill=tk.X, pady=(0, 6))
            entries[key] = ent

        def save_teacher():
            tid = entries["tid"].get().strip()
            name = entries["name"].get().strip()
            uname = entries["uname"].get().strip()
            pwd = entries["pass"].get().strip()
            subj = entries["subject"].get().strip()

            if not tid or not name or not uname or not pwd or not subj:
                messagebox.showwarning("Validation Error", "All fields are required.", parent=dlg)
                return

            if database.fetch_one("SELECT * FROM teachers WHERE teacher_id = %s", (tid,)):
                messagebox.showerror("Duplicate Staff ID", f"Teacher ID '{tid}' already exists in the system.", parent=dlg)
                return

            if database.fetch_one("SELECT * FROM users WHERE username = %s", (uname,)):
                messagebox.showerror("Duplicate Username", f"Username '{uname}' already taken. Please choose another username.", parent=dlg)
                return

            sql_t = "INSERT INTO teachers (teacher_id, name, username, password, subject, status) VALUES (%s, %s, %s, %s, %s, 'ACTIVE')"
            success, err = database.execute_query(sql_t, (tid, name, uname, pwd, subj))
            if success:
                database.execute_query("INSERT INTO users (username, password, role, teacher_id) VALUES (%s, %s, 'TEACHER', %s)", (uname, pwd, tid))
                messagebox.showinfo("Success", f"Teacher '{name}' registered successfully!", parent=self)
                dlg.destroy()
                self.load_teachers_tree()
            else:
                messagebox.showerror("Error", f"Failed to add teacher: {err}", parent=dlg)

        btn_row = tk.Frame(body, bg=config.COLOR_BG_LIGHT)
        btn_row.pack(fill=tk.X, pady=(12, 0))

        Button(
            btn_row, text="Register Teacher", font=config.FONT_BODY_BOLD,
            bg="#1E4F91", fg="#FFFFFF", activebackground="#1769E0", activeforeground="#FFFFFF",
            bd=0, cursor="hand2", padx=12, pady=6, command=save_teacher
        ).pack(side=tk.RIGHT, padx=(6, 0))

        Button(
            btn_row, text="Cancel", font=config.FONT_BODY,
            bg="#F1F5F9", fg=config.COLOR_TEXT_MAIN, activebackground="#E2E8F0",
            bd=1, relief="solid", highlightbackground="#CBD5E1", highlightthickness=1,
            cursor="hand2", padx=10, pady=6, command=dlg.destroy
        ).pack(side=tk.RIGHT)

    def open_edit_selected_teacher_dialog(self):
        selected = self.teachers_tree.selection()
        if not selected:
            messagebox.showinfo("Select Teacher", "Please select a teacher from the table to edit.", parent=self)
            return

        vals = self.teachers_tree.item(selected[0], "values")
        tid = vals[0]
        t = database.fetch_one("SELECT * FROM teachers WHERE teacher_id = %s", (tid,))
        if not t:
            messagebox.showerror("Not Found", "Teacher record could not be found.", parent=self)
            return

        dlg = config.BaseToplevel(self)
        dlg.title(f"Edit Teacher — {t['name']} ({tid})")
        dlg.configure(bg=config.COLOR_BG_LIGHT)
        dlg.transient(self)
        dlg.grab_set()

        config.setup_adaptive_window(dlg, base_width=440, base_height=490, min_width=380, min_height=430, allow_resize=True)

        head = tk.Frame(dlg, bg="#1E4F91", padx=16, pady=12)
        head.pack(fill=tk.X)
        tk.Label(head, text=f"✏️ Edit Profile: {t['name']}", font=(config.FONT_FAMILY, 12, "bold"), fg="#FFFFFF", bg="#1E4F91").pack(anchor=tk.W)

        body = tk.Frame(dlg, bg=config.COLOR_BG_LIGHT, padx=24, pady=14)
        body.pack(fill=tk.BOTH, expand=True)

        tk.Label(body, text="Teacher ID (Staff Code):", font=config.FONT_BODY_BOLD, fg=config.COLOR_TEXT_MUTED, bg=config.COLOR_BG_LIGHT).pack(anchor=tk.W, pady=(4, 1))
        ent_tid = tk.Entry(body, font=config.FONT_BODY, bg="#F1F5F9", fg="#64748B", bd=1, relief="solid")
        ent_tid.insert(0, tid)
        ent_tid.configure(state="readonly")
        ent_tid.pack(fill=tk.X, pady=(0, 6))

        tk.Label(body, text="Full Name:", font=config.FONT_BODY_BOLD, fg=config.COLOR_TEXT_MAIN, bg=config.COLOR_BG_LIGHT).pack(anchor=tk.W, pady=(4, 1))
        ent_name = tk.Entry(body, font=config.FONT_BODY, bd=1, relief="solid")
        ent_name.insert(0, t["name"])
        ent_name.pack(fill=tk.X, pady=(0, 6))

        tk.Label(body, text="Username:", font=config.FONT_BODY_BOLD, fg=config.COLOR_TEXT_MAIN, bg=config.COLOR_BG_LIGHT).pack(anchor=tk.W, pady=(4, 1))
        ent_uname = tk.Entry(body, font=config.FONT_BODY, bd=1, relief="solid")
        ent_uname.insert(0, t["username"])
        ent_uname.pack(fill=tk.X, pady=(0, 6))

        tk.Label(body, text="Password:", font=config.FONT_BODY_BOLD, fg=config.COLOR_TEXT_MAIN, bg=config.COLOR_BG_LIGHT).pack(anchor=tk.W, pady=(4, 1))
        ent_pass = tk.Entry(body, font=config.FONT_BODY, bd=1, relief="solid")
        ent_pass.insert(0, t["password"])
        ent_pass.pack(fill=tk.X, pady=(0, 6))

        tk.Label(body, text="Primary Subject / Department:", font=config.FONT_BODY_BOLD, fg=config.COLOR_TEXT_MAIN, bg=config.COLOR_BG_LIGHT).pack(anchor=tk.W, pady=(4, 1))
        cmb_subj = ttk.Combobox(body, values=config.SUBJECTS, font=config.FONT_BODY)
        cmb_subj.set(t["subject"])
        cmb_subj.pack(fill=tk.X, pady=(0, 6))

        def update_teacher():
            name = ent_name.get().strip()
            uname = ent_uname.get().strip()
            pwd = ent_pass.get().strip()
            subj = cmb_subj.get().strip()

            if not name or not uname or not pwd or not subj:
                messagebox.showwarning("Validation Error", "All fields are required.", parent=dlg)
                return

            sql_t = "UPDATE teachers SET name=%s, username=%s, password=%s, subject=%s WHERE teacher_id=%s"
            success, err = database.execute_query(sql_t, (name, uname, pwd, subj, tid))
            if success:
                database.execute_query("UPDATE users SET username=%s, password=%s WHERE teacher_id=%s", (uname, pwd, tid))
                messagebox.showinfo("Success", f"Teacher '{tid}' updated successfully!", parent=self)
                dlg.destroy()
                self.load_teachers_tree()
            else:
                messagebox.showerror("Error", f"Failed to update teacher: {err}", parent=dlg)

        btn_row = tk.Frame(body, bg=config.COLOR_BG_LIGHT)
        btn_row.pack(fill=tk.X, pady=(12, 0))

        Button(
            btn_row, text="Update Teacher", font=config.FONT_BODY_BOLD,
            bg="#1E4F91", fg="#FFFFFF", activebackground="#1769E0", activeforeground="#FFFFFF",
            bd=0, cursor="hand2", padx=12, pady=6, command=update_teacher
        ).pack(side=tk.RIGHT, padx=(6, 0))

        Button(
            btn_row, text="Cancel", font=config.FONT_BODY,
            bg="#F1F5F9", fg=config.COLOR_TEXT_MAIN, activebackground="#E2E8F0",
            bd=1, relief="solid", highlightbackground="#CBD5E1", highlightthickness=1,
            cursor="hand2", padx=10, pady=6, command=dlg.destroy
        ).pack(side=tk.RIGHT)

    def delete_selected_teacher(self):
        selected = self.teachers_tree.selection()
        if not selected:
            messagebox.showinfo("Select Teacher", "Please select a teacher from the table to delete.", parent=self)
            return

        vals = self.teachers_tree.item(selected[0], "values")
        tid = vals[0]
        name = vals[1]

        if messagebox.askyesno("Confirm Delete", f"Are you sure you want to delete teacher '{name}' ({tid})?\n\nThis will also remove all associated timetables.", parent=self):
            success, err = database.execute_query("DELETE FROM teachers WHERE teacher_id = %s", (tid,))
            if success:
                messagebox.showinfo("Success", f"Teacher '{name}' ({tid}) has been deleted.", parent=self)
                self.load_teachers_tree()
            else:
                messagebox.showerror("Error", f"Failed to delete teacher: {err}", parent=self)

    # Legacy compatibility methods
    def on_teacher_select(self, event=None):
        pass

    def clear_teacher_form(self):
        pass

    def add_teacher(self):
        self.open_add_teacher_dialog()

    def update_teacher(self):
        self.open_edit_selected_teacher_dialog()

    def delete_teacher(self):
        self.delete_selected_teacher()

    # =========================================================================
    # 2. MASTER TIMETABLE MANAGEMENT & DIGITIZATION MODULE
    # =========================================================================
    PERIOD_TIMINGS = config.PERIOD_TIMINGS

    SUBJECT_THEMES = {
        "Maths": {"bg": "#FEF3C7", "fg": "#92400E", "border": "#FDE68A"},
        "Mathematics": {"bg": "#FEF3C7", "fg": "#92400E", "border": "#FDE68A"},
        "Physics": {"bg": "#E0F2FE", "fg": "#0369A1", "border": "#BAE6FD"},
        "Chemistry": {"bg": "#FCE7F3", "fg": "#BE185D", "border": "#FBCFE8"},
        "Biology": {"bg": "#DCFCE7", "fg": "#15803D", "border": "#BBF7D0"},
        "Science": {"bg": "#E0E7FF", "fg": "#4338CA", "border": "#C7D2FE"},
        "English": {"bg": "#F3E8FF", "fg": "#6B21A8", "border": "#E9D5FF"},
        "Hindi": {"bg": "#FFEDD5", "fg": "#C2410C", "border": "#FED7AA"},
        "Social Science": {"bg": "#ECFDF5", "fg": "#047857", "border": "#A7F3D0"},
        "Computer Science": {"bg": "#EDE9FE", "fg": "#5B21B6", "border": "#DDD6FE"},
        "Physical Education": {"bg": "#FEE2E2", "fg": "#B91C1C", "border": "#FECACA"},
        "Music": {"bg": "#FDF2F8", "fg": "#9D174D", "border": "#FBCFE8"},
    }
    DEFAULT_SUBJECT_THEME = {"bg": "#F1F5F9", "fg": "#334155", "border": "#E2E8F0"}

    def show_timetable_tab(self):
        self.highlight_nav("TIMETABLE")
        self.clear_content()

        if not hasattr(self, "current_tt_view"):
            self.current_tt_view = "CLASS"
        if not hasattr(self, "current_tt_day"):
            self.current_tt_day = "ALL"

        # ─────────────────────────────────────────────────────────────
        # Header & Subtitle
        # ─────────────────────────────────────────────────────────────
        top_bar = tk.Frame(self.content_frame, bg=config.COLOR_BG_LIGHT)
        top_bar.pack(fill=tk.X, pady=(0, 6))

        lbl_title = tk.Label(
            top_bar,
            text="📅 Master Timetable Management & Digitization",
            font=config.FONT_TITLE,
            fg=config.COLOR_TEXT_MAIN,
            bg=config.COLOR_BG_LIGHT
        )
        lbl_title.pack(anchor=tk.W)

        lbl_sub = tk.Label(
            top_bar,
            text="Interactive multi-perspective schedule planner, automated conflict validation, and paper timetable digitization",
            font=config.FONT_SMALL,
            fg=config.COLOR_TEXT_MUTED,
            bg=config.COLOR_BG_LIGHT
        )
        lbl_sub.pack(anchor=tk.W, pady=(1, 0))

        # ─────────────────────────────────────────────────────────────
        # 1. TOP KPI METRIC CARDS
        # ─────────────────────────────────────────────────────────────
        kpi_row = tk.Frame(self.content_frame, bg=config.COLOR_BG_LIGHT)
        kpi_row.pack(fill=tk.X, pady=(4, 10))

        k1, self.lbl_kpi_tt_slots = config.create_stat_card(kpi_row, "TOTAL SCHEDULED SLOTS", "0", "📅", accent_color="#1E4F91")
        k1.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 5))

        k2, self.lbl_kpi_tt_classes = config.create_stat_card(kpi_row, "CLASSES MANAGED", "0", "👥", accent_color="#10B981")
        k2.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=5)

        k3, _ = config.create_stat_card(kpi_row, "PERIODS PER DAY", "9", "⏳", accent_color="#3B82F6")
        k3.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=5)

        k4, self.lbl_kpi_tt_conflicts = config.create_stat_card(kpi_row, "CONFLICT STATUS", "100% Validated", "🛡️", accent_color="#10B981")
        k4.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(5, 0))

        # ─────────────────────────────────────────────────────────────
        # 2. TOOLBAR & CONTROLS
        # ─────────────────────────────────────────────────────────────
        toolbar_card = config.create_card_frame(self.content_frame, padx=12, pady=10)
        toolbar_card.pack(fill=tk.X, pady=(0, 10))

        # Line 1: View Switcher Tabs + Action Buttons
        tb_top_row = tk.Frame(toolbar_card, bg=config.COLOR_CARD_BG)
        tb_top_row.pack(fill=tk.X, pady=(0, 8))

        # View Switcher Tabs
        view_tabs_frame = tk.Frame(tb_top_row, bg="#F1F5F9", bd=1, relief=tk.SOLID, highlightbackground="#E2E8F0")
        view_tabs_frame.pack(side=tk.LEFT)

        self.btn_view_class = Button(
            view_tabs_frame,
            text="🗂️ Class View",
            font=config.FONT_BODY_BOLD if self.current_tt_view == "CLASS" else config.FONT_BODY,
            bg="#1E4F91" if self.current_tt_view == "CLASS" else "#F1F5F9",
            fg="#FFFFFF" if self.current_tt_view == "CLASS" else config.COLOR_TEXT_MAIN,
            activebackground="#1769E0",
            activeforeground="#FFFFFF",
            bd=0,
            cursor="hand2",
            padx=10,
            pady=4,
            command=lambda: self.switch_tt_view("CLASS")
        )
        self.btn_view_class.pack(side=tk.LEFT, padx=1, pady=1)

        self.btn_view_teacher = Button(
            view_tabs_frame,
            text="👨‍🏫 Teacher View",
            font=config.FONT_BODY_BOLD if self.current_tt_view == "TEACHER" else config.FONT_BODY,
            bg="#1E4F91" if self.current_tt_view == "TEACHER" else "#F1F5F9",
            fg="#FFFFFF" if self.current_tt_view == "TEACHER" else config.COLOR_TEXT_MAIN,
            activebackground="#1769E0",
            activeforeground="#FFFFFF",
            bd=0,
            cursor="hand2",
            padx=10,
            pady=4,
            command=lambda: self.switch_tt_view("TEACHER")
        )
        self.btn_view_teacher.pack(side=tk.LEFT, padx=1, pady=1)

        self.btn_view_master = Button(
            view_tabs_frame,
            text="▦ Master Table",
            font=config.FONT_BODY_BOLD if self.current_tt_view == "MASTER" else config.FONT_BODY,
            bg="#1E4F91" if self.current_tt_view == "MASTER" else "#F1F5F9",
            fg="#FFFFFF" if self.current_tt_view == "MASTER" else config.COLOR_TEXT_MAIN,
            activebackground="#1769E0",
            activeforeground="#FFFFFF",
            bd=0,
            cursor="hand2",
            padx=10,
            pady=4,
            command=lambda: self.switch_tt_view("MASTER")
        )
        self.btn_view_master.pack(side=tk.LEFT, padx=1, pady=1)

        # Right Action Buttons: + Add Slot & aSc Paper Grid Entry
        actions_frame = tk.Frame(tb_top_row, bg=config.COLOR_CARD_BG)
        actions_frame.pack(side=tk.RIGHT)

        btn_add_slot = Button(
            actions_frame,
            text="+ Add Slot",
            font=config.FONT_BODY_BOLD,
            bg="#1E4F91",
            fg="#FFFFFF",
            activebackground="#1769E0",
            activeforeground="#FFFFFF",
            bd=0,
            cursor="hand2",
            padx=12,
            pady=4,
            command=self.open_add_slot_dialog
        )
        btn_add_slot.pack(side=tk.LEFT, padx=4)

        btn_asc = Button(
            actions_frame,
            text="⚡ aSc Paper Grid Entry",
            font=config.FONT_BODY_BOLD,
            bg="#059669",
            fg="#FFFFFF",
            activebackground="#047857",
            activeforeground="#FFFFFF",
            bd=0,
            cursor="hand2",
            padx=12,
            pady=4,
            command=self.open_asc_grid_dialog
        )
        btn_asc.pack(side=tk.LEFT, padx=(4, 0))

        # Line 2: Dynamic Filters based on active view (Class / Teacher / Day selector / Search)
        tb_filter_row = tk.Frame(toolbar_card, bg=config.COLOR_CARD_BG)
        tb_filter_row.pack(fill=tk.X)

        # Populate class divisions from DB or fallback
        class_div_rows = database.fetch_all("SELECT DISTINCT class_name, division FROM timetable ORDER BY CAST(class_name AS UNSIGNED) ASC, division ASC") or []
        if class_div_rows:
            self.class_div_options = [f"Class {r['class_name']} - {r['division']}" for r in class_div_rows]
        else:
            self.class_div_options = [f"Class {c} - {d}" for c in config.CLASSES for d in config.DIVISIONS[:2]]

        # Populate teachers list
        t_rows = database.fetch_all("SELECT teacher_id, name, subject FROM teachers ORDER BY teacher_id ASC") or []
        self.teacher_options = [f"{t['teacher_id']} - {t['name']} ({t['subject']})" for t in t_rows]

        # Contextual filter selector:
        self.filter_controls_frame = tk.Frame(tb_filter_row, bg=config.COLOR_CARD_BG)
        self.filter_controls_frame.pack(side=tk.LEFT, fill=tk.X, expand=True)

        self.setup_view_filters()

        # Day Selector Tabs / Pills
        day_pills_frame = tk.Frame(tb_filter_row, bg=config.COLOR_CARD_BG)
        day_pills_frame.pack(side=tk.RIGHT)

        tk.Label(day_pills_frame, text="Day Filter:", font=config.FONT_BODY_BOLD, fg=config.COLOR_TEXT_MUTED, bg=config.COLOR_CARD_BG).pack(side=tk.LEFT, padx=(0, 4))

        self.day_buttons = {}
        day_keys = [("All", "ALL"), ("Mon", "Monday"), ("Tue", "Tuesday"), ("Wed", "Wednesday"), ("Thu", "Thursday"), ("Fri", "Friday"), ("Sat", "Saturday")]
        for lbl_d, d_val in day_keys:
            is_active = (self.current_tt_day == d_val)
            btn_d = Button(
                day_pills_frame,
                text=lbl_d,
                font=config.FONT_SMALL,
                bg="#1E4F91" if is_active else "#F1F5F9",
                fg="#FFFFFF" if is_active else config.COLOR_TEXT_MAIN,
                activebackground="#1769E0",
                activeforeground="#FFFFFF",
                bd=1,
                relief="solid",
                highlightbackground="#CBD5E1",
                highlightthickness=1,
                cursor="hand2",
                padx=6,
                pady=2,
                command=lambda dv=d_val: self.switch_tt_day(dv)
            )
            btn_d.pack(side=tk.LEFT, padx=1)
            self.day_buttons[d_val] = btn_d

        # ─────────────────────────────────────────────────────────────
        # 3. INTERACTIVE SCHEDULE MATRIX / DATA CONTAINER
        # ─────────────────────────────────────────────────────────────
        self.tt_view_container = tk.Frame(self.content_frame, bg=config.COLOR_BG_LIGHT)
        self.tt_view_container.pack(fill=tk.BOTH, expand=True)

        self.render_current_tt_view()
        self.refresh_tt_kpis()

    def setup_view_filters(self):
        for widget in self.filter_controls_frame.winfo_children():
            widget.destroy()

        if self.current_tt_view == "CLASS":
            tk.Label(self.filter_controls_frame, text="Class & Division:", font=config.FONT_BODY_BOLD, fg=config.COLOR_TEXT_MAIN, bg=config.COLOR_CARD_BG).pack(side=tk.LEFT, padx=(0, 6))

            if not hasattr(self, "selected_tt_class_div") or self.selected_tt_class_div not in self.class_div_options:
                self.selected_tt_class_div = self.class_div_options[0] if self.class_div_options else "Class 10 - A"

            self.cmb_tt_class_selector = ttk.Combobox(
                self.filter_controls_frame,
                values=self.class_div_options,
                state="readonly",
                font=config.FONT_BODY,
                width=18
            )
            self.cmb_tt_class_selector.set(self.selected_tt_class_div)
            self.cmb_tt_class_selector.pack(side=tk.LEFT, padx=(0, 15))
            self.cmb_tt_class_selector.bind("<<ComboboxSelected>>", self.on_class_div_selected)

        elif self.current_tt_view == "TEACHER":
            tk.Label(self.filter_controls_frame, text="Select Teacher:", font=config.FONT_BODY_BOLD, fg=config.COLOR_TEXT_MAIN, bg=config.COLOR_CARD_BG).pack(side=tk.LEFT, padx=(0, 6))

            if not hasattr(self, "selected_tt_teacher") or self.selected_tt_teacher not in self.teacher_options:
                self.selected_tt_teacher = self.teacher_options[0] if self.teacher_options else ""

            self.cmb_tt_teacher_selector = ttk.Combobox(
                self.filter_controls_frame,
                values=self.teacher_options,
                state="readonly",
                font=config.FONT_BODY,
                width=30
            )
            if self.selected_tt_teacher:
                self.cmb_tt_teacher_selector.set(self.selected_tt_teacher)
            self.cmb_tt_teacher_selector.pack(side=tk.LEFT, padx=(0, 15))
            self.cmb_tt_teacher_selector.bind("<<ComboboxSelected>>", self.on_teacher_selected)

        else:  # MASTER TABLE VIEW
            tk.Label(self.filter_controls_frame, text="Search Slots:", font=config.FONT_BODY_BOLD, fg=config.COLOR_TEXT_MAIN, bg=config.COLOR_CARD_BG).pack(side=tk.LEFT, padx=(0, 6))
            self.ent_tt_search = PlaceholderEntry(
                self.filter_controls_frame,
                placeholder="🔍 Search subject, teacher, class or room...",
                font=config.FONT_BODY,
                width=32
            )
            self.ent_tt_search.pack(side=tk.LEFT, padx=(0, 10))
            self.ent_tt_search.bind("<KeyRelease>", lambda e: self.load_timetable_tree())

    def on_class_div_selected(self, event=None):
        self.selected_tt_class_div = self.cmb_tt_class_selector.get()
        self.render_current_tt_view()

    def on_teacher_selected(self, event=None):
        self.selected_tt_teacher = self.cmb_tt_teacher_selector.get()
        self.render_current_tt_view()

    def switch_tt_view(self, mode):
        self.current_tt_view = mode
        # Update tab styling
        for btn, key in [(self.btn_view_class, "CLASS"), (self.btn_view_teacher, "TEACHER"), (self.btn_view_master, "MASTER")]:
            is_active = (key == mode)
            btn.configure(
                font=config.FONT_BODY_BOLD if is_active else config.FONT_BODY,
                bg="#1E4F91" if is_active else "#F1F5F9",
                fg="#FFFFFF" if is_active else config.COLOR_TEXT_MAIN
            )
        self.setup_view_filters()
        self.render_current_tt_view()

    def switch_tt_day(self, day_val):
        self.current_tt_day = day_val
        for dv, btn in self.day_buttons.items():
            is_active = (dv == day_val)
            btn.configure(
                bg="#1E4F91" if is_active else "#F1F5F9",
                fg="#FFFFFF" if is_active else config.COLOR_TEXT_MAIN
            )
        self.render_current_tt_view()

    def refresh_tt_kpis(self):
        try:
            total_slots_row = database.fetch_one("SELECT COUNT(*) as cnt FROM timetable")
            total_slots = total_slots_row.get("cnt", 0) if isinstance(total_slots_row, dict) else 0

            classes_row = database.fetch_one("SELECT COUNT(DISTINCT CONCAT(class_name, '-', division)) as cnt FROM timetable")
            classes_cnt = classes_row.get("cnt", 0) if isinstance(classes_row, dict) else 0

            # Check collisions: teacher double-booked in same day & period
            conflict_row = database.fetch_one("""
                SELECT COUNT(*) as cnt FROM (
                    SELECT teacher_id, day, period, COUNT(*) as c
                    FROM timetable
                    GROUP BY teacher_id, day, period
                    HAVING c > 1
                ) as conflicts
            """)
            conflicts = conflict_row.get("cnt", 0) if isinstance(conflict_row, dict) else 0

            if hasattr(self, "lbl_kpi_tt_slots") and self.lbl_kpi_tt_slots:
                self.lbl_kpi_tt_slots.configure(text=str(total_slots))
                self.lbl_kpi_tt_classes.configure(text=str(classes_cnt))
                if conflicts == 0:
                    self.lbl_kpi_tt_conflicts.configure(text="0 Conflicts • 100% Validated", text_color="#10B981")
                else:
                    self.lbl_kpi_tt_conflicts.configure(text=f"⚠️ {conflicts} Collision(s) Detected", text_color="#EF4444")
        except Exception:
            pass

    def render_current_tt_view(self):
        for widget in self.tt_view_container.winfo_children():
            widget.destroy()

        if self.current_tt_view in ("CLASS", "TEACHER"):
            self.render_interactive_schedule_matrix()
        else:
            self.render_master_table_view()

    # ─────────────────────────────────────────────────────────────
    # Interactive Weekly Schedule Matrix (8 Periods × 6 Days)
    # ─────────────────────────────────────────────────────────────
    def render_interactive_schedule_matrix(self):
        matrix_card = config.create_card_frame(self.tt_view_container, padx=10, pady=10)
        matrix_card.pack(fill=tk.BOTH, expand=True)

        # Determine target query
        slots = []
        target_info = ""

        if self.current_tt_view == "CLASS":
            c_str = getattr(self, "selected_tt_class_div", "Class 10 - A")
            # Parse Class and Div
            parts = c_str.replace("Class ", "").split(" - ")
            c_name = parts[0] if len(parts) > 0 else "10"
            div = parts[1] if len(parts) > 1 else "A"
            target_info = f"Showing Schedule for Class {c_name}-{div}"

            sql = """
                SELECT t.*, tr.name as teacher_name
                FROM timetable t
                JOIN teachers tr ON t.teacher_id = tr.teacher_id
                WHERE t.class_name = %s AND t.division = %s
                ORDER BY FIELD(t.day, 'Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday'), t.period ASC
            """
            slots = database.fetch_all(sql, (c_name, div)) or []

        else:  # TEACHER VIEW
            t_str = getattr(self, "selected_tt_teacher", "")
            tid = t_str.split(" - ")[0] if " - " in t_str else ""
            target_info = f"Showing Schedule for Faculty: {t_str}"

            if tid:
                sql = """
                    SELECT t.*, tr.name as teacher_name
                    FROM timetable t
                    JOIN teachers tr ON t.teacher_id = tr.teacher_id
                    WHERE t.teacher_id = %s
                    ORDER BY FIELD(t.day, 'Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday'), t.period ASC
                """
                slots = database.fetch_all(sql, (tid,)) or []

        slot_map = {}
        for s in slots:
            slot_map.setdefault((s["day"], s["period"]), []).append(s)

        # Top subtitle info bar
        sub_info_bar = tk.Frame(matrix_card, bg=config.COLOR_CARD_BG)
        sub_info_bar.pack(fill=tk.X, pady=(0, 8))

        tk.Label(
            sub_info_bar,
            text=f"📌 {target_info}   •   Scheduled Load: {len(slots)} Periods",
            font=config.FONT_BODY_BOLD,
            fg=config.COLOR_TEXT_MAIN,
            bg=config.COLOR_CARD_BG
        ).pack(side=tk.LEFT)

        tk.Label(
            sub_info_bar,
            text="💡 Click an occupied card to Edit/Delete • Click a Free slot to Add",
            font=config.FONT_SMALL,
            fg=config.COLOR_TEXT_MUTED,
            bg=config.COLOR_CARD_BG
        ).pack(side=tk.RIGHT)

        # Scrollable grid container
        grid_outer = tk.Frame(matrix_card, bg=config.COLOR_CARD_BG)
        grid_outer.pack(fill=tk.BOTH, expand=True)

        # Days to display
        if self.current_tt_day == "ALL":
            active_days = config.DAYS
        else:
            active_days = [self.current_tt_day]

        # Table Grid with 9 Periods and 3 Breaks
        # Mapping:
        # Col 0: Day
        # Col 1: P1 (9:10-9:50)
        # Col 2: P2 (9:50-10:30)
        # Col 3: Break (10:30-10:45)
        # Col 4: P3 (10:45-11:25)
        # Col 5: P4 (11:25-12:05)
        # Col 6: P5 (12:05-12:45)
        # Col 7: Lunch Break (12:45-1:15)
        # Col 8: P6 (1:15-1:55)
        # Col 9: P7 (1:55-2:35)
        # Col 10: Break (2:35-2:45)
        # Col 11: P8 (2:45-3:25)
        # Col 12: P9 (3:25-4:00)
        period_col_map = {1: 1, 2: 2, 3: 4, 4: 5, 5: 6, 6: 8, 7: 9, 8: 11, 9: 12}
        break_cols = {
            3: {"title": "BREAK", "timing": "10:30 - 10:45", "icon": "☕", "bg": "#F8FAFC", "fg": "#64748B"},
            7: {"title": "LUNCH", "timing": "12:45 - 1:15", "icon": "🍱", "bg": "#FFFBEB", "fg": "#D97706"},
            10: {"title": "BREAK", "timing": "2:35 - 2:45", "icon": "☕", "bg": "#F8FAFC", "fg": "#64748B"},
        }

        grid_frame = tk.Frame(grid_outer, bg="#E2E8F0", bd=1, relief=tk.SOLID)
        grid_frame.pack(fill=tk.BOTH, expand=True)

        # Header Row: Day / Period
        header_cell = tk.Frame(grid_frame, bg="#1E4F91", bd=1, relief=tk.SOLID, padx=6, pady=4)
        header_cell.grid(row=0, column=0, sticky="nsew")
        tk.Label(header_cell, text="Day / Period", font=(config.FONT_FAMILY, 9, "bold"), fg="#FFFFFF", bg="#1E4F91").pack(expand=True)
        grid_frame.columnconfigure(0, weight=1, minsize=75)

        # Period Headers
        for p in config.PERIODS:
            c_idx = period_col_map[p]
            grid_frame.columnconfigure(c_idx, weight=2, minsize=96)
            p_cell = tk.Frame(grid_frame, bg="#1E4F91", bd=1, relief=tk.SOLID, padx=2, pady=4)
            p_cell.grid(row=0, column=c_idx, sticky="nsew")

            tk.Label(p_cell, text=f"Period {p}", font=(config.FONT_FAMILY, 9, "bold"), fg="#FFFFFF", bg="#1E4F91").pack()
            timing = self.PERIOD_TIMINGS.get(p, "")
            tk.Label(p_cell, text=timing, font=(config.FONT_FAMILY, 7), fg="#BFDBFE", bg="#1E4F91").pack()

        # Break Headers
        for b_col, b_info in break_cols.items():
            grid_frame.columnconfigure(b_col, weight=0, minsize=42)
            b_hdr = tk.Frame(grid_frame, bg="#173E73", bd=1, relief=tk.SOLID, padx=2, pady=4)
            b_hdr.grid(row=0, column=b_col, sticky="nsew")
            tk.Label(b_hdr, text=b_info["title"], font=(config.FONT_FAMILY, 7, "bold"), fg="#FCD34D" if "LUNCH" in b_info["title"] else "#E0E7FF", bg="#173E73").pack()
            tk.Label(b_hdr, text=b_info["timing"], font=(config.FONT_FAMILY, 6), fg="#BFDBFE", bg="#173E73").pack()

        # Break Columns spanning all active day rows
        for b_col, b_info in break_cols.items():
            b_cell = tk.Frame(grid_frame, bg=b_info["bg"], bd=1, relief=tk.SOLID)
            b_cell.grid(row=1, column=b_col, rowspan=len(active_days), sticky="nsew")
            vert_text = "\n".join(b_info["title"])
            tk.Label(
                b_cell,
                text=f"{b_info['icon']}\n\n{vert_text}",
                font=(config.FONT_FAMILY, 8, "bold"),
                fg=b_info["fg"],
                bg=b_info["bg"],
                justify="center"
            ).pack(expand=True)

        # Day Rows
        for r_idx, day in enumerate(active_days, start=1):
            grid_frame.rowconfigure(r_idx, weight=1, minsize=65)

            day_lbl_cell = tk.Frame(grid_frame, bg="#F8FAFC", bd=1, relief=tk.SOLID, padx=6, pady=4)
            day_lbl_cell.grid(row=r_idx, column=0, sticky="nsew")

            tk.Label(day_lbl_cell, text=day[:3].upper(), font=(config.FONT_FAMILY, 10, "bold"), fg=config.COLOR_TEXT_MAIN, bg="#F8FAFC").pack()
            tk.Label(day_lbl_cell, text=day, font=(config.FONT_FAMILY, 7), fg=config.COLOR_TEXT_MUTED, bg="#F8FAFC").pack()

            for p in config.PERIODS:
                c_idx = period_col_map[p]
                slot_items = slot_map.get((day, p), [])
                self.create_slot_card_cell(grid_frame, r_idx, c_idx, day, p, slot_items)

    def create_slot_card_cell(self, parent, row_idx, col_idx, day, period, slot_items):
        if isinstance(slot_items, dict):
            slot_items = [slot_items] if slot_items else []
        elif not slot_items:
            slot_items = []

        if len(slot_items) == 1:
            cell_data = slot_items[0]
            subj = cell_data.get("subject", "")
            theme = self.SUBJECT_THEMES.get(subj, self.DEFAULT_SUBJECT_THEME)

            card_cell = tk.Frame(
                parent,
                bg=theme["bg"],
                bd=1,
                relief=tk.SOLID,
                highlightbackground=theme["border"],
                highlightthickness=1,
                cursor="hand2"
            )
            card_cell.grid(row=row_idx, column=col_idx, sticky="nsew", padx=1, pady=1)

            # Left accent bar
            accent_bar = tk.Frame(card_cell, bg=theme["fg"], width=3)
            accent_bar.pack(side=tk.LEFT, fill=tk.Y)

            content = tk.Frame(card_cell, bg=theme["bg"], padx=4, pady=3)
            content.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

            # Subject Heading
            lbl_subj = tk.Label(
                content,
                text=subj,
                font=(config.FONT_FAMILY, 8, "bold"),
                fg=theme["fg"],
                bg=theme["bg"],
                anchor=tk.W
            )
            lbl_subj.pack(fill=tk.X)

            # Sub-title: Teacher in Class View OR Class-Div in Teacher View
            if self.current_tt_view == "CLASS":
                t_txt = f"{cell_data.get('teacher_name', '')} • {cell_data.get('teacher_id', '')}"
            else:
                t_txt = f"Class {cell_data.get('class_name', '')}-{cell_data.get('division', '')}"

            lbl_detail = tk.Label(
                content,
                text=t_txt,
                font=(config.FONT_FAMILY, 7),
                fg=config.COLOR_TEXT_MAIN,
                bg=theme["bg"],
                anchor=tk.W
            )
            lbl_detail.pack(fill=tk.X)

            # Room Pill
            room_no = cell_data.get("room_no", "Main Bldg")
            lbl_room = tk.Label(
                content,
                text=f"📍 {room_no}",
                font=(config.FONT_FAMILY, 7),
                fg=config.COLOR_TEXT_MUTED,
                bg=theme["bg"],
                anchor=tk.W
            )
            lbl_room.pack(fill=tk.X)

            # Combined Elective Pill if applicable
            split_note = timetable.get_split_class_notes(cell_data.get("class_name"), cell_data.get("division"), subj)
            if split_note:
                s_low = subj.lower()
                if "english" in s_low:
                    pill_txt = "⚡ Combined English (SCI+COM)"
                elif any(k in s_low for k in ["physical", "pe", "sports", "pt"]):
                    pill_txt = "⚡ Combined PE (SCI+COM)"
                else:
                    pill_txt = "⚡ Combined (+1 CS & COM)"
                lbl_combo = tk.Label(
                    content,
                    text=pill_txt,
                    font=(config.FONT_FAMILY, 6, "bold"),
                    fg="#6D28D9",
                    bg="#EDE9FE",
                    anchor=tk.W,
                    padx=2
                )
                lbl_combo.pack(anchor=tk.W, pady=(1, 0))

            # Click handler to view details, edit, or delete
            slot_id = cell_data.get("timetable_id")
            click_targets = [card_cell, content, lbl_subj, lbl_detail, lbl_room, accent_bar]
            if split_note:
                click_targets.append(lbl_combo)
            for w in click_targets:
                w.bind("<Button-1>", lambda e, sid=slot_id: self.open_slot_details_dialog(sid))

        elif len(slot_items) >= 2:
            # ─────────────────────────────────────────────────────────
            # PARALLEL / COMBINED ELECTIVES & MUSIC CELL
            # ─────────────────────────────────────────────────────────
            has_senior_cs = any(timetable.is_senior_computer_elective(s.get("class_name"), s.get("division"), s.get("subject")) for s in slot_items)
            has_music = any(timetable.is_music_subject(s.get("subject")) for s in slot_items)

            if has_music:
                cell_border = "#EC4899"
                accent_bg = "#DB2777"
                badge_bg = "#FDF2F8"
                badge_fg = "#BE185D"
                badge_title = f"🎵 Combined Music ({len(slot_items)})"
            elif has_senior_cs:
                cell_border = "#7C3AED"
                accent_bg = "#6D28D9"
                badge_bg = "#EDE9FE"
                badge_fg = "#6D28D9"
                badge_title = "⚡ Combined Electives"
            else:
                cell_border = "#3B82F6"
                accent_bg = "#2563EB"
                badge_bg = "#EFF6FF"
                badge_fg = "#1D4ED8"
                badge_title = f"⚡ Electives ({len(slot_items)})"

            card_cell = tk.Frame(
                parent,
                bg="#F8FAFC",
                bd=1,
                relief=tk.SOLID,
                highlightbackground=cell_border,
                highlightthickness=1,
                cursor="hand2"
            )
            card_cell.grid(row=row_idx, column=col_idx, sticky="nsew", padx=1, pady=1)

            # Left accent bar
            accent_bar = tk.Frame(card_cell, bg=accent_bg, width=3)
            accent_bar.pack(side=tk.LEFT, fill=tk.Y)

            content = tk.Frame(card_cell, bg="#F8FAFC", padx=3, pady=2)
            content.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

            # Header badge
            lbl_badge = tk.Label(
                content,
                text=badge_title,
                font=(config.FONT_FAMILY, 6, "bold"),
                fg=badge_fg,
                bg=badge_bg,
                padx=2,
                pady=1
            )
            lbl_badge.pack(anchor=tk.W, pady=(0, 1))

            click_widgets = [card_cell, content, accent_bar, lbl_badge]

            for s_idx, s in enumerate(slot_items[:2]):
                s_subj = s.get("subject", "")
                s_tname = s.get("teacher_name", s.get("teacher_id", ""))
                s_room = s.get("room_no", "")
                s_theme = self.SUBJECT_THEMES.get(s_subj, self.DEFAULT_SUBJECT_THEME)

                s_row = tk.Frame(content, bg="#F8FAFC")
                s_row.pack(fill=tk.X, pady=(1, 0))

                sub_label_txt = f"• {s_subj}"
                if timetable.is_senior_computer_elective(s.get("class_name"), s.get("division"), s_subj):
                    sub_label_txt += " (Lab + COM)"
                elif "bio" in s_subj.lower():
                    sub_label_txt += " (Bio Lab)"
                elif timetable.is_music_subject(s_subj):
                    sub_label_txt = f"• Class {s.get('class_name')}-{s.get('division')} ({s_subj})"

                lbl_s = tk.Label(
                    s_row,
                    text=sub_label_txt,
                    font=(config.FONT_FAMILY, 7, "bold"),
                    fg=s_theme["fg"],
                    bg="#F8FAFC",
                    anchor=tk.W
                )
                lbl_s.pack(fill=tk.X)

                sub_info = f"{s_tname[:12]} • {s_room}"
                lbl_sub_info = tk.Label(
                    s_row,
                    text=sub_info,
                    font=(config.FONT_FAMILY, 6),
                    fg=config.COLOR_TEXT_MUTED,
                    bg="#F8FAFC",
                    anchor=tk.W
                )
                lbl_sub_info.pack(fill=tk.X)

                click_widgets.extend([s_row, lbl_s, lbl_sub_info])

            if len(slot_items) > 2:
                lbl_more = tk.Label(
                    content,
                    text=f"+{len(slot_items) - 2} more...",
                    font=(config.FONT_FAMILY, 6, "italic"),
                    fg="#2563EB",
                    bg="#F8FAFC"
                )
                lbl_more.pack(anchor=tk.W)
                click_widgets.append(lbl_more)

            # Clicking anywhere on the parallel card opens the parallel slots manager dialog
            for w in click_widgets:
                w.bind("<Button-1>", lambda e, d=day, p=period, items=slot_items: self.open_parallel_slots_dialog(d, p, items))

        else:
            # Free slot
            free_cell = tk.Frame(
                parent,
                bg="#FFFFFF",
                bd=1,
                relief=tk.SOLID,
                highlightbackground="#E2E8F0",
                highlightthickness=1,
                cursor="hand2"
            )
            free_cell.grid(row=row_idx, column=col_idx, sticky="nsew", padx=1, pady=1)

            lbl_free = tk.Label(
                free_cell,
                text="- Free -\nClick to Add",
                font=(config.FONT_FAMILY, 7),
                fg="#94A3B8",
                bg="#FFFFFF"
            )
            lbl_free.pack(expand=True)

            # Clicking free slot pre-fills Add Slot dialog for that Day and Period
            for w in (free_cell, lbl_free):
                w.bind("<Button-1>", lambda e, d=day, p=period: self.open_add_slot_dialog(default_day=d, default_period=p))

    def open_parallel_slots_dialog(self, day, period, slot_items):
        """
        Interactive dialog to manage simultaneous parallel elective subjects
        (e.g., Class 11 Science/Commerce with Computer Science and Physical Education in the same period).
        """
        if not slot_items:
            return

        c_name = slot_items[0].get("class_name", "")
        c_div = slot_items[0].get("division", "")
        timing = self.PERIOD_TIMINGS.get(period, "")

        dlg = config.BaseToplevel(self)
        dlg.title(f"Parallel Electives: Class {c_name}-{c_div} • Period {period}")
        dlg.configure(bg=config.COLOR_BG_LIGHT)
        dlg.transient(self)
        dlg.grab_set()

        config.setup_adaptive_window(dlg, base_width=520, base_height=420, min_width=440, min_height=360, allow_resize=True)

        has_music = any(timetable.is_music_subject(s.get("subject")) for s in slot_items)
        dialog_title = f"🎵 Combined Music Session ({len(slot_items)} Classes in Single Room)" if has_music else f"⚡ Parallel Elective Subjects ({len(slot_items)})"

        head = tk.Frame(dlg, bg="#831843" if has_music else "#1E4F91", padx=16, pady=12)
        head.pack(fill=tk.X)

        tk.Label(
            head,
            text=dialog_title,
            font=(config.FONT_FAMILY, 12, "bold"),
            fg="#FFFFFF",
            bg="#831843" if has_music else "#1E4F91"
        ).pack(anchor=tk.W)

        tk.Label(
            head,
            text=f"Class {c_name}-{c_div}   •   {day}   •   Period {period} ({timing})",
            font=(config.FONT_FAMILY, 9),
            fg="#FCE7F3" if has_music else "#BFDBFE",
            bg="#831843" if has_music else "#1E4F91"
        ).pack(anchor=tk.W, pady=(2, 0))

        body = tk.Frame(dlg, bg=config.COLOR_BG_LIGHT, padx=16, pady=12)
        body.pack(fill=tk.BOTH, expand=True)

        info_header = "The following combined classes / subjects run simultaneously in this room during this period:" if has_music else "The following elective subjects run simultaneously during this period:"
        tk.Label(
            body,
            text=info_header,
            font=config.FONT_SMALL,
            fg=config.COLOR_TEXT_MUTED,
            bg=config.COLOR_BG_LIGHT
        ).pack(anchor=tk.W, pady=(0, 8))

        # Container for the slots list
        list_frame = tk.Frame(body, bg=config.COLOR_BG_LIGHT)
        list_frame.pack(fill=tk.BOTH, expand=True)

        for s in slot_items:
            s_id = s.get("timetable_id")
            s_subj = s.get("subject", "")
            s_tname = s.get("teacher_name", s.get("teacher_id", ""))
            s_room = s.get("room_no", "Main Building")
            theme = self.SUBJECT_THEMES.get(s_subj, self.DEFAULT_SUBJECT_THEME)

            card = tk.Frame(list_frame, bg=config.COLOR_CARD_BG, bd=1, relief=tk.SOLID, highlightbackground=config.COLOR_CARD_BORDER, highlightthickness=1, padx=10, pady=8)
            card.pack(fill=tk.X, pady=4)

            # Left color bar
            tk.Frame(card, bg=theme["fg"], width=4).pack(side=tk.LEFT, fill=tk.Y, padx=(0, 8))

            info_col = tk.Frame(card, bg=config.COLOR_CARD_BG)
            info_col.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

            tk.Label(info_col, text=s_subj, font=(config.FONT_FAMILY, 10, "bold"), fg=theme["fg"], bg=config.COLOR_CARD_BG).pack(anchor=tk.W)
            tk.Label(info_col, text=f"Faculty: {s_tname}   •   Location: {s_room}   •   Slot #{s_id}", font=(config.FONT_FAMILY, 8), fg=config.COLOR_TEXT_MUTED, bg=config.COLOR_CARD_BG).pack(anchor=tk.W)

            s_split = timetable.get_split_class_notes(s.get("class_name"), s.get("division"), s_subj)
            if s_split:
                tk.Label(info_col, text=s_split, font=(config.FONT_FAMILY, 7, "bold"), fg="#7C3AED", bg=config.COLOR_CARD_BG, wraplength=340, justify=tk.LEFT).pack(anchor=tk.W, pady=(2, 0))

            btn_col = tk.Frame(card, bg=config.COLOR_CARD_BG)
            btn_col.pack(side=tk.RIGHT)

            def make_del_cmd(sid=s_id, subj_name=s_subj):
                def _do_del():
                    if messagebox.askyesno("Confirm Delete", f"Delete elective slot '{subj_name}' (#{sid})?", parent=dlg):
                        ok, msg = timetable.delete_timetable_entry(sid)
                        if ok:
                            dlg.destroy()
                            self.render_current_tt_view()
                            self.refresh_tt_kpis()
                        else:
                            messagebox.showerror("Error", msg, parent=dlg)
                return _do_del

            def make_edit_cmd(sid=s_id):
                def _do_edit():
                    dlg.destroy()
                    self.open_slot_details_dialog(sid)
                return _do_edit

            Button(
                btn_col, text="✏️ Details", font=(config.FONT_FAMILY, 8),
                bg="#EFF6FF", fg="#1D4ED8", activebackground="#DBEAFE",
                bd=1, relief="solid", highlightbackground="#BFDBFE",
                cursor="hand2", padx=8, pady=3, command=make_edit_cmd(s_id)
            ).pack(side=tk.LEFT, padx=3)

            Button(
                btn_col, text="🗑️ Delete", font=(config.FONT_FAMILY, 8),
                bg="#FEF2F2", fg=config.COLOR_DANGER, activebackground="#FEE2E2",
                bd=1, relief="solid", highlightbackground="#FECACA",
                cursor="hand2", padx=8, pady=3, command=make_del_cmd(s_id, s_subj)
            ).pack(side=tk.LEFT, padx=3)

        # Bottom Buttons
        bottom_bar = tk.Frame(body, bg=config.COLOR_BG_LIGHT)
        bottom_bar.pack(fill=tk.X, pady=(10, 0))

        def add_another_elective():
            dlg.destroy()
            self.open_add_slot_dialog(default_day=day, default_period=period)

        Button(
            bottom_bar, text="➕ Add Another Elective Subject", font=(config.FONT_FAMILY, 9, "bold"),
            bg="#1E4F91", fg="#FFFFFF", activebackground="#1769E0",
            cursor="hand2", padx=12, pady=5, command=add_another_elective
        ).pack(side=tk.LEFT)

        Button(
            bottom_bar, text="Close", font=(config.FONT_FAMILY, 9),
            bg="#F1F5F9", fg=config.COLOR_TEXT_MAIN, activebackground="#E2E8F0",
            bd=1, relief="solid", highlightbackground="#CBD5E1",
            cursor="hand2", padx=10, pady=5, command=dlg.destroy
        ).pack(side=tk.RIGHT)

    # ─────────────────────────────────────────────────────────────
    # Master Table Mode (Data Grid with Search & Bulk Actions)
    # ─────────────────────────────────────────────────────────────
    def render_master_table_view(self):
        table_card = config.create_card_frame(self.tt_view_container, padx=10, pady=10)
        table_card.pack(fill=tk.BOTH, expand=True)

        columns = ("id", "teacher", "day", "period", "class", "subject", "room")
        self.tt_tree = ttk.Treeview(table_card, columns=columns, show="headings", selectmode="browse")

        self.tt_tree.heading("id", text="Slot ID", anchor=tk.W)
        self.tt_tree.heading("teacher", text="Teacher & Staff ID", anchor=tk.W)
        self.tt_tree.heading("day", text="Day", anchor=tk.W)
        self.tt_tree.heading("period", text="Period", anchor=tk.CENTER)
        self.tt_tree.heading("class", text="Class-Division", anchor=tk.W)
        self.tt_tree.heading("subject", text="Subject", anchor=tk.W)
        self.tt_tree.heading("room", text="Room / Lab", anchor=tk.W)

        self.tt_tree.column("id", width=60, anchor=tk.W)
        self.tt_tree.column("teacher", width=200, anchor=tk.W)
        self.tt_tree.column("day", width=100, anchor=tk.W)
        self.tt_tree.column("period", width=70, anchor=tk.CENTER)
        self.tt_tree.column("class", width=100, anchor=tk.W)
        self.tt_tree.column("subject", width=160, anchor=tk.W)
        self.tt_tree.column("room", width=110, anchor=tk.W)

        # Bottom Action Bar
        action_bar_tt = tk.Frame(table_card, bg=config.COLOR_CARD_BG)
        action_bar_tt.pack(side=tk.BOTTOM, fill=tk.X, pady=(10, 0))

        Button(
            action_bar_tt,
            text="🗑️ Delete Selected Slot",
            font=config.FONT_BODY,
            bg="#FEF2F2",
            fg=config.COLOR_DANGER,
            activebackground=config.COLOR_DANGER,
            activeforeground="#FFFFFF",
            bd=1,
            relief="solid",
            highlightbackground="#FECACA",
            highlightthickness=1,
            cursor="hand2",
            padx=10,
            pady=4,
            command=self.delete_tt_entry
        ).pack(side=tk.LEFT)

        Button(
            action_bar_tt,
            text="🗑️ Delete All Timetable Slots",
            font=config.FONT_BODY_BOLD,
            bg="#DC2626",
            fg="#FFFFFF",
            activebackground="#B91C1C",
            activeforeground="#FFFFFF",
            bd=0,
            cursor="hand2",
            padx=12,
            pady=4,
            command=self.delete_all_tt_entries
        ).pack(side=tk.RIGHT)

        scrollbar_y = ttk.Scrollbar(table_card, orient=tk.VERTICAL, command=self.tt_tree.yview)
        scrollbar_x = ttk.Scrollbar(table_card, orient=tk.HORIZONTAL, command=self.tt_tree.xview)
        self.tt_tree.configure(yscrollcommand=scrollbar_y.set, xscrollcommand=scrollbar_x.set)

        scrollbar_y.pack(side=tk.RIGHT, fill=tk.Y)
        scrollbar_x.pack(side=tk.BOTTOM, fill=tk.X)
        self.tt_tree.pack(fill=tk.BOTH, expand=True)

        self.tt_tree.bind("<Double-1>", lambda e: self.on_table_slot_double_click())

        self.load_timetable_tree()

    def on_table_slot_double_click(self):
        sel = self.tt_tree.selection()
        if not sel:
            return
        vals = self.tt_tree.item(sel[0], "values")
        if vals:
            self.open_slot_details_dialog(vals[0])

    def load_timetable_tree(self):
        if not hasattr(self, "tt_tree") or not self.tt_tree.winfo_exists():
            return

        for row in self.tt_tree.get_children():
            self.tt_tree.delete(row)

        search_q = self.ent_tt_search.get().strip() if hasattr(self, "ent_tt_search") else ""
        day_filter = self.current_tt_day

        sql = """
            SELECT t.*, tr.name as teacher_name
            FROM timetable t
            JOIN teachers tr ON t.teacher_id = tr.teacher_id
        """
        conds = []
        params = []

        if search_q:
            conds.append("(t.subject LIKE %s OR tr.name LIKE %s OR t.teacher_id LIKE %s OR t.room_no LIKE %s OR CONCAT(t.class_name, '-', t.division) LIKE %s)")
            params.extend([f"%{search_q}%", f"%{search_q}%", f"%{search_q}%", f"%{search_q}%", f"%{search_q}%"])

        if day_filter != "ALL":
            conds.append("t.day = %s")
            params.append(day_filter)

        if conds:
            sql += f" WHERE {' AND '.join(conds)}"

        sql += " ORDER BY FIELD(t.day, 'Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday'), t.period ASC, CAST(t.class_name AS UNSIGNED) ASC"

        all_tt = database.fetch_all(sql, tuple(params) if params else None) or []

        for slot in all_tt:
            self.tt_tree.insert("", tk.END, values=(
                slot["timetable_id"],
                f"{slot['teacher_id']} - {slot['teacher_name']}",
                slot["day"],
                slot["period"],
                f"{slot['class_name']}-{slot['division']}",
                slot["subject"],
                slot["room_no"]
            ))

    # ─────────────────────────────────────────────────────────────
    # Modal Actions: Add Slot, View Details, Edit, Delete
    # ─────────────────────────────────────────────────────────────
    def open_add_slot_dialog(self, default_day=None, default_period=None):
        dlg = config.BaseToplevel(self)
        dlg.title("Add Timetable Slot")
        dlg.configure(bg=config.COLOR_BG_LIGHT)
        dlg.transient(self)
        dlg.grab_set()

        config.setup_adaptive_window(dlg, base_width=460, base_height=520, min_width=400, min_height=460, allow_resize=True)

        head = tk.Frame(dlg, bg="#1E4F91", padx=16, pady=12)
        head.pack(fill=tk.X)
        tk.Label(head, text="➕ Add Scheduled Timetable Slot", font=(config.FONT_FAMILY, 12, "bold"), fg="#FFFFFF", bg="#1E4F91").pack(anchor=tk.W)

        body = tk.Frame(dlg, bg=config.COLOR_BG_LIGHT, padx=24, pady=12)
        body.pack(fill=tk.BOTH, expand=True)

        # 1. Teacher Selector
        tk.Label(body, text="Teacher:", font=config.FONT_BODY_BOLD, fg=config.COLOR_TEXT_MAIN, bg=config.COLOR_BG_LIGHT).pack(anchor=tk.W, pady=(2, 1))
        cmb_teacher = ttk.Combobox(body, values=self.teacher_options, font=config.FONT_BODY, state="readonly")
        if self.current_tt_view == "TEACHER" and hasattr(self, "selected_tt_teacher") and self.selected_tt_teacher:
            cmb_teacher.set(self.selected_tt_teacher)
        elif self.teacher_options:
            cmb_teacher.set(self.teacher_options[0])
        cmb_teacher.pack(fill=tk.X, pady=(0, 6))

        # 2. Day & Period
        row_dp = tk.Frame(body, bg=config.COLOR_BG_LIGHT)
        row_dp.pack(fill=tk.X, pady=(0, 6))

        tk.Label(row_dp, text="Day:", font=config.FONT_BODY_BOLD, fg=config.COLOR_TEXT_MAIN, bg=config.COLOR_BG_LIGHT).grid(row=0, column=0, sticky="w")
        cmb_day = ttk.Combobox(row_dp, values=config.DAYS, font=config.FONT_BODY, width=12, state="readonly")
        cmb_day.set(default_day or (self.current_tt_day if self.current_tt_day != "ALL" else "Monday"))
        cmb_day.grid(row=1, column=0, padx=(0, 10), sticky="w")

        tk.Label(row_dp, text="Period:", font=config.FONT_BODY_BOLD, fg=config.COLOR_TEXT_MAIN, bg=config.COLOR_BG_LIGHT).grid(row=0, column=1, sticky="w")
        cmb_period = ttk.Combobox(row_dp, values=config.PERIODS, font=config.FONT_BODY, width=12, state="readonly")
        cmb_period.set(str(default_period or 1))
        cmb_period.grid(row=1, column=1, sticky="w")

        # 3. Class & Division
        row_cd = tk.Frame(body, bg=config.COLOR_BG_LIGHT)
        row_cd.pack(fill=tk.X, pady=(0, 6))

        tk.Label(row_cd, text="Class:", font=config.FONT_BODY_BOLD, fg=config.COLOR_TEXT_MAIN, bg=config.COLOR_BG_LIGHT).grid(row=0, column=0, sticky="w")
        cmb_class = ttk.Combobox(row_cd, values=config.CLASSES, font=config.FONT_BODY, width=12, state="readonly")
        default_cls = "10"
        default_d = "A"
        if self.current_tt_view == "CLASS" and hasattr(self, "selected_tt_class_div"):
            parts = self.selected_tt_class_div.replace("Class ", "").split(" - ")
            if len(parts) >= 2:
                default_cls, default_d = parts[0], parts[1]
        cmb_class.set(default_cls)
        cmb_class.grid(row=1, column=0, padx=(0, 10), sticky="w")

        tk.Label(row_cd, text="Division / Section:", font=config.FONT_BODY_BOLD, fg=config.COLOR_TEXT_MAIN, bg=config.COLOR_BG_LIGHT).grid(row=0, column=1, sticky="w")
        cmb_div = ttk.Combobox(row_cd, values=config.DIVISIONS, font=config.FONT_BODY, width=12, state="readonly")
        cmb_div.set(default_d)
        cmb_div.grid(row=1, column=1, sticky="w")

        # 4. Subject
        tk.Label(body, text="Subject:", font=config.FONT_BODY_BOLD, fg=config.COLOR_TEXT_MAIN, bg=config.COLOR_BG_LIGHT).pack(anchor=tk.W, pady=(2, 1))
        cmb_subj = ttk.Combobox(body, values=config.SUBJECTS, font=config.FONT_BODY)
        cmb_subj.set(config.SUBJECTS[0] if config.SUBJECTS else "Maths")
        cmb_subj.pack(fill=tk.X, pady=(0, 6))

        # 5. Room / Location Input Field
        tk.Label(body, text="Room / Location:", font=config.FONT_BODY_BOLD, fg=config.COLOR_TEXT_MAIN, bg=config.COLOR_BG_LIGHT).pack(anchor=tk.W, pady=(2, 1))
        
        common_locations = [
            "Music Room", "Computer Lab", "Bio Lab", "Physics Lab", "Chemistry Lab",
            "Ground", "Auditorium", "Library", "Main Building"
        ]
        ent_room = ttk.Combobox(body, values=common_locations, font=config.FONT_BODY)
        default_room_init = timetable.get_canonical_homeroom(default_cls, default_d) or "Room 101"
        ent_room.set(default_room_init)
        ent_room.pack(fill=tk.X, pady=(0, 6))

        # Parallel elective / combined session helper banner
        lbl_parallel_hint = tk.Label(body, text="", font=(config.FONT_FAMILY, 7, "bold"), fg="#1D4ED8", bg=config.COLOR_BG_LIGHT, wraplength=400, justify=tk.LEFT)
        lbl_parallel_hint.pack(fill=tk.X, pady=(0, 4))

        def check_parallel_slot_notice(*_):
            try:
                c_val = cmb_class.get()
                d_val = cmb_div.get()
                day_val = cmb_day.get()
                p_val = int(cmb_period.get())
                existing_p = database.fetch_all("""
                    SELECT t.*, tr.name as teacher_name 
                    FROM timetable t 
                    JOIN teachers tr ON t.teacher_id = tr.teacher_id 
                    WHERE t.class_name = %s AND t.division = %s AND t.day = %s AND t.period = %s
                """, (c_val, d_val, day_val, p_val))
                s_val = cmb_subj.get().strip()
                t_val = cmb_teacher.get().strip()
                tid = t_val.split(" - ")[0] if t_val else None

                # Check if this teacher already has another class in this period (e.g. Music combined session)
                existing_teacher_slots = []
                if tid:
                    existing_teacher_slots = database.fetch_all("""
                        SELECT * FROM timetable
                        WHERE teacher_id = %s AND day = %s AND period = %s
                    """, (tid, day_val, p_val)) or []

                if timetable.is_music_subject(s_val) and existing_teacher_slots:
                    classes_str = ", ".join([f"Class {x['class_name']}-{x['division']}" for x in existing_teacher_slots])
                    lbl_parallel_hint.config(
                        text=f"🎵 Combined Music Session: Teacher is already teaching {classes_str} in Period {p_val}. Multiple classes are allowed in the same room!"
                    )
                    # Suggest using the same room as the companion class
                    comp_room = existing_teacher_slots[0].get("room_no")
                    if comp_room:
                        ent_room.set(comp_room)
                elif existing_p:
                    exist_subjs = ", ".join([f"{x['subject']} ({x['teacher_name']})" for x in existing_p])
                    if timetable.is_music_subject(s_val):
                        lbl_parallel_hint.config(
                            text=f"🎵 Combined Music Session: Class {c_val}-{d_val} will join {exist_subjs} in Period {p_val} in a single room."
                        )
                        ent_room.set("Music Room")
                    else:
                        lbl_parallel_hint.config(
                            text=f"⚡ Parallel Elective: Class {c_val}-{d_val} already has {exist_subjs} in Period {p_val}. Assign a distinct room (e.g. Lab, Ground, Room {c_val}02)."
                        )
                        # Pre-fill alternative room if default is colliding
                        curr_rm = ent_room.get().strip()
                        if any(x.get("room_no", "").lower() == curr_rm.lower() for x in existing_p):
                            ent_room.set(f"Room {c_val}02")
                else:
                    lbl_parallel_hint.config(text="")
                    # Intelligent subject-based room suggestion if room is unset or default homeroom
                    if timetable.is_music_subject(s_val):
                        ent_room.set("Music Room")
                    elif any(k in s_val.lower() for k in ["physical education", "pe", "sports", "pt"]):
                        ent_room.set("Ground")
                    elif any(k in s_val.lower() for k in ["computer", "it", "ip"]):
                        ent_room.set("Computer Lab")
                    elif not ent_room.get().strip() or ent_room.get().strip() in common_locations:
                        ent_room.set(timetable.get_canonical_homeroom(c_val, d_val) or "Room 101")
            except Exception:
                pass

        for cb in (cmb_class, cmb_div, cmb_day, cmb_period, cmb_subj, cmb_teacher):
            cb.bind("<<ComboboxSelected>>", check_parallel_slot_notice)
        check_parallel_slot_notice()

        def save_slot():
            t_sel = cmb_teacher.get()
            if not t_sel:
                messagebox.showwarning("Validation Error", "Please select a teacher.", parent=dlg)
                return
            tid = t_sel.split(" - ")[0]
            d = cmb_day.get()
            p = int(cmb_period.get())
            c = cmb_class.get()
            div = cmb_div.get()
            s = cmb_subj.get().strip()
            rm = ent_room.get().strip() or "Main Building"

            success, msg = timetable.add_timetable_entry(tid, d, p, c, div, s, rm)
            if success:
                messagebox.showinfo("Success", msg, parent=self)
                dlg.destroy()
                self.render_current_tt_view()
                self.refresh_tt_kpis()
            else:
                messagebox.showerror("Conflict / Error", msg, parent=dlg)

        btn_row = tk.Frame(body, bg=config.COLOR_BG_LIGHT)
        btn_row.pack(fill=tk.X, pady=(6, 0))

        Button(
            btn_row, text="Add Slot", font=config.FONT_BODY_BOLD,
            bg="#1E4F91", fg="#FFFFFF", activebackground="#1769E0", activeforeground="#FFFFFF",
            bd=0, cursor="hand2", padx=14, pady=5, command=save_slot
        ).pack(side=tk.RIGHT, padx=(6, 0))

        Button(
            btn_row, text="Cancel", font=config.FONT_BODY,
            bg="#F1F5F9", fg=config.COLOR_TEXT_MAIN, activebackground="#E2E8F0",
            bd=1, relief="solid", highlightbackground="#CBD5E1", highlightthickness=1,
            cursor="hand2", padx=10, pady=5, command=dlg.destroy
        ).pack(side=tk.RIGHT)

    def open_slot_details_dialog(self, slot_id):
        slot = database.fetch_one("""
            SELECT t.*, tr.name as teacher_name
            FROM timetable t
            JOIN teachers tr ON t.teacher_id = tr.teacher_id
            WHERE t.timetable_id = %s
        """, (slot_id,))
        if not slot:
            return

        # Fetch all companion classes taught by this teacher in this (day, period)
        companion_slots = database.fetch_all("""
            SELECT t.*, tr.name as teacher_name
            FROM timetable t
            JOIN teachers tr ON t.teacher_id = tr.teacher_id
            WHERE t.teacher_id = %s AND t.day = %s AND t.period = %s
            ORDER BY t.class_name ASC, t.division ASC
        """, (slot["teacher_id"], slot["day"], slot["period"])) or [slot]

        is_music = timetable.is_music_subject(slot["subject"])
        is_senior = timetable.is_senior_combined_subject(slot["class_name"], slot["division"], slot["subject"])
        is_multi_class_eligible = is_music or is_senior

        dlg = config.BaseToplevel(self)
        dlg.title(f"Timetable Slot Details — {slot['subject']}")
        dlg.configure(bg=config.COLOR_BG_LIGHT)
        dlg.transient(self)
        dlg.grab_set()

        base_h = 580 if is_multi_class_eligible else 420
        config.setup_adaptive_window(dlg, base_width=520, base_height=base_h, min_width=440, min_height=380, allow_resize=True)

        theme = self.SUBJECT_THEMES.get(slot["subject"], self.DEFAULT_SUBJECT_THEME)

        head = tk.Frame(dlg, bg=theme["bg"], bd=1, relief=tk.SOLID, padx=16, pady=12)
        head.pack(fill=tk.X)

        title_prefix = "🎵 Combined Music Session" if (is_music and len(companion_slots) > 1) else slot["subject"]
        tk.Label(head, text=title_prefix, font=(config.FONT_FAMILY, 14, "bold"), fg=theme["fg"], bg=theme["bg"]).pack(anchor=tk.W)
        tk.Label(head, text=f"{slot['day']} • Period {slot['period']} ({self.PERIOD_TIMINGS.get(slot['period'], '')}) • {slot['teacher_name']} ({slot['teacher_id']})", font=(config.FONT_FAMILY, 9), fg=config.COLOR_TEXT_MUTED, bg=theme["bg"]).pack(anchor=tk.W)

        body = tk.Frame(dlg, bg=config.COLOR_BG_LIGHT, padx=20, pady=12)
        body.pack(fill=tk.BOTH, expand=True)

        # 1. Info Card
        info_card = tk.Frame(body, bg=config.COLOR_CARD_BG, bd=1, relief=tk.SOLID, highlightbackground=config.COLOR_CARD_BORDER, highlightthickness=1, padx=12, pady=6)
        info_card.pack(fill=tk.X, pady=(0, 6))

        r_t = tk.Frame(info_card, bg=config.COLOR_CARD_BG)
        r_t.pack(fill=tk.X, pady=2)
        tk.Label(r_t, text="Assigned Teacher:", font=config.FONT_BODY_BOLD, fg=config.COLOR_TEXT_MUTED, bg=config.COLOR_CARD_BG, width=16, anchor=tk.W).pack(side=tk.LEFT)
        tk.Label(r_t, text=f"{slot['teacher_name']} ({slot['teacher_id']})", font=config.FONT_BODY_BOLD, fg=config.COLOR_TEXT_MAIN, bg=config.COLOR_CARD_BG).pack(side=tk.LEFT)

        r_r = tk.Frame(info_card, bg=config.COLOR_CARD_BG)
        r_r.pack(fill=tk.X, pady=2)
        tk.Label(r_r, text="Room / Location:", font=config.FONT_BODY_BOLD, fg=config.COLOR_TEXT_MUTED, bg=config.COLOR_CARD_BG, width=16, anchor=tk.W).pack(side=tk.LEFT)
        tk.Label(r_r, text=slot["room_no"] or "Main Building", font=config.FONT_BODY_BOLD, fg="#1D4ED8", bg=config.COLOR_CARD_BG).pack(side=tk.LEFT)

        # 2. Attending Classes List
        att_card = tk.Frame(body, bg=config.COLOR_CARD_BG, bd=1, relief=tk.SOLID, highlightbackground=config.COLOR_CARD_BORDER, highlightthickness=1, padx=12, pady=6)
        att_card.pack(fill=tk.X, pady=(0, 6))

        tk.Label(
            att_card,
            text=f"📚 Classes Attending this Session ({len(companion_slots)}):",
            font=config.FONT_BODY_BOLD,
            fg=config.COLOR_TEXT_MAIN,
            bg=config.COLOR_CARD_BG
        ).pack(anchor=tk.W, pady=(0, 4))

        classes_container = tk.Frame(att_card, bg=config.COLOR_CARD_BG)
        classes_container.pack(fill=tk.X)

        for cs in companion_slots:
            c_row = tk.Frame(classes_container, bg="#F8FAFC", bd=1, relief=tk.SOLID, highlightbackground="#E2E8F0", highlightthickness=1, padx=8, pady=3)
            c_row.pack(fill=tk.X, pady=2)

            tk.Label(
                c_row,
                text=f"Class {cs['class_name']}-{cs['division']}",
                font=config.FONT_BODY_BOLD,
                fg="#0F172A",
                bg="#F8FAFC"
            ).pack(side=tk.LEFT)

            tk.Label(
                c_row,
                text=f"•  Location: {cs['room_no']}  •  Slot #{cs['timetable_id']}",
                font=config.FONT_SMALL,
                fg=config.COLOR_TEXT_MUTED,
                bg="#F8FAFC"
            ).pack(side=tk.LEFT, padx=(8, 0))

            def make_remove_cmd(target_sid=cs["timetable_id"], c_label=f"{cs['class_name']}-{cs['division']}"):
                def _do_remove():
                    if messagebox.askyesno("Confirm Removal", f"Remove Class {c_label} from this session?", parent=dlg):
                        ok, msg = timetable.delete_timetable_entry(target_sid)
                        if ok:
                            dlg.destroy()
                            self.render_current_tt_view()
                            self.refresh_tt_kpis()
                            rem = [x for x in companion_slots if x["timetable_id"] != target_sid]
                            if rem:
                                self.open_slot_details_dialog(rem[0]["timetable_id"])
                        else:
                            messagebox.showerror("Error", msg, parent=dlg)
                return _do_remove

            Button(
                c_row,
                text="❌ Remove",
                font=(config.FONT_FAMILY, 7),
                bg="#FEF2F2",
                fg=config.COLOR_DANGER,
                activebackground="#FEE2E2",
                bd=1,
                relief="solid",
                highlightbackground="#FECACA",
                highlightthickness=1,
                cursor="hand2",
                padx=6,
                pady=1,
                command=make_remove_cmd()
            ).pack(side=tk.RIGHT)

        # 3. Inline Form: Combine Another Class to this Session (for Music & combined classes)
        if is_multi_class_eligible:
            add_card = tk.Frame(body, bg="#FDF2F8" if is_music else "#EFF6FF", bd=1, relief=tk.SOLID, highlightbackground="#FBCFE8" if is_music else "#BFDBFE", highlightthickness=1, padx=12, pady=8)
            add_card.pack(fill=tk.X, pady=(0, 6))

            tk.Label(
                add_card,
                text="➕ Combine Another Class into this Room / Session:",
                font=(config.FONT_FAMILY, 9, "bold"),
                fg="#9D174D" if is_music else "#1D4ED8",
                bg="#FDF2F8" if is_music else "#EFF6FF"
            ).pack(anchor=tk.W, pady=(0, 6))

            form_row = tk.Frame(add_card, bg="#FDF2F8" if is_music else "#EFF6FF")
            form_row.pack(fill=tk.X)

            tk.Label(form_row, text="Class:", font=(config.FONT_FAMILY, 8, "bold"), bg="#FDF2F8" if is_music else "#EFF6FF").pack(side=tk.LEFT, padx=(0, 4))
            cmb_add_c = ttk.Combobox(form_row, values=config.CLASSES, font=config.FONT_SMALL, width=4, state="readonly")
            cmb_add_c.set(str(slot["class_name"]))
            cmb_add_c.pack(side=tk.LEFT, padx=(0, 8))

            tk.Label(form_row, text="Div:", font=(config.FONT_FAMILY, 8, "bold"), bg="#FDF2F8" if is_music else "#EFF6FF").pack(side=tk.LEFT, padx=(0, 4))
            cmb_add_div = ttk.Combobox(form_row, values=config.DIVISIONS, font=config.FONT_SMALL, width=5, state="readonly")
            used_divs = [x["division"].upper() for x in companion_slots if str(x["class_name"]) == str(slot["class_name"])]
            next_div = next((d for d in config.DIVISIONS if d not in used_divs), "B")
            cmb_add_div.set(next_div)
            cmb_add_div.pack(side=tk.LEFT, padx=(0, 8))

            tk.Label(form_row, text="Room:", font=(config.FONT_FAMILY, 8, "bold"), bg="#FDF2F8" if is_music else "#EFF6FF").pack(side=tk.LEFT, padx=(0, 4))
            ent_add_rm = ttk.Combobox(form_row, values=["Music Room", "Ground", "Computer Lab", "Auditorium", "Main Building"], font=config.FONT_SMALL, width=10)
            ent_add_rm.set(slot.get("room_no") or "Music Room")
            ent_add_rm.pack(side=tk.LEFT, padx=(0, 10))

            def do_combine_class():
                new_c = cmb_add_c.get().strip()
                new_div = cmb_add_div.get().strip()
                new_rm = ent_add_rm.get().strip() or (slot.get("room_no") or "Music Room")

                ok, msg = timetable.add_timetable_entry(
                    slot["teacher_id"], slot["day"], slot["period"],
                    new_c, new_div, slot["subject"], new_rm
                )
                if ok:
                    messagebox.showinfo("Class Added", f"Class {new_c}-{new_div} has been combined with this {slot['subject']} session in room '{new_rm}'!", parent=dlg)
                    dlg.destroy()
                    self.render_current_tt_view()
                    self.refresh_tt_kpis()
                    self.open_slot_details_dialog(slot_id)
                else:
                    messagebox.showerror("Cannot Add Class", msg, parent=dlg)

            Button(
                form_row,
                text="➕ Add to Session",
                font=(config.FONT_FAMILY, 8, "bold"),
                bg="#DB2777" if is_music else "#2563EB",
                fg="#FFFFFF",
                bd=0,
                cursor="hand2",
                padx=10,
                pady=3,
                command=do_combine_class
            ).pack(side=tk.RIGHT)

        # 4. Instructions Note
        split_note = timetable.get_split_class_notes(slot["class_name"], slot["division"], slot["subject"])
        if split_note:
            note_box = tk.Frame(body, bg="#F5F3FF", bd=1, relief=tk.SOLID, highlightbackground="#DDD6FE", highlightthickness=1, padx=10, pady=6)
            note_box.pack(fill=tk.X, pady=(2, 6))
            tk.Label(note_box, text="⚡ Student Movement & Elective Instructions:", font=(config.FONT_FAMILY, 8, "bold"), fg="#6D28D9", bg="#F5F3FF").pack(anchor=tk.W)
            tk.Label(note_box, text=split_note, font=(config.FONT_FAMILY, 8), fg="#4C1D95", bg="#F5F3FF", wraplength=440, justify=tk.LEFT).pack(anchor=tk.W, pady=(2, 0))

        btn_row = tk.Frame(body, bg=config.COLOR_BG_LIGHT)
        btn_row.pack(fill=tk.X, pady=(10, 0))

        def delete_all_slots_in_session():
            plural = "classes" if len(companion_slots) > 1 else "slot"
            if messagebox.askyesno("Confirm Delete", f"Delete all {len(companion_slots)} {plural} in this {slot['subject']} session?", parent=dlg):
                for cs in companion_slots:
                    timetable.delete_timetable_entry(cs["timetable_id"])
                messagebox.showinfo("Deleted", "Session removed.", parent=self)
                dlg.destroy()
                self.render_current_tt_view()
                self.refresh_tt_kpis()

        def edit_slot():
            dlg.destroy()
            self.open_edit_slot_dialog(slot_id)

        Button(
            btn_row, text="✏️ Edit Location / Slot", font=config.FONT_BODY_BOLD,
            bg="#EFF6FF", fg="#1D4ED8", activebackground="#DBEAFE", activeforeground="#1E40AF",
            bd=1, relief="solid", highlightbackground="#BFDBFE", highlightthickness=1,
            cursor="hand2", padx=10, pady=4, command=edit_slot
        ).pack(side=tk.LEFT, padx=(0, 6))

        Button(
            btn_row, text="🗑️ Delete Session", font=config.FONT_BODY,
            bg="#FEF2F2", fg=config.COLOR_DANGER, activebackground=config.COLOR_DANGER, activeforeground="#FFFFFF",
            bd=1, relief="solid", highlightbackground="#FECACA", highlightthickness=1,
            cursor="hand2", padx=10, pady=4, command=delete_all_slots_in_session
        ).pack(side=tk.LEFT)

        Button(
            btn_row, text="Close", font=config.FONT_BODY,
            bg="#F1F5F9", fg=config.COLOR_TEXT_MAIN, activebackground="#E2E8F0",
            bd=1, relief="solid", highlightbackground="#CBD5E1", highlightthickness=1,
            cursor="hand2", padx=12, pady=4, command=dlg.destroy
        ).pack(side=tk.RIGHT)

    def open_edit_slot_dialog(self, slot_id):
        """Dialog to edit an existing timetable slot and update its room/location."""
        slot = database.fetch_one("""
            SELECT t.*, tr.name as teacher_name
            FROM timetable t
            JOIN teachers tr ON t.teacher_id = tr.teacher_id
            WHERE t.timetable_id = %s
        """, (slot_id,))
        if not slot:
            return

        dlg = config.BaseToplevel(self)
        dlg.title(f"Edit Timetable Slot #{slot_id}")
        dlg.configure(bg=config.COLOR_BG_LIGHT)
        dlg.transient(self)
        dlg.grab_set()

        config.setup_adaptive_window(dlg, base_width=480, base_height=540, min_width=420, min_height=480, allow_resize=True)

        head = tk.Frame(dlg, bg="#1E4F91", padx=16, pady=12)
        head.pack(fill=tk.X)
        tk.Label(head, text=f"✏️ Edit Timetable Slot #{slot_id} & Location", font=(config.FONT_FAMILY, 12, "bold"), fg="#FFFFFF", bg="#1E4F91").pack(anchor=tk.W)

        body = tk.Frame(dlg, bg=config.COLOR_BG_LIGHT, padx=24, pady=12)
        body.pack(fill=tk.BOTH, expand=True)

        # 1. Teacher Selector
        tk.Label(body, text="Teacher:", font=config.FONT_BODY_BOLD, fg=config.COLOR_TEXT_MAIN, bg=config.COLOR_BG_LIGHT).pack(anchor=tk.W, pady=(2, 1))
        cmb_teacher = ttk.Combobox(body, values=self.teacher_options, font=config.FONT_BODY, state="readonly")
        curr_t_opt = next((opt for opt in self.teacher_options if opt.startswith(slot["teacher_id"])), f"{slot['teacher_id']} - {slot['teacher_name']}")
        cmb_teacher.set(curr_t_opt)
        cmb_teacher.pack(fill=tk.X, pady=(0, 6))

        # 2. Day & Period
        row_dp = tk.Frame(body, bg=config.COLOR_BG_LIGHT)
        row_dp.pack(fill=tk.X, pady=(0, 6))

        tk.Label(row_dp, text="Day:", font=config.FONT_BODY_BOLD, fg=config.COLOR_TEXT_MAIN, bg=config.COLOR_BG_LIGHT).grid(row=0, column=0, sticky="w")
        cmb_day = ttk.Combobox(row_dp, values=config.DAYS, font=config.FONT_BODY, width=12, state="readonly")
        cmb_day.set(slot["day"])
        cmb_day.grid(row=1, column=0, padx=(0, 10), sticky="w")

        tk.Label(row_dp, text="Period:", font=config.FONT_BODY_BOLD, fg=config.COLOR_TEXT_MAIN, bg=config.COLOR_BG_LIGHT).grid(row=0, column=1, sticky="w")
        cmb_period = ttk.Combobox(row_dp, values=config.PERIODS, font=config.FONT_BODY, width=12, state="readonly")
        cmb_period.set(str(slot["period"]))
        cmb_period.grid(row=1, column=1, sticky="w")

        # 3. Class & Division
        row_cd = tk.Frame(body, bg=config.COLOR_BG_LIGHT)
        row_cd.pack(fill=tk.X, pady=(0, 6))

        tk.Label(row_cd, text="Class:", font=config.FONT_BODY_BOLD, fg=config.COLOR_TEXT_MAIN, bg=config.COLOR_BG_LIGHT).grid(row=0, column=0, sticky="w")
        cmb_class = ttk.Combobox(row_cd, values=config.CLASSES, font=config.FONT_BODY, width=12, state="readonly")
        cmb_class.set(str(slot["class_name"]))
        cmb_class.grid(row=1, column=0, padx=(0, 10), sticky="w")

        tk.Label(row_cd, text="Division / Section:", font=config.FONT_BODY_BOLD, fg=config.COLOR_TEXT_MAIN, bg=config.COLOR_BG_LIGHT).grid(row=0, column=1, sticky="w")
        cmb_div = ttk.Combobox(row_cd, values=config.DIVISIONS, font=config.FONT_BODY, width=12, state="readonly")
        cmb_div.set(str(slot["division"]))
        cmb_div.grid(row=1, column=1, sticky="w")

        # 4. Subject
        tk.Label(body, text="Subject:", font=config.FONT_BODY_BOLD, fg=config.COLOR_TEXT_MAIN, bg=config.COLOR_BG_LIGHT).pack(anchor=tk.W, pady=(2, 1))
        cmb_subj = ttk.Combobox(body, values=config.SUBJECTS, font=config.FONT_BODY)
        cmb_subj.set(slot["subject"])
        cmb_subj.pack(fill=tk.X, pady=(0, 6))

        # 5. Room / Location
        tk.Label(body, text="Room / Location:", font=config.FONT_BODY_BOLD, fg=config.COLOR_TEXT_MAIN, bg=config.COLOR_BG_LIGHT).pack(anchor=tk.W, pady=(2, 1))
        common_locations = [
            "Music Room", "Computer Lab", "Bio Lab", "Physics Lab", "Chemistry Lab",
            "Ground", "Auditorium", "Library", "Main Building"
        ]
        ent_room = ttk.Combobox(body, values=common_locations, font=config.FONT_BODY)
        ent_room.set(slot.get("room_no") or "Main Building")
        ent_room.pack(fill=tk.X, pady=(0, 6))

        def save_changes():
            t_sel = cmb_teacher.get()
            if not t_sel:
                messagebox.showwarning("Validation Error", "Please select a teacher.", parent=dlg)
                return
            tid = t_sel.split(" - ")[0]
            d = cmb_day.get()
            p = int(cmb_period.get())
            c = cmb_class.get()
            div = cmb_div.get()
            s = cmb_subj.get().strip()
            rm = ent_room.get().strip() or "Main Building"

            success, msg = timetable.update_timetable_entry(slot_id, tid, d, p, c, div, s, rm)
            if success:
                messagebox.showinfo("Success", "Timetable slot updated successfully.", parent=self)
                dlg.destroy()
                self.render_current_tt_view()
                self.refresh_tt_kpis()
            else:
                messagebox.showerror("Conflict / Error", msg, parent=dlg)

        btn_row = tk.Frame(body, bg=config.COLOR_BG_LIGHT)
        btn_row.pack(fill=tk.X, pady=(10, 0))

        Button(
            btn_row, text="💾 Save Changes", font=config.FONT_BODY_BOLD,
            bg="#1E4F91", fg="#FFFFFF", activebackground="#1769E0", activeforeground="#FFFFFF",
            bd=0, cursor="hand2", padx=14, pady=5, command=save_changes
        ).pack(side=tk.RIGHT, padx=(6, 0))

        Button(
            btn_row, text="Cancel", font=config.FONT_BODY,
            bg="#F1F5F9", fg=config.COLOR_TEXT_MAIN, activebackground="#E2E8F0",
            bd=1, relief="solid", highlightbackground="#CBD5E1", highlightthickness=1,
            cursor="hand2", padx=10, pady=5, command=dlg.destroy
        ).pack(side=tk.RIGHT)

    def delete_tt_entry(self):
        sel = self.tt_tree.selection()
        if not sel:
            messagebox.showwarning("Selection Error", "Please select a timetable slot to delete.", parent=self)
            return
        tt_id = self.tt_tree.item(sel[0], "values")[0]
        if messagebox.askyesno("Confirm Delete", f"Are you sure you want to delete timetable slot #{tt_id}?", parent=self):
            success, msg = timetable.delete_timetable_entry(tt_id)
            if success:
                messagebox.showinfo("Success", msg, parent=self)
                self.load_timetable_tree()
                self.refresh_tt_kpis()
            else:
                messagebox.showerror("Error", msg, parent=self)

    def delete_all_tt_entries(self):
        total_in_school_row = database.fetch_one("SELECT COUNT(*) as cnt FROM timetable")
        total_in_school = total_in_school_row.get("cnt", 0) if isinstance(total_in_school_row, dict) else 0

        if total_in_school == 0:
            messagebox.showinfo("Notice", "The timetable is already empty. No entries to delete.", parent=self)
            return

        msg = (
            f"⚠️ WARNING: DELETE ENTIRE SCHOOL TIMETABLE\n\n"
            f"You are about to delete ALL {total_in_school} timetable slots across the ENTIRE school!\n\n"
            f"This action CANNOT be undone.\n\n"
            f"Are you sure you want to permanently delete all timetable entries?"
        )
        if not messagebox.askyesno("⚠️ Delete Entire Timetable", msg, parent=self):
            return

        if not messagebox.askyesno("Final Confirmation", "Please confirm once more: Are you absolutely sure?", parent=self):
            return

        success, res_msg, deleted = timetable.delete_all_timetable_entries(None, None)
        if success:
            messagebox.showinfo("Timetable Cleared", f"Successfully deleted {deleted} timetable slot(s).", parent=self)
            self.render_current_tt_view()
            self.refresh_tt_kpis()
        else:
            messagebox.showerror("Error", res_msg, parent=self)

    def open_asc_grid_dialog(self):
        """
        Interactive Full Weekly Grid Digitization Dialog matching aSc Timetables printout format.
        Allows entering an entire teacher's weekly timetable at once in a visual 5x9 grid.
        """
        dlg = tk.Toplevel(self)
        dlg.title("aSc Timetables Paper Grid Entry - Full Week Digitization")
        dlg.configure(bg=config.COLOR_BG_LIGHT)
        dlg.transient(self)
        dlg.grab_set()

        config.setup_adaptive_window(dlg, base_width=1120, base_height=680, min_width=880, min_height=520, allow_resize=True)

        # Header Frame
        hdr_frame = tk.Frame(dlg, bg=config.COLOR_PRIMARY, padx=15, pady=10)
        hdr_frame.pack(fill=tk.X)

        lbl_hdr = tk.Label(
            hdr_frame,
            text="⚡ aSc Paper Timetable Quick Grid Entry",
            font=config.FONT_HEADER,
            fg="white",
            bg=config.COLOR_PRIMARY
        )
        lbl_hdr.pack(side=tk.LEFT)

        lbl_hint = tk.Label(
            hdr_frame,
            text="💡 Class → Subject → Room per slot. Subject defaults to teacher's primary. Blank = Free.",
            font=config.FONT_SMALL,
            fg=config.COLOR_SIDEBAR_TEXT,
            bg=config.COLOR_PRIMARY
        )
        lbl_hint.pack(side=tk.RIGHT)

        # Teacher & Subject Controls Card
        ctrl_card = tk.Frame(dlg, bg=config.COLOR_CARD_BG, bd=1, relief=tk.SOLID, highlightbackground=config.COLOR_CARD_BORDER, highlightthickness=1, padx=15, pady=10)
        ctrl_card.pack(fill=tk.X, padx=15, pady=10)

        lbl_t = tk.Label(ctrl_card, text="Teacher:", font=config.FONT_BODY_BOLD, bg=config.COLOR_CARD_BG)
        lbl_t.grid(row=0, column=0, padx=(0, 5), sticky="w")

        teachers = database.fetch_all("SELECT teacher_id, name, subject FROM teachers ORDER BY teacher_id ASC")
        t_values = [f"{t['teacher_id']} - {t['name']} ({t['subject']})" for t in teachers]
        cmb_teacher = ttk.Combobox(ctrl_card, values=t_values, font=config.FONT_BODY, state="readonly", width=30)
        cmb_teacher.grid(row=0, column=1, padx=(0, 15), sticky="w")

        lbl_subj = tk.Label(ctrl_card, text="Primary Subject:", font=config.FONT_BODY_BOLD, bg=config.COLOR_CARD_BG)
        lbl_subj.grid(row=0, column=2, padx=(0, 5), sticky="w")
        cmb_subj = ttk.Combobox(ctrl_card, values=config.SUBJECTS, font=config.FONT_BODY, width=15)
        cmb_subj.grid(row=0, column=3, padx=(0, 10), sticky="w")

        lbl_rm = tk.Label(ctrl_card, text="Fallback Room:", font=config.FONT_BODY_BOLD, bg=config.COLOR_CARD_BG)
        lbl_rm.grid(row=0, column=4, padx=(0, 5), sticky="w")
        ent_rm = PlaceholderEntry(ctrl_card, placeholder="e.g. Room 101", font=config.FONT_BODY, width=12)
        ent_rm.insert(0, "Room 101")
        ent_rm.grid(row=0, column=5, padx=(0, 15), sticky="w")

        class_room_map = timetable.get_class_default_rooms()

        # Bottom Action Bar (Pinned to BOTTOM first so buttons are ALWAYS visible on screen)
        act_bar = tk.Frame(dlg, bg=config.COLOR_BG_LIGHT)
        act_bar.pack(side=tk.BOTTOM, fill=tk.X, padx=15, pady=(4, 10))

        # Scrollable Grid Container
        grid_container = tk.Frame(dlg, bg=config.COLOR_CARD_BG, bd=1, relief=tk.SOLID, highlightbackground=config.COLOR_CARD_BORDER, highlightthickness=1, padx=10, pady=10)
        grid_container.pack(side=tk.TOP, fill=tk.BOTH, expand=True, padx=15, pady=(0, 6))

        # Grid definitions matching paper sheet
        headers = [
            ("Day", 6), ("P1\n9:10-9:50", 8), ("P2\n9:50-10:30", 8),
            ("☕\nBreak", 4),
            ("P3\n10:45-11:25", 8), ("P4\n11:25-12:05", 8), ("P5\n12:05-12:45", 8),
            ("🍱\nLunch", 5),
            ("P6\n1:15-1:55", 8), ("P7\n1:55-2:35", 8),
            ("☕\nBreak", 4),
            ("P8\n2:45-3:25", 8), ("P9\n3:25-4:00", 8)
        ]

        for col_idx, (h_text, width) in enumerate(headers):
            is_break = "Break" in h_text or "Lunch" in h_text
            bg_col = "#E2E8F0" if not is_break else "#CBD5E1"
            fg_col = config.COLOR_TEXT_MAIN if not is_break else "#475569"
            lbl = tk.Label(
                grid_container,
                text=h_text,
                font=config.FONT_SMALL,
                bg=bg_col,
                fg=fg_col,
                relief=tk.RIDGE,
                bd=1,
                padx=2,
                pady=4
            )
            lbl.grid(row=0, column=col_idx, sticky="nsew", padx=1, pady=1)

        days_list = config.DAYS
        day_short = {"Monday": "Mo", "Tuesday": "Tu", "Wednesday": "We", "Thursday": "Th", "Friday": "Fr", "Saturday": "Sa"}
        period_col_map = {1: 1, 2: 2, 3: 4, 4: 5, 5: 6, 6: 8, 7: 9, 8: 11, 9: 12}
        break_cols = {3: "Break", 7: "Lunch Break", 10: "Break"}

        grid_entries = {}

        for row_idx, day_name in enumerate(days_list, start=1):
            # Day label
            lbl_day = tk.Label(
                grid_container,
                text=f"{day_short[day_name]}\n({day_name[:3]})",
                font=config.FONT_BODY_BOLD,
                bg="#F1F5F9",
                fg=config.COLOR_PRIMARY,
                relief=tk.RIDGE,
                bd=1,
                width=7
            )
            lbl_day.grid(row=row_idx, column=0, sticky="nsew", padx=1, pady=2)

            # Breaks
            for b_col in break_cols:
                lbl_b = tk.Label(grid_container, text="", bg="#F8FAFC", relief=tk.SUNKEN, bd=1, width=3)
                lbl_b.grid(row=row_idx, column=b_col, sticky="nsew", padx=1, pady=2)

            # Periods 1 to 9 (each cell: Class on top, Subject in middle, Room on bottom)
            for p in config.PERIODS:
                col_idx = period_col_map[p]

                cell_frame = tk.Frame(
                    grid_container,
                    bg="white",
                    relief="solid",
                    bd=1,
                    highlightbackground="#CBD5E1",
                    highlightthickness=1
                )
                cell_frame.grid(row=row_idx, column=col_idx, sticky="nsew", padx=2, pady=2)

                ent_c = tk.Entry(
                    cell_frame,
                    font=(config.FONT_FAMILY, 10, "bold"),
                    justify="center",
                    bg="white",
                    fg=config.COLOR_TEXT_MAIN,
                    relief="flat",
                    bd=0,
                    highlightthickness=0,
                    width=6
                )
                ent_c.pack(fill=tk.X, padx=1, pady=(2, 0))

                cmb_s = ttk.Combobox(
                    cell_frame,
                    values=config.SUBJECTS,
                    font=(config.FONT_FAMILY, 7),
                    justify="center",
                    width=5,
                    state="readonly"
                )
                cmb_s.pack(fill=tk.X, padx=1, pady=(0, 0))

                ent_r = PlaceholderEntry(
                    cell_frame,
                    placeholder="Room",
                    font=(config.FONT_FAMILY, 8),
                    justify="center",
                    bg="#F8FAFC",
                    fg=config.COLOR_TEXT_MUTED,
                    relief="flat",
                    bd=0,
                    highlightthickness=0,
                    width=6
                )
                ent_r.pack(fill=tk.X, padx=1, pady=(0, 2))

                def make_focus_out(ec=ent_c, er=ent_r, cs=cmb_s):
                    def on_class_focus_out(event=None):
                        raw_c = ec.get().strip()
                        if not raw_c:
                            return
                        primary_subj = cmb_subj.get().strip() or "General"
                        cname, div, parsed_subj, parsed_room = timetable.parse_class_subject_room(
                            raw_c, default_subject=primary_subj, default_room=""
                        )
                        if cname and div:
                            ec.delete(0, tk.END)
                            ec.insert(0, f"{cname}{div}")
                            # Auto-fill subject if parsed or use primary
                            if parsed_subj and parsed_subj != primary_subj:
                                cs.set(parsed_subj)
                            elif not cs.get():
                                cs.set(primary_subj)
                            # Auto-fill room
                            cur_r = er.get().strip()
                            if parsed_room:
                                er.delete(0, tk.END)
                                er.insert(0, parsed_room)
                            elif not cur_r:
                                class_key = f"{cname}-{div}".upper()
                                suggested_rm = class_room_map.get(class_key) or timetable.get_canonical_homeroom(cname, div)
                                if suggested_rm:
                                    er.delete(0, tk.END)
                                    er.insert(0, suggested_rm)
                    return on_class_focus_out

                ent_c.bind("<FocusOut>", make_focus_out(ent_c, ent_r, cmb_s))

                grid_entries[(day_name, p)] = {"class": ent_c, "subject": cmb_s, "room": ent_r, "frame": cell_frame}

        for c in range(len(headers)):
            grid_container.columnconfigure(c, weight=1 if c not in break_cols and c != 0 else 0)
        for r in range(len(days_list) + 1):
            grid_container.rowconfigure(r, weight=1)

        def load_teacher_into_grid(tid):
            primary_subj = cmb_subj.get().strip() or "General"
            for slot in grid_entries.values():
                slot["class"].delete(0, tk.END)
                slot["room"].delete(0, tk.END)
                slot["subject"].set("")
            slots_map = timetable.get_teacher_weekly_grid(tid)
            for (d, p), info in slots_map.items():
                if (d, p) in grid_entries:
                    slot = grid_entries[(d, p)]
                    slot["class"].insert(0, info.get("display", ""))
                    room_val = info.get("room_no") or ""
                    if room_val:
                        slot["room"].delete(0, tk.END)
                        slot["room"].insert(0, room_val)
                    subj_val = info.get("subject") or primary_subj
                    slot["subject"].set(subj_val)

        def on_teacher_selected(event=None):
            t_sel = cmb_teacher.get()
            if not t_sel:
                return
            tid = t_sel.split(" - ")[0]
            teacher_rec = database.fetch_one("SELECT * FROM teachers WHERE teacher_id = %s", (tid,))
            if teacher_rec:
                cmb_subj.set(teacher_rec.get("subject") or "General")
                load_teacher_into_grid(tid)

        cmb_teacher.bind("<<ComboboxSelected>>", on_teacher_selected)

        btn_load = Button(
            ctrl_card,
            text="🔄 Load Existing",
            font=config.FONT_SMALL,
            bg=config.COLOR_SECONDARY,
            fg="white",
            bd=0,
            command=lambda: load_teacher_into_grid(cmb_teacher.get().split(" - ")[0]) if cmb_teacher.get() else None
        )
        btn_load.grid(row=0, column=6, padx=5, sticky="w")

        def save_grid():
            t_sel = cmb_teacher.get()
            if not t_sel:
                messagebox.showwarning("Validation Error", "Please select a teacher first.", parent=dlg)
                return
            tid = t_sel.split(" - ")[0]
            subj = cmb_subj.get().strip() or "General"
            fallback_rm = ent_rm.get().strip() or "Room 101"

            data = {}
            for (d, p), slot in grid_entries.items():
                c_val = slot["class"].get().strip()
                r_val = slot["room"].get().strip()
                s_val = slot["subject"].get().strip()
                if c_val:
                    data[(d, p)] = {
                        "class": c_val,
                        "room": r_val or fallback_rm,
                        "subject": s_val or subj
                    }

            if not data:
                messagebox.showwarning("Empty Grid", "No classes entered in the grid. Please enter at least one slot.", parent=dlg)
                return

            existing_count = len(timetable.get_teacher_weekly_grid(tid))
            clear_first = False
            if existing_count > 0:
                if messagebox.askyesno(
                    "Overwrite Existing?",
                    f"Teacher {tid} already has {existing_count} timetable slot(s).\n\n"
                    f"Do you want to clear their old schedule and replace it with this new grid?\n\n"
                    f"• Click 'Yes' to overwrite completely with this new grid.\n"
                    f"• Click 'No' to merge/update only the slots entered.",
                    parent=dlg
                ):
                    clear_first = True

            success, msg, added, errors = timetable.save_teacher_weekly_grid(
                teacher_id=tid,
                grid_data=data,
                default_subject=subj,
                default_room=fallback_rm,
                clear_existing=clear_first
            )

            if success:
                err_text = ""
                if errors:
                    err_text = "\n\n⚠️ Conflicts / warnings on some slots:\n" + "\n".join(errors[:5])
                messagebox.showinfo("Weekly Timetable Saved", f"✔ Successfully saved {added} timetable slot(s) for {t_sel}!\n{err_text}", parent=dlg)
                self.load_timetable_tree()
                dlg.destroy()
            else:
                messagebox.showerror("Error Saving Timetable", msg, parent=dlg)

        btn_save = Button(
            act_bar,
            text="💾 SAVE FULL WEEKLY TIMETABLE",
            font=config.FONT_BODY_BOLD,
            bg=config.COLOR_ACCENT,
            fg="white",
            bd=0,
            cursor="hand2",
            padx=15,
            command=save_grid
        )
        btn_save.pack(side=tk.LEFT, padx=(0, 10), ipady=7)

        def auto_fill_rooms():
            nonlocal class_room_map
            class_room_map = timetable.get_class_default_rooms()
            fallback = ent_rm.get().strip() or "Room 101"
            primary_subj = cmb_subj.get().strip() or "General"
            filled = 0
            for (d, p), slot in grid_entries.items():
                c_val = slot["class"].get().strip()
                if c_val:
                    cname, div, parsed_subj, _ = timetable.parse_class_subject_room(c_val, default_subject=primary_subj, default_room="")
                    if not cname:
                        cname, div = timetable.parse_class_division(c_val)
                    if cname and div:
                        class_key = f"{cname}-{div}".upper()
                        suggested = class_room_map.get(class_key) or timetable.get_canonical_homeroom(cname, div) or fallback
                        slot["room"].delete(0, tk.END)
                        slot["room"].insert(0, suggested)
                        if not slot["subject"].get().strip():
                            slot["subject"].set(primary_subj)
                        filled += 1
            messagebox.showinfo("Rooms Auto-Filled", f"Updated rooms for {filled} class slot(s) using accurate homeroom records.", parent=dlg)

        def open_quick_paste_popup():
            p_dlg = tk.Toplevel(dlg)
            p_dlg.title("Quick Paste Timetable (Text or Excel / CSV)")
            p_dlg.geometry("580x440")
            p_dlg.configure(bg=config.COLOR_BG_LIGHT)
            p_dlg.transient(dlg)
            p_dlg.grab_set()

            lbl_p_info = tk.Label(
                p_dlg,
                text="Paste weekly schedule with custom rooms (Text, TSV, or Excel):",
                font=config.FONT_BODY_BOLD,
                bg=config.COLOR_BG_LIGHT,
                fg=config.COLOR_PRIMARY
            )
            lbl_p_info.pack(anchor=tk.W, padx=15, pady=(15, 5))

            example_txt = (
                "Supported formats:\n"
                "• With subject + room:  Mo: 2=IIC/GK/2c, 3=IIC/VE/2c, 4=IA/Science/1a\n"
                "• With room only:       Mo: 2=IIC/2c, 3=IIC/2c, 6=IB/Computer Lab\n"
                "• Simple class codes:   Mo: 2=IIC, 3=IIC (subject + room auto-fill)\n"
                "• Excel / TSV:          directly paste table rows from spreadsheets."
            )
            lbl_p_eg = tk.Label(p_dlg, text=example_txt, font=config.FONT_SMALL, fg=config.COLOR_TEXT_MUTED, bg=config.COLOR_BG_LIGHT, justify=tk.LEFT)
            lbl_p_eg.pack(anchor=tk.W, padx=15, pady=(0, 8))

            txt_box = tk.Text(p_dlg, font=("Courier New", 10), height=10, relief="solid", bd=1)
            txt_box.pack(fill=tk.BOTH, expand=True, padx=15, pady=(0, 10))

            def apply_pasted():
                from import_asc_timetable import parse_text_timetable
                p_text = txt_box.get("1.0", tk.END).strip()
                if not p_text:
                    p_dlg.destroy()
                    return
                parsed = parse_text_timetable(p_text)
                if not parsed:
                    messagebox.showwarning("Parse Notice", "Could not detect any day/period assignments in the pasted text.", parent=p_dlg)
                    return
                applied = 0
                primary_subj = cmb_subj.get().strip() or "General"
                for (d, p), val in parsed.items():
                    if (d, p) in grid_entries:
                        slot = grid_entries[(d, p)]
                        slot["class"].delete(0, tk.END)
                        slot["room"].delete(0, tk.END)
                        slot["subject"].set("")

                        cname, div, parsed_subj, parsed_room = timetable.parse_class_subject_room(
                            val, default_subject=primary_subj, default_room=""
                        )
                        if cname and div:
                            slot["class"].insert(0, f"{cname}{div}")
                            slot["subject"].set(parsed_subj or primary_subj)
                            if parsed_room:
                                slot["room"].insert(0, parsed_room)
                            else:
                                class_key = f"{cname}-{div}".upper()
                                rm_sug = class_room_map.get(class_key) or timetable.get_canonical_homeroom(cname, div) or ent_rm.get().strip()
                                if rm_sug:
                                    slot["room"].insert(0, rm_sug)
                        else:
                            slot["class"].insert(0, val)
                        applied += 1
                messagebox.showinfo("Applied", f"Loaded {applied} slot(s) into the weekly grid!", parent=p_dlg)
                p_dlg.destroy()

            btn_apply = Button(p_dlg, text="✔ Populate Grid", font=config.FONT_BODY_BOLD, bg=config.COLOR_SECONDARY, fg="white", bd=0, command=apply_pasted)
            btn_apply.pack(pady=(0, 15), ipady=5, ipadx=10)

        btn_paste = Button(
            act_bar,
            text="📋 Quick Paste Text / Excel",
            font=config.FONT_BODY_BOLD,
            bg=config.COLOR_PRIMARY,
            fg="white",
            bd=0,
            cursor="hand2",
            padx=12,
            command=open_quick_paste_popup
        )
        btn_paste.pack(side=tk.LEFT, padx=5, ipady=7)

        btn_autofill = Button(
            act_bar,
            text="🏢 Auto-Fill Class Rooms",
            font=config.FONT_BODY,
            bg=config.COLOR_SECONDARY,
            fg="white",
            bd=0,
            cursor="hand2",
            padx=10,
            command=auto_fill_rooms
        )
        btn_autofill.pack(side=tk.LEFT, padx=5, ipady=7)

        def clear_grid():
            for slot in grid_entries.values():
                slot["class"].delete(0, tk.END)
                slot["room"].delete(0, tk.END)
                slot["subject"].set("")

        btn_clear = Button(
            act_bar,
            text="🧹 Clear Grid",
            font=config.FONT_BODY,
            bg="#CBD5E1",
            fg=config.COLOR_TEXT_MAIN,
            bd=0,
            padx=10,
            command=clear_grid
        )
        btn_clear.pack(side=tk.LEFT, padx=5, ipady=7)

        btn_close = Button(
            act_bar,
            text="Close",
            font=config.FONT_BODY,
            bg="#E2E8F0",
            fg=config.COLOR_TEXT_MAIN,
            bd=0,
            padx=10,
            command=dlg.destroy
        )
        btn_close.pack(side=tk.RIGHT, ipady=7)

    # =========================================================================
    # 3. LEAVE MANAGEMENT MODULE
    # =========================================================================
    def show_leave_tab(self):
        self.highlight_nav("LEAVE")
        self.clear_content()

        lbl_title = tk.Label(self.content_frame, text="📝 Leave Management & Affected Duty Tracking", font=config.FONT_TITLE, fg=config.COLOR_TEXT_MAIN, bg=config.COLOR_BG_LIGHT)
        lbl_title.pack(anchor=tk.W, pady=(0, 2))
        lbl_sub = tk.Label(self.content_frame, text="Record planned or medical staff leaves to automatically trigger substitution pipelines", font=config.FONT_SMALL, fg=config.COLOR_TEXT_MUTED, bg=config.COLOR_BG_LIGHT)
        lbl_sub.pack(anchor=tk.W, pady=(0, 10))

        # Top KPI Metric Cards
        kpi_row = tk.Frame(self.content_frame, bg=config.COLOR_BG_LIGHT)
        kpi_row.pack(fill=tk.X, pady=(0, 10))

        today_str = datetime.date.today().strftime("%Y-%m-%d")
        all_l = leave.get_all_leaves()
        today_l = [l for l in all_l if str(l.get("leave_date")) == today_str]

        k1, _ = config.create_stat_card(kpi_row, "TOTAL LEAVES", str(len(all_l)), "📝")
        k1.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 6))

        k2, _ = config.create_stat_card(kpi_row, "ABSENT TODAY", str(len(today_l)), "🛑", accent_color="#EF4444")
        k2.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=3)

        k3, _ = config.create_stat_card(kpi_row, "DUTY STATUS", "Automated", "⚡", accent_color="#10B981")
        k3.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(6, 0))

        paned = tk.PanedWindow(self.content_frame, bg=config.COLOR_BG_LIGHT, bd=0, sashwidth=5)
        paned.pack(fill=tk.BOTH, expand=True)

        form_frame = tk.Frame(paned, bg=config.COLOR_CARD_BG, bd=1, relief=tk.SOLID, highlightbackground=config.COLOR_CARD_BORDER, highlightthickness=1, padx=15, pady=15)
        paned.add(form_frame, width=340)

        lbl_head = tk.Label(form_frame, text="Record Staff Leave", font=config.FONT_HEADER, fg=config.COLOR_PRIMARY, bg=config.COLOR_CARD_BG)
        lbl_head.pack(anchor=tk.W, pady=(0, 15))

        lbl_t = tk.Label(form_frame, text="Teacher:", font=config.FONT_BODY_BOLD, bg=config.COLOR_CARD_BG)
        lbl_t.pack(anchor=tk.W, pady=(4, 0))

        teachers = database.fetch_all("SELECT teacher_id, name, subject FROM teachers WHERE status='ACTIVE' ORDER BY teacher_id ASC")
        t_values = [f"{t['teacher_id']} - {t['name']}" for t in teachers]
        self.cmb_leave_teacher = ttk.Combobox(form_frame, values=t_values, font=config.FONT_BODY, state="readonly")
        self.cmb_leave_teacher.pack(fill=tk.X, pady=(0, 10))

        lbl_d = tk.Label(form_frame, text="Leave Date:", font=config.FONT_BODY_BOLD, bg=config.COLOR_CARD_BG)
        lbl_d.pack(anchor=tk.W, pady=(4, 0))
        self.ent_leave_date = DatePickerEntry(form_frame, font=config.FONT_BODY)
        self.ent_leave_date.insert(0, datetime.date.today().strftime("%Y-%m-%d"))
        self.ent_leave_date.pack(fill=tk.X, pady=(0, 10))

        lbl_lt = tk.Label(form_frame, text="Leave Type:", font=config.FONT_BODY_BOLD, bg=config.COLOR_CARD_BG)
        lbl_lt.pack(anchor=tk.W, pady=(4, 0))
        self.cmb_leave_type = ttk.Combobox(form_frame, values=config.LEAVE_TYPES, font=config.FONT_BODY, state="readonly")
        self.cmb_leave_type.set(config.LEAVE_TYPES[0])
        self.cmb_leave_type.pack(fill=tk.X, pady=(0, 10))

        # Half Day Toggle Row
        half_day_row = tk.Frame(form_frame, bg=config.COLOR_CARD_BG)
        half_day_row.pack(fill=tk.X, pady=(0, 2))
        self.var_half_day = tk.BooleanVar(value=False)

        def on_half_day_toggle(*_):
            if self.var_half_day.get():
                session_row.pack(fill=tk.X, pady=(0, 10))
            else:
                session_row.pack_forget()

        chk_half = tk.Checkbutton(
            half_day_row,
            text="Half Day Leave?",
            variable=self.var_half_day,
            font=config.FONT_BODY_BOLD,
            bg=config.COLOR_CARD_BG,
            fg=config.COLOR_TEXT_MAIN,
            activebackground=config.COLOR_CARD_BG,
            selectcolor=config.COLOR_CARD_BG,
            command=on_half_day_toggle,
            cursor="hand2"
        )
        chk_half.pack(side=tk.LEFT)

        # Session selector row (hidden by default)
        session_row = tk.Frame(form_frame, bg=config.COLOR_CARD_BG)
        lbl_sess = tk.Label(session_row, text="Half Day Session:", font=config.FONT_BODY_BOLD, bg=config.COLOR_CARD_BG)
        lbl_sess.pack(anchor=tk.W, pady=(0, 2))
        self.cmb_half_session = ttk.Combobox(session_row, values=config.HALF_DAY_SESSIONS, font=config.FONT_BODY, state="readonly")
        self.cmb_half_session.set(config.HALF_DAY_SESSIONS[0])
        self.cmb_half_session.pack(fill=tk.X)

        lbl_r = tk.Label(form_frame, text="Reason:", font=config.FONT_BODY_BOLD, bg=config.COLOR_CARD_BG)
        lbl_r.pack(anchor=tk.W, pady=(10, 0))
        self.ent_leave_reason = PlaceholderEntry(form_frame, placeholder="e.g. Personal Leave, Medical...", font=config.FONT_BODY)
        self.ent_leave_reason.insert(0, "Personal Leave")
        self.ent_leave_reason.pack(fill=tk.X, pady=(0, 15))

        btn_mark = Button(
            form_frame,
            text="➕ Record Staff Leave",
            font=config.FONT_BODY_BOLD,
            bg=config.COLOR_SECONDARY,
            fg="white",
            activebackground="#1D4ED8",
            bd=0,
            cursor="hand2",
            command=self.process_mark_leave
        )
        btn_mark.pack(fill=tk.X, ipady=6)


        right_frame = tk.Frame(paned, bg=config.COLOR_CARD_BG, bd=1, relief=tk.SOLID, highlightbackground=config.COLOR_CARD_BORDER, highlightthickness=1, padx=10, pady=10)
        paned.add(right_frame)

        lbl_log_head = tk.Label(right_frame, text="Leave History & Scheduled Absences", font=config.FONT_HEADER, fg=config.COLOR_PRIMARY, bg=config.COLOR_CARD_BG)
        lbl_log_head.pack(anchor=tk.W, pady=(0, 10))

        columns = ("id", "teacher", "date", "type", "reason", "status")
        self.leave_tree = ttk.Treeview(right_frame, columns=columns, show="headings", selectmode="browse")

        self.leave_tree.heading("id", text="ID")
        self.leave_tree.heading("teacher", text="Teacher")
        self.leave_tree.heading("date", text="Date")
        self.leave_tree.heading("type", text="Type")
        self.leave_tree.heading("reason", text="Reason")
        self.leave_tree.heading("status", text="Status")

        self.leave_tree.column("id", width=40)
        self.leave_tree.column("teacher", width=150)
        self.leave_tree.column("date", width=100)
        self.leave_tree.column("type", width=110)
        self.leave_tree.column("reason", width=150)
        self.leave_tree.column("status", width=90)

        # Status Tag Pill for Approved Absences
        self.leave_tree.tag_configure("approved_pill", foreground="#059669")

        # Leave Action Bar (Pinned to BOTTOM first with secondary red outline style)
        action_bar = tk.Frame(right_frame, bg=config.COLOR_CARD_BG)
        action_bar.pack(side=tk.BOTTOM, fill=tk.X, pady=(8, 0))

        btn_undo_leave = Button(
            action_bar,
            text="↩️ Undo / Cancel Selected Leave",
            font=config.FONT_BODY_BOLD,
            bg="#FEF2F2",
            fg=config.COLOR_DANGER,
            activebackground=config.COLOR_DANGER,
            activeforeground="#FFFFFF",
            bd=1,
            relief="solid",
            highlightbackground="#FECACA",
            highlightthickness=1,
            cursor="hand2",
            command=self.process_undo_leave
        )
        btn_undo_leave.pack(side=tk.LEFT, ipady=6, padx=(0, 10))

        lbl_undo_hint = tk.Label(
            action_bar,
            text="💡 Select a leave above and click to undo. Also revokes any substitutions created for it.",
            font=config.FONT_SMALL,
            fg=config.COLOR_TEXT_MUTED,
            bg=config.COLOR_CARD_BG
        )
        lbl_undo_hint.pack(side=tk.LEFT, pady=5)

        scrollbar_y = ttk.Scrollbar(right_frame, orient=tk.VERTICAL, command=self.leave_tree.yview)
        scrollbar_x = ttk.Scrollbar(right_frame, orient=tk.HORIZONTAL, command=self.leave_tree.xview)
        self.leave_tree.configure(yscrollcommand=scrollbar_y.set, xscrollcommand=scrollbar_x.set)
        scrollbar_y.pack(side=tk.RIGHT, fill=tk.Y)
        scrollbar_x.pack(side=tk.BOTTOM, fill=tk.X)
        self.leave_tree.pack(fill=tk.BOTH, expand=True)

        self.leave_tree.bind("<Double-1>", lambda e: self.process_undo_leave())
        self.leave_tree.bind("<Delete>", lambda e: self.process_undo_leave())
        self.leave_tree.bind("<BackSpace>", lambda e: self.process_undo_leave())

        self.load_leave_tree()

    def process_mark_leave(self):
        t_sel = self.cmb_leave_teacher.get()
        if not t_sel:
            messagebox.showwarning("Input Error", "Please select a teacher.", parent=self)
            return
        tid = t_sel.split(" - ")[0]
        ldate = self.ent_leave_date.get().strip()
        ltype = self.cmb_leave_type.get()
        reason = self.ent_leave_reason.get().strip() or "On Leave"

        # Resolve half-day session (None = full day)
        half_day_session = None
        if self.var_half_day.get():
            sess_val = self.cmb_half_session.get()
            if not sess_val:
                messagebox.showwarning("Input Error", "Please select a half day session (Morning or Afternoon).", parent=self)
                return
            # Extract "Morning" or "Afternoon" from display string e.g. "Morning (Periods 1–4)"
            half_day_session = sess_val.split(" ")[0]

        success, msg, affected = leave.mark_teacher_leave(tid, ldate, ltype, reason, half_day_session)
        if success:
            session_label = f" ({half_day_session} Half Day)" if half_day_session else " (Full Day)"
            messagebox.showinfo(
                "Leave Marked",
                f"Leave marked successfully for {t_sel}{session_label}.\n\n"
                f"Affected classes ({len(affected)}) can be viewed and allocated in the '⚡ Auto Substitution' panel.\n\n"
                f"💡 Note: If marked by mistake, you can select it from Leave History and click '↩ Undo / Cancel Selected Leave'.",
                parent=self
            )
            self.load_leave_tree()
        else:
            messagebox.showerror("Error", msg, parent=self)


    def process_undo_leave(self):
        sel = self.leave_tree.selection()
        if not sel:
            messagebox.showwarning("Selection Required", "Please select a leave record from the table to undo.", parent=self)
            return

        item = self.leave_tree.item(sel[0])
        vals = item["values"]
        if not vals:
            return

        leave_id = vals[0]
        leave_info = leave.get_leave_by_id(leave_id)
        if not leave_info:
            messagebox.showerror("Error", "Selected leave record could not be found in the database.", parent=self)
            return

        t_name = leave_info["teacher_name"]
        t_id = leave_info["teacher_id"]
        l_date = str(leave_info["leave_date"])
        l_type = leave_info["leave_type"]

        # Check for associated substitutions
        subs = leave.get_associated_substitutions(t_id, l_date)
        if subs:
            sub_lines = "\n".join([f"  • Period {s['period']} (Class {s['class_name']}-{s['division']}): Substituted by {s['substitute_teacher_name']}" for s in subs])
            confirm_msg = (
                f"Undo / Cancel Leave for:\n"
                f"Teacher: {t_name} ({t_id})\n"
                f"Date: {l_date} | Type: {l_type}\n\n"
                f"⚠️ NOTICE: The following {len(subs)} substitution(s) were already arranged for this absence and will also be CANCELLED so those teachers are freed:\n\n"
                f"{sub_lines}\n\n"
                f"Do you want to proceed and undo this leave?"
            )
        else:
            confirm_msg = (
                f"Are you sure you want to undo / cancel leave for:\n\n"
                f"Teacher: {t_name} ({t_id})\n"
                f"Date: {l_date}\n"
                f"Type: {l_type} ({leave_info.get('reason', '')})?"
            )

        if messagebox.askyesno("Undo Leave Confirmation", confirm_msg, parent=self):
            success, msg = leave.cancel_leave(leave_id, cancel_associated_substitutions=True)
            if success:
                messagebox.showinfo("Leave Undone", f"Leave for {t_name} ({l_date}) has been cancelled.\n\n{msg}", parent=self)
                self.load_leave_tree()
            else:
                messagebox.showerror("Error", msg, parent=self)

    def load_leave_tree(self):
        for row in self.leave_tree.get_children():
            self.leave_tree.delete(row)

        all_leaves = leave.get_all_leaves()
        for l in all_leaves:
            st = l["status"]
            disp_st = "● APPROVED" if st == "APPROVED" else f"● {st}"
            reason_raw = l["reason"] or ""
            # Detect half-day indicator stored in reason field and append badge to type column
            disp_type = l["leave_type"]
            if reason_raw.startswith("[Morning Half Day]"):
                disp_type += "  ½ AM"
            elif reason_raw.startswith("[Afternoon Half Day]"):
                disp_type += "  ½ PM"
            self.leave_tree.insert("", tk.END, values=(
                l["leave_id"],
                f"{l['teacher_id']} - {l['teacher_name']}",
                str(l["leave_date"]),
                disp_type,
                reason_raw,
                disp_st
            ), tags=("approved_pill",))


    # =========================================================================
    # 4. AUTOMATIC SUBSTITUTION SYSTEM MODULE (1-CLICK ALLOCATION ENGINE)
    # =========================================================================
    def show_substitution_tab(self):
        self.highlight_nav("SUBSTITUTION")
        self.clear_content()

        # 1. Header Title & Subtitle Area
        header_box = tk.Frame(self.content_frame, bg=config.COLOR_BG_LIGHT)
        header_box.pack(fill=tk.X, pady=(0, 10))

        lbl_title = tk.Label(
            header_box,
            text="⚡ Intelligent Non-Overlapping Substitution Allocation",
            font=(config.FONT_FAMILY, 15, "bold"),
            fg="#0F172A",
            bg=config.COLOR_BG_LIGHT
        )
        lbl_title.pack(anchor=tk.W)

        lbl_sub_head = tk.Label(
            header_box,
            text="CBSE Policy Compliance  •  Dynamic Workload Balancing  •  Autonomous Collision-Free Allocation",
            font=(config.FONT_FAMILY, 9),
            fg="#64748B",
            bg=config.COLOR_BG_LIGHT
        )
        lbl_sub_head.pack(anchor=tk.W, pady=(2, 0))

        # 2. Cohesive Top Filter & Action Toolbar (Pure White Panel with 1px border)
        top_toolbar = tk.Frame(
            self.content_frame,
            bg="#FFFFFF",
            bd=1,
            relief=tk.SOLID,
            highlightbackground="#E2E8F0",
            highlightthickness=1,
            padx=14,
            pady=10
        )
        top_toolbar.pack(fill=tk.X, pady=(0, 10))

        # Left filter group
        lbl_d = tk.Label(
            top_toolbar,
            text="Date:",
            font=(config.FONT_FAMILY, 9, "bold"),
            fg="#475569",
            bg="#FFFFFF"
        )
        lbl_d.pack(side=tk.LEFT, padx=(0, 4))

        self.ent_sub_date = DatePickerEntry(
            top_toolbar,
            font=config.FONT_BODY,
            width=12,
            on_date_change=lambda d: self.load_affected_periods_for_sub()
        )
        self.ent_sub_date.insert(0, datetime.date.today().strftime("%Y-%m-%d"))
        self.ent_sub_date.pack(side=tk.LEFT, padx=(0, 12))

        # Vertical Divider
        sep1 = tk.Frame(top_toolbar, bg="#E2E8F0", width=1, height=24)
        sep1.pack(side=tk.LEFT, padx=6)

        lbl_at = tk.Label(
            top_toolbar,
            text="Absent Staff:",
            font=(config.FONT_FAMILY, 9, "bold"),
            fg="#475569",
            bg="#FFFFFF"
        )
        lbl_at.pack(side=tk.LEFT, padx=(8, 4))

        teachers = database.fetch_all("SELECT teacher_id, name, subject FROM teachers ORDER BY teacher_id ASC")
        t_values = ["All Absent Teachers"] + [f"{t['teacher_id']} - {t['name']}" for t in teachers]
        self.cmb_sub_absent_teacher = ttk.Combobox(
            top_toolbar,
            values=t_values,
            font=config.FONT_BODY,
            state="readonly",
            width=24
        )
        self.cmb_sub_absent_teacher.set("All Absent Teachers")
        self.cmb_sub_absent_teacher.pack(side=tk.LEFT, padx=(0, 10))

        btn_find_slots = Button(
            top_toolbar,
            text="🔍 Filter Slots",
            font=(config.FONT_FAMILY, 9, "bold"),
            bg="#0F172A",
            fg="#FFFFFF",
            activebackground="#1E293B",
            activeforeground="#FFFFFF",
            bd=0,
            cursor="hand2",
            padx=12,
            pady=4,
            command=self.load_affected_periods_for_sub
        )
        btn_find_slots.pack(side=tk.LEFT, padx=4)

        # Right-aligned prominent execution button
        btn_auto_all = Button(
            top_toolbar,
            text="⚡ 1-CLICK ALL SUBSTITUTIONS",
            font=(config.FONT_FAMILY, 10, "bold"),
            bg="#2563EB",
            fg="#FFFFFF",
            activebackground="#1D4ED8",
            activeforeground="#FFFFFF",
            bd=0,
            cursor="hand2",
            padx=16,
            pady=5,
            command=self.automate_all_substitutions
        )
        btn_auto_all.pack(side=tk.RIGHT, padx=(6, 0))

        # 3. Modern Stat / KPI Cards Row (Contextual Color Accents)
        self.sub_kpi_frame = tk.Frame(self.content_frame, bg=config.COLOR_BG_LIGHT)
        self.sub_kpi_frame.pack(fill=tk.X, pady=(0, 10))

        def create_kpi_card(parent, title, subtitle, icon, bg_col, fg_col, border_col):
            card = tk.Frame(
                parent,
                bg=bg_col,
                bd=1,
                relief=tk.SOLID,
                highlightbackground=border_col,
                highlightthickness=1,
                padx=14,
                pady=9
            )
            top_r = tk.Frame(card, bg=bg_col)
            top_r.pack(fill=tk.X)

            lbl_ic = tk.Label(top_r, text=icon, font=(config.FONT_FAMILY, 9), bg=bg_col)
            lbl_ic.pack(side=tk.LEFT)

            lbl_t = tk.Label(
                top_r,
                text=f" {title}",
                font=(config.FONT_FAMILY, 8, "bold"),
                fg=fg_col,
                bg=bg_col
            )
            lbl_t.pack(side=tk.LEFT)

            lbl_val = tk.Label(
                card,
                text="0",
                font=(config.FONT_FAMILY, 18, "bold"),
                fg=fg_col,
                bg=bg_col
            )
            lbl_val.pack(anchor=tk.W, pady=(3, 0))

            lbl_sub = tk.Label(
                card,
                text=subtitle,
                font=(config.FONT_FAMILY, 7, "bold"),
                fg="#94A3B8",
                bg=bg_col
            )
            lbl_sub.pack(anchor=tk.W)

            return card, lbl_val

        k1, self.lbl_kpi_absent = create_kpi_card(
            self.sub_kpi_frame,
            "ABSENT TODAY",
            "Staff on leave",
            "🛑",
            "#FEF2F2",
            "#991B1B",
            "#FECACA"
        )
        k1.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 4))

        k2, self.lbl_kpi_affected = create_kpi_card(
            self.sub_kpi_frame,
            "AFFECTED SLOTS",
            "Periods impacted",
            "⚡",
            "#FFFBEB",
            "#92400E",
            "#FDE68A"
        )
        k2.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=3)

        k3, self.lbl_kpi_confirmed = create_kpi_card(
            self.sub_kpi_frame,
            "CONFIRMED SUBS",
            "Duties assigned",
            "🟢",
            "#ECFDF5",
            "#065F46",
            "#A7F3D0"
        )
        k3.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=3)

        k4, self.lbl_kpi_pending = create_kpi_card(
            self.sub_kpi_frame,
            "PENDING SLOTS",
            "Awaiting allocation",
            "🕒",
            "#F8FAFC",
            "#475569",
            "#E2E8F0"
        )
        k4.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(4, 0))

        # 4. Split Workspace Layout: Affected Periods (Left) & Candidates (Right)
        paned = tk.PanedWindow(self.content_frame, bg=config.COLOR_BG_LIGHT, bd=0, sashwidth=6)
        paned.pack(fill=tk.BOTH, expand=True)

        # Left Panel: Affected Class Periods
        left_frame = tk.Frame(
            paned,
            bg="#FFFFFF",
            bd=1,
            relief=tk.SOLID,
            highlightbackground="#E2E8F0",
            highlightthickness=1,
            padx=12,
            pady=10
        )
        paned.add(left_frame, width=410)

        left_header = tk.Frame(left_frame, bg="#FFFFFF")
        left_header.pack(fill=tk.X, pady=(0, 8))

        lbl_slots_head = tk.Label(
            left_header,
            text="Affected Class Periods",
            font=(config.FONT_FAMILY, 11, "bold"),
            fg="#0F172A",
            bg="#FFFFFF"
        )
        lbl_slots_head.pack(side=tk.LEFT)

        lbl_slots_sub = tk.Label(
            left_header,
            text="Select slot to resolve",
            font=(config.FONT_FAMILY, 8),
            fg="#94A3B8",
            bg="#FFFFFF"
        )
        lbl_slots_sub.pack(side=tk.RIGHT)

        columns_slot = ("priority", "period", "class", "subject", "status")
        self.slots_tree = ttk.Treeview(left_frame, columns=columns_slot, show="headings", selectmode="browse", height=15)
        self.slots_tree.heading("priority", text="Priority")
        self.slots_tree.heading("period", text="Period")
        self.slots_tree.heading("class", text="Class")
        self.slots_tree.heading("subject", text="Subject")
        self.slots_tree.heading("status", text="Status")

        self.slots_tree.column("priority", width=75, anchor="center")
        self.slots_tree.column("period", width=50, anchor="center")
        self.slots_tree.column("class", width=65, anchor="center")
        self.slots_tree.column("subject", width=105)
        self.slots_tree.column("status", width=105)

        self.slots_tree.tag_configure("pri_urgent", foreground="#DC2626")
        self.slots_tree.tag_configure("pri_high", foreground="#D97706")
        self.slots_tree.tag_configure("pri_medium", foreground="#2563EB")
        self.slots_tree.tag_configure("pri_normal", foreground="#0F172A")
        self.slots_tree.tag_configure("substituted", foreground="#059669")
        self.slots_tree.tag_configure("pending", foreground="#D97706")

        self.slots_tree.pack(fill=tk.BOTH, expand=True)
        scrollbar_sy = ttk.Scrollbar(left_frame, orient=tk.VERTICAL, command=self.slots_tree.yview)
        scrollbar_sx = ttk.Scrollbar(left_frame, orient=tk.HORIZONTAL, command=self.slots_tree.xview)
        self.slots_tree.configure(yscrollcommand=scrollbar_sy.set, xscrollcommand=scrollbar_sx.set)
        scrollbar_sy.pack(side=tk.RIGHT, fill=tk.Y)
        scrollbar_sx.pack(side=tk.BOTTOM, fill=tk.X)
        self.slots_tree.pack(fill=tk.BOTH, expand=True)
        self.slots_tree.bind("<<TreeviewSelect>>", self.on_affected_period_select)

        # Right Panel: Candidate Recommendations & Manual Override
        right_frame = tk.Frame(
            paned,
            bg="#FFFFFF",
            bd=1,
            relief=tk.SOLID,
            highlightbackground="#E2E8F0",
            highlightthickness=1,
            padx=12,
            pady=10
        )
        paned.add(right_frame)

        # Status & Guidance Ribbon
        info_card = tk.Frame(
            right_frame,
            bg="#F8FAFC",
            bd=1,
            relief=tk.SOLID,
            highlightbackground="#E2E8F0",
            highlightthickness=1,
            padx=10,
            pady=8
        )
        info_card.pack(fill=tk.X, pady=(0, 8))

        self.lbl_selected_slot_info = tk.Label(
            info_card,
            text="Click '⚡ 1-CLICK ALL SUBSTITUTIONS' above or select a slot to evaluate candidate teachers.",
            font=(config.FONT_FAMILY, 9, "bold"),
            fg="#2563EB",
            bg="#F8FAFC",
            wraplength=480,
            justify=tk.LEFT
        )
        self.lbl_selected_slot_info.pack(anchor=tk.W)

        cols_cand = ("name", "reason", "subs_today", "priority")
        self.cand_tree = ttk.Treeview(right_frame, columns=cols_cand, show="headings", selectmode="browse")

        self.cand_tree.heading("name", text="Available Non-Overlapping Teacher")
        self.cand_tree.heading("reason", text="Reason / Priority Alignment")
        self.cand_tree.heading("subs_today", text="Subs Today")
        self.cand_tree.heading("priority", text="Priority")

        self.cand_tree.column("name", width=180)
        self.cand_tree.column("reason", width=230)
        self.cand_tree.column("subs_today", width=80, anchor="center")
        self.cand_tree.column("priority", width=85, anchor="center")

        # Bottom Action Footer Bar (Pinned to BOTTOM first so action buttons are never pushed off screen)
        act_frame = tk.Frame(
            right_frame,
            bg="#F8FAFC",
            bd=1,
            relief=tk.SOLID,
            highlightbackground="#E2E8F0",
            highlightthickness=1,
            padx=8,
            pady=8
        )
        act_frame.pack(side=tk.BOTTOM, fill=tk.X, pady=(8, 0))

        self.btn_confirm_sub = Button(
            act_frame,
            text="✔ CONFIRM SELECTED",
            font=(config.FONT_FAMILY, 9, "bold"),
            bg="#059669",
            fg="white",
            activebackground="#047857",
            activeforeground="white",
            bd=0,
            cursor="hand2",
            padx=10,
            command=self.confirm_selected_substitute
        )
        self.btn_confirm_sub.pack(side=tk.LEFT, padx=3, ipady=6, expand=True, fill=tk.X)

        self.btn_auto_slot_sub = Button(
            act_frame,
            text="⚡ AUTO-ASSIGN THIS SLOT",
            font=(config.FONT_FAMILY, 9, "bold"),
            bg="#2563EB",
            fg="white",
            activebackground="#1D4ED8",
            activeforeground="white",
            bd=0,
            cursor="hand2",
            padx=10,
            command=self.auto_assign_current_slot
        )
        self.btn_auto_slot_sub.pack(side=tk.LEFT, padx=3, ipady=6, expand=True, fill=tk.X)

        self.btn_cancel_sub = Button(
            act_frame,
            text="❌ CANCEL SUB",
            font=(config.FONT_FAMILY, 9, "bold"),
            bg="#DC2626",
            fg="white",
            activebackground="#B91C1C",
            activeforeground="white",
            bd=0,
            cursor="hand2",
            padx=8,
            command=self.cancel_current_slot_substitution
        )

        self.btn_skip_sub = Button(
            act_frame,
            text="⏭ SKIP SLOT",
            font=(config.FONT_FAMILY, 9),
            bg="#FFFFFF",
            fg="#475569",
            activebackground="#F1F5F9",
            activeforeground="#0F172A",
            bd=1,
            relief=tk.SOLID,
            highlightbackground="#CBD5E1",
            highlightthickness=1,
            cursor="hand2",
            padx=12,
            command=self.skip_slot
        )
        self.btn_skip_sub.pack(side=tk.LEFT, padx=3, ipady=6)

        scrollbar_c = ttk.Scrollbar(right_frame, orient=tk.VERTICAL, command=self.cand_tree.yview)
        scrollbar_cx = ttk.Scrollbar(right_frame, orient=tk.HORIZONTAL, command=self.cand_tree.xview)
        self.cand_tree.configure(yscrollcommand=scrollbar_c.set, xscrollcommand=scrollbar_cx.set)
        scrollbar_c.pack(side=tk.RIGHT, fill=tk.Y)
        scrollbar_cx.pack(side=tk.BOTTOM, fill=tk.X)
        self.cand_tree.pack(fill=tk.BOTH, expand=True)

        # Auto-load silently on tab open so KPI cards always reflect current data
        self.after(50, self._silent_load_substitution_data)

    def _silent_load_substitution_data(self):
        """Load substitution data silently on tab open — no popups, just update KPIs and table."""
        try:
            sdate = self.ent_sub_date.get().strip()
            absent_leaves = leave.get_all_leaves(sdate)
            absent_cnt = len(absent_leaves)

            all_affected = []
            for l in absent_leaves:
                all_affected.extend(leave.get_affected_periods(l["teacher_id"], sdate))

            confirmed_cnt = 0
            for slot in all_affected:
                existing = substitution.is_class_slot_substituted(
                    sdate, slot["period"], slot["class_name"],
                    slot["division"], absent_teacher_id=slot["teacher_id"], subject=slot["subject"]
                )
                if existing:
                    confirmed_cnt += 1

            total_aff = len(all_affected)
            pending_cnt = max(0, total_aff - confirmed_cnt)

            if hasattr(self, "lbl_kpi_absent"):
                self.lbl_kpi_absent.config(text=str(absent_cnt))
                self.lbl_kpi_affected.config(text=str(total_aff))
                self.lbl_kpi_confirmed.config(text=str(confirmed_cnt))
                self.lbl_kpi_pending.config(text=str(pending_cnt))

            # Also populate the slots table silently if there are leaves
            if absent_leaves:
                for row in self.slots_tree.get_children():
                    self.slots_tree.delete(row)
                all_affected.sort(key=lambda s: (-s.get("priority_weight", 0), s["period"], s["class_name"]))
                for slot in all_affected:
                    existing = substitution.is_class_slot_substituted(
                        sdate, slot["period"], slot["class_name"],
                        slot["division"], absent_teacher_id=slot["teacher_id"], subject=slot["subject"]
                    )
                    status_text = f"✔ Substituted ({existing['substitute_teacher_name']})" if existing else "⚠️ Unassigned"
                    tag_status = "substituted" if existing else "pending"
                    has_pri_req = slot.get("has_priority_request", False)
                    pri_badge = "⭐ REQUESTED" if has_pri_req else "-"
                    self.slots_tree.insert("", tk.END, values=(
                        pri_badge, slot["period"],
                        f"{slot['class_name']}-{slot['division']}",
                        slot["subject"], status_text
                    ), tags=(slot["teacher_id"], slot["timetable_id"], tag_status, "REQUESTED" if has_pri_req else "NORMAL"))
        except Exception:
            pass  # Silent fail — don't crash if DB not ready yet

    def load_affected_periods_for_sub(self):
        t_sel = self.cmb_sub_absent_teacher.get()
        sdate = self.ent_sub_date.get().strip()

        for row in self.slots_tree.get_children():
            self.slots_tree.delete(row)

        if t_sel == "All Absent Teachers" or not t_sel:
            absent_leaves = leave.get_all_leaves(sdate)
            if not absent_leaves:
                if hasattr(self, "lbl_kpi_absent"):
                    self.lbl_kpi_absent.config(text="0")
                    self.lbl_kpi_affected.config(text="0")
                    self.lbl_kpi_confirmed.config(text="0")
                    self.lbl_kpi_pending.config(text="0")
                messagebox.showinfo("No Absent Teachers", f"No teachers marked on leave for {sdate}.", parent=self)
                return
            all_affected = []
            for l in absent_leaves:
                all_affected.extend(leave.get_affected_periods(l["teacher_id"], sdate))
            affected = all_affected
        else:
            tid = t_sel.split(" - ")[0]
            affected = leave.get_affected_periods(tid, sdate)

        if not affected:
            if hasattr(self, "lbl_kpi_affected"):
                self.lbl_kpi_affected.config(text="0")
                self.lbl_kpi_confirmed.config(text="0")
                self.lbl_kpi_pending.config(text="0")
            messagebox.showinfo("No Slots", f"No scheduled classes found requiring substitution on {sdate}.", parent=self)
            return

        # Sort affected slots by Priority First: Priority Class (1) -> Normal (0), then Period ASC
        affected.sort(key=lambda s: (-s.get("priority_weight", 0), s["period"], s["class_name"]))

        confirmed_cnt = 0
        for slot in affected:
            existing = substitution.is_class_slot_substituted(sdate, slot["period"], slot["class_name"], slot["division"], absent_teacher_id=slot["teacher_id"], subject=slot["subject"])
            if existing:
                status_text = f"✔ Substituted ({existing['substitute_teacher_name']})"
                tag_status = "substituted"
                confirmed_cnt += 1
            else:
                status_text = "⚠️ Unassigned"
                tag_status = "pending"

            has_pri_req = slot.get("has_priority_request", False)
            pri_badge = "⭐ REQUESTED" if has_pri_req else "-"

            self.slots_tree.insert("", tk.END, values=(
                pri_badge,
                slot["period"],
                f"{slot['class_name']}-{slot['division']}",
                slot["subject"],
                status_text
            ), tags=(slot["teacher_id"], slot["timetable_id"], tag_status, "REQUESTED" if has_pri_req else "NORMAL"))

        # Update KPI Summary Ribbon
        if hasattr(self, "lbl_kpi_absent"):
            absent_cnt = len(leave.get_all_leaves(sdate)) if (t_sel == "All Absent Teachers" or not t_sel) else 1
            total_aff = len(affected)
            pending_cnt = max(0, total_aff - confirmed_cnt)
            self.lbl_kpi_absent.config(text=str(absent_cnt))
            self.lbl_kpi_affected.config(text=str(total_aff))
            self.lbl_kpi_confirmed.config(text=str(confirmed_cnt))
            self.lbl_kpi_pending.config(text=str(pending_cnt))

    def on_affected_period_select(self, event):
        sel = self.slots_tree.selection()
        if not sel:
            return

        item = self.slots_tree.item(sel[0])
        vals = item["values"]
        pri_badge = vals[0]
        period = int(vals[1])
        cname, div = str(vals[2]).split("-")
        subject = vals[3]
        tags = item["tags"] if item["tags"] else ()
        absent_tid = tags[0] if len(tags) > 0 else self.cmb_sub_absent_teacher.get().split(" - ")[0]
        has_pri_req = (len(tags) > 3 and tags[3] == "REQUESTED")

        sdate = self.ent_sub_date.get().strip()

        self.active_sub_slot = {
            "period": period,
            "class_name": cname,
            "division": div,
            "subject": subject,
            "absent_teacher_id": absent_tid,
            "sub_date": sdate,
            "has_priority_request": has_pri_req
        }

        # Check if already substituted
        existing = substitution.is_class_slot_substituted(sdate, period, cname, div, absent_teacher_id=absent_tid, subject=subject)
        if existing:
            self.lbl_selected_slot_info.config(
                text=f"✔ ALREADY SUBSTITUTED: Class {cname}-{div} {subject} (Period {period}) is assigned to {existing['substitute_teacher_name']}!\n(Once a class slot is substituted, it cannot be substituted again)",
                fg="#059669"
            )
            for row in self.cand_tree.get_children():
                self.cand_tree.delete(row)
            self.cand_tree.insert("", tk.END, values=(
                f"✔ {existing['substitute_teacher_name']} ({existing.get('substitute_subject', '')})",
                f"ASSIGNED BY: {existing.get('assigned_by', 'ADMIN')} | Reason: {existing.get('reason_assigned', 'Confirmed')}",
                "-",
                "CONFIRMED"
            ))
            self.btn_confirm_sub.config(state="disabled")
            self.btn_auto_slot_sub.config(state="disabled")
            self.btn_cancel_sub.pack(side=tk.LEFT, padx=3, ipady=6)
        else:
            pri_msg = " | ⭐ Priority Teacher Available" if has_pri_req else ""
            self.lbl_selected_slot_info.config(
                text=f"Evaluating Candidates for Period {period} | Class {cname}-{div} ({subject}){pri_msg}",
                fg=config.COLOR_SECONDARY
            )
            self.btn_confirm_sub.config(state="normal")
            self.btn_auto_slot_sub.config(state="normal")
            self.btn_cancel_sub.pack_forget()
            self.evaluate_and_display_candidates()

    def cancel_current_slot_substitution(self):
        """Cancels a confirmed substitution for the selected slot, reopening it for allocation."""
        if not self.active_sub_slot:
            return
        slot = self.active_sub_slot
        existing = substitution.is_class_slot_substituted(slot["sub_date"], slot["period"], slot["class_name"], slot["division"], absent_teacher_id=slot["absent_teacher_id"], subject=slot["subject"])
        if not existing:
            messagebox.showinfo("Notice", "This class slot does not have an active confirmed substitution.", parent=self)
            return

        if messagebox.askyesno(
            "Cancel Substitution",
            f"Are you sure you want to cancel the substitution for Class {slot['class_name']}-{slot['division']} {slot['subject']} (Period {slot['period']}) assigned to {existing['substitute_teacher_name']}?\n\nOnce cancelled, this class slot will be reopened for new substitution.",
            parent=self
        ):
            success, msg = substitution.cancel_substitution(existing["sub_id"])
            if success:
                messagebox.showinfo("Cancelled", "Substitution duty cancelled. The class slot is now open for new substitution.", parent=self)
                self.load_affected_periods_for_sub()
                self.btn_confirm_sub.config(state="normal")
                self.btn_auto_slot_sub.config(state="normal")
                self.btn_cancel_sub.pack_forget()
                self.evaluate_and_display_candidates()
            else:
                messagebox.showerror("Error", f"Failed to cancel substitution: {msg}", parent=self)

    def evaluate_and_display_candidates(self):
        for row in self.cand_tree.get_children():
            self.cand_tree.delete(row)

        if not self.active_sub_slot:
            return

        slot = self.active_sub_slot
        candidates = substitution.get_substitute_candidates(
            absent_teacher_id=slot["absent_teacher_id"],
            sub_date_str=slot["sub_date"],
            period=slot["period"],
            class_name=slot["class_name"],
            division=slot["division"],
            subject=slot["subject"]
        )

        self.current_sub_candidates = candidates

        if not candidates:
            self.cand_tree.insert("", tk.END, values=("NO NON-OVERLAPPING TEACHERS", "All teachers are busy, assigned, or on leave", "N/A", "None"))
            return

        for c in candidates:
            self.cand_tree.insert("", tk.END, values=(
                f"{c['name']} ({c['teacher_id']})",
                c["reason"],
                c["subs_today"],
                c["priority"]
            ), tags=(c["teacher_id"],))

    def confirm_selected_substitute(self):
        if not self.active_sub_slot:
            messagebox.showwarning("Selection Error", "Please select an affected period slot first.", parent=self)
            return

        slot = self.active_sub_slot

        # Rule Pre-Check: Is slot already substituted?
        existing = substitution.is_class_slot_substituted(slot["sub_date"], slot["period"], slot["class_name"], slot["division"], absent_teacher_id=slot["absent_teacher_id"], subject=slot["subject"])
        if existing:
            messagebox.showerror(
                "Rule Enforced",
                f"Class {slot['class_name']}-{slot['division']} {slot['subject']} (Period {slot['period']}) is already substituted by {existing['substitute_teacher_name']}.\n\nOnce a class slot is substituted, it cannot be substituted again.\nTo change it, click '❌ CANCEL SUB' first.",
                parent=self
            )
            return

        sel_cand = self.cand_tree.selection()
        if not sel_cand:
            messagebox.showwarning("Selection Error", "Please select a candidate substitute teacher from the table.", parent=self)
            return

        item = self.cand_tree.item(sel_cand[0])
        cand_tid = item["tags"][0] if item["tags"] else None

        if not cand_tid or cand_tid == "NO NON-OVERLAPPING TEACHERS":
            messagebox.showerror("Error", "Invalid substitute candidate selected.", parent=self)
            return

        cand = next((c for c in self.current_sub_candidates if c["teacher_id"] == cand_tid), None)
        if not cand:
            return

        is_pri_req = cand.get("is_priority_request", False)
        pri_tag = "[⭐ TEACHER PRIORITY REQUEST] " if is_pri_req else ""
        reason_assigned = f"{pri_tag}{cand['reason']}".strip()

        success, msg = substitution.confirm_substitution(
            sub_date_str=slot["sub_date"],
            period=slot["period"],
            class_name=slot["class_name"],
            division=slot["division"],
            subject=slot["subject"],
            absent_teacher_id=slot["absent_teacher_id"],
            substitute_teacher_id=cand["teacher_id"],
            reason_assigned=reason_assigned,
            assigned_by=self.user_info["username"]
        )

        if success:
            extra_msg = ""
            if timetable.is_senior_computer_elective(slot["class_name"], slot["division"], slot["subject"]):
                extra_msg = f"\n\n⚡ Unified Elective Sync: Also unified and assigned {cand['name']} to cover the combined senior computer batch in the Lab (+1 CS & +1 COM)!"
            elif timetable.is_music_subject(slot["subject"]):
                extra_msg = f"\n\n🎵 Unified Music Sync: Also unified and assigned {cand['name']} to cover the combined music classes in the single room!"
            messagebox.showinfo("Substitution Confirmed", f"Successfully assigned {cand['name']} as substitute for Class {slot['class_name']}-{slot['division']} {slot['subject']} (Period {slot['period']})!{extra_msg}\n\nThis class slot is now confirmed and protected from duplicate substitution.", parent=self)
            self.load_affected_periods_for_sub()
        else:
            messagebox.showerror("Conflict Error", msg, parent=self)

    def auto_assign_current_slot(self):
        if not self.active_sub_slot:
            messagebox.showwarning("Selection Error", "Please select an affected period slot first.", parent=self)
            return

        slot = self.active_sub_slot

        # Rule Pre-Check: Is slot already substituted?
        existing = substitution.is_class_slot_substituted(slot["sub_date"], slot["period"], slot["class_name"], slot["division"], absent_teacher_id=slot["absent_teacher_id"], subject=slot["subject"])
        if existing:
            messagebox.showerror(
                "Rule Enforced",
                f"Class {slot['class_name']}-{slot['division']} {slot['subject']} (Period {slot['period']}) is already substituted by {existing['substitute_teacher_name']}.\n\nOnce a class slot is substituted, it cannot be substituted again.\nTo change it, click '❌ CANCEL SUB' first.",
                parent=self
            )
            return

        if not self.current_sub_candidates:
            messagebox.showwarning("No Candidate", "No non-overlapping free teacher found for this period.", parent=self)
            return

        best_cand = self.current_sub_candidates[0]

        is_pri_req = best_cand.get("is_priority_request", False)
        pri_tag = "[⭐ TEACHER PRIORITY REQUEST] " if is_pri_req else ""
        reason_assigned = f"Auto-Assigned {pri_tag}({best_cand['priority']}): {best_cand['reason']}".strip()

        success, msg = substitution.confirm_substitution(
            sub_date_str=slot["sub_date"],
            period=slot["period"],
            class_name=slot["class_name"],
            division=slot["division"],
            subject=slot["subject"],
            absent_teacher_id=slot["absent_teacher_id"],
            substitute_teacher_id=best_cand["teacher_id"],
            reason_assigned=reason_assigned,
            assigned_by=self.user_info["username"]
        )

        if success:
            extra_msg = ""
            if timetable.is_senior_computer_elective(slot["class_name"], slot["division"], slot["subject"]):
                extra_msg = f"\n\n⚡ Unified Elective Sync: Also auto-assigned {best_cand['name']} to cover the combined senior computer batch in the Lab (+1 CS & +1 COM)!"
            elif timetable.is_music_subject(slot["subject"]):
                extra_msg = f"\n\n🎵 Unified Music Sync: Also auto-assigned {best_cand['name']} to cover the combined music classes in the single room!"
            messagebox.showinfo("Auto-Assigned", f"Successfully auto-assigned top non-overlapping candidate {best_cand['name']} [{best_cand['priority']} Priority] for Class {slot['class_name']}-{slot['division']} {slot['subject']} (Period {slot['period']}).{extra_msg}\n\nThis class slot is now confirmed and protected from duplicate substitution.", parent=self)
            self.load_affected_periods_for_sub()
        else:
            messagebox.showerror("Error", msg, parent=self)

    def automate_all_substitutions(self):
        """Single-click automated substitution arrangement with live progress modal and animation."""
        sdate = self.ent_sub_date.get().strip()
        t_sel = self.cmb_sub_absent_teacher.get()
        target_tid = None if t_sel == "All Absent Teachers" else t_sel.split(" - ")[0]

        # Check if any teachers on leave first
        if not target_tid:
            leaves = leave.get_all_leaves(sdate)
            if not leaves:
                messagebox.showinfo(
                    "No Absent Teachers",
                    f"No teachers are marked on leave for {sdate}.\n\nPlease mark leave in the 'Mark Leave' tab first.",
                    parent=self
                )
                return

        # Launch the modern live progress and loading modal
        AutoSubstitutionProgressDialog(
            parent=self,
            sub_date_str=sdate,
            target_absent_teacher_id=target_tid,
            assigned_by=self.user_info.get("username", "ADMIN"),
            on_complete_callback=self.load_affected_periods_for_sub
        )

    def skip_slot(self):
        for row in self.cand_tree.get_children():
            self.cand_tree.delete(row)
        self.lbl_selected_slot_info.config(text="Slot skipped by administrator.")

    # =========================================================================
    # 5. REPORTS MODULE — Daily / Weekly / Monthly
    # =========================================================================
    def show_reports_tab(self):
        self.highlight_nav("REPORTS")
        self.clear_content()

        # ─────────────────────────────────────────────────────────────
        # Header & Subtitle
        # ─────────────────────────────────────────────────────────────
        top_bar = tk.Frame(self.content_frame, bg=config.COLOR_BG_LIGHT)
        top_bar.pack(fill=tk.X, pady=(0, 6))

        lbl_title = tk.Label(
            top_bar,
            text="📊 Daily Substitution & Attendance Reports",
            font=config.FONT_TITLE,
            fg=config.COLOR_TEXT_MAIN,
            bg=config.COLOR_BG_LIGHT
        )
        lbl_title.pack(anchor=tk.W)

        lbl_sub = tk.Label(
            top_bar,
            text="Official faculty substitution logs, coverage analytics, and print-ready administrative sheets",
            font=config.FONT_SMALL,
            fg=config.COLOR_TEXT_MUTED,
            bg=config.COLOR_BG_LIGHT
        )
        lbl_sub.pack(anchor=tk.W, pady=(1, 0))

        # ─────────────────────────────────────────────────────────────
        # 1. TOOLBAR & CONTROLS CARD
        # ─────────────────────────────────────────────────────────────
        toolbar_card = config.create_card_frame(self.content_frame, padx=12, pady=10)
        toolbar_card.pack(fill=tk.X, pady=(0, 10))

        # View Switcher Tabs (Segmented Control)
        view_tabs_frame = tk.Frame(toolbar_card, bg="#F1F5F9", bd=1, relief=tk.SOLID, highlightbackground="#E2E8F0")
        view_tabs_frame.pack(side=tk.LEFT)

        self._rpt_mode = tk.StringVar(value="daily")

        def make_seg_btn(label, value):
            is_active = (self._rpt_mode.get() == value)
            btn = Button(
                view_tabs_frame,
                text=label,
                font=(config.FONT_FAMILY, 9, "bold") if is_active else (config.FONT_FAMILY, 9),
                bg="#1E4F91" if is_active else "#F1F5F9",
                fg="#FFFFFF" if is_active else "#475569",
                activebackground="#173E73",
                activeforeground="#FFFFFF",
                corner_radius=6,
                height=30,
                cursor="hand2",
                command=lambda v=value: self._switch_report_mode(v)
            )
            btn.pack(side=tk.LEFT, padx=2, pady=2)
            return btn

        self._rpt_btn_daily   = make_seg_btn("📅 Daily Report",   "daily")
        self._rpt_btn_weekly  = make_seg_btn("📆 Weekly Summary",  "weekly")
        self._rpt_btn_monthly = make_seg_btn("🗓️ Monthly Ledger", "monthly")

        # Vertical separator
        tk.Frame(toolbar_card, bg="#E2E8F0", width=1, height=28).pack(side=tk.LEFT, padx=12)

        # Date controls container
        self._rpt_ctrl_container = tk.Frame(toolbar_card, bg=config.COLOR_CARD_BG)
        self._rpt_ctrl_container.pack(side=tk.LEFT)

        def make_quick_pill(parent, text, cmd):
            btn = Button(
                parent,
                text=text,
                font=(config.FONT_FAMILY, 8, "bold"),
                bg="#F8FAFC",
                fg="#334155",
                activebackground="#E2E8F0",
                activeforeground="#0F172A",
                border_width=1,
                border_color="#CBD5E1",
                corner_radius=6,
                height=26,
                cursor="hand2",
                command=cmd
            )
            btn.pack(side=tk.LEFT, padx=3)
            return btn

        # Daily date picker
        self._rpt_daily_bar = tk.Frame(self._rpt_ctrl_container, bg=config.COLOR_CARD_BG)
        tk.Label(self._rpt_daily_bar, text="Date:", font=config.FONT_BODY_BOLD, bg=config.COLOR_CARD_BG).pack(side=tk.LEFT, padx=(0, 5))
        self.ent_rpt_date = DatePickerEntry(self._rpt_daily_bar, font=config.FONT_BODY, width=12,
                                             on_date_change=lambda d: self.load_report_text())
        self.ent_rpt_date.insert(0, datetime.date.today().strftime("%Y-%m-%d"))
        self.ent_rpt_date.pack(side=tk.LEFT, padx=(0, 8))

        def _set_daily_date(offset):
            self.ent_rpt_date.delete(0, tk.END)
            self.ent_rpt_date.insert(0, (datetime.date.today() + datetime.timedelta(days=offset)).strftime("%Y-%m-%d"))
            self.load_report_text()

        make_quick_pill(self._rpt_daily_bar, "Today", lambda: _set_daily_date(0))
        make_quick_pill(self._rpt_daily_bar, "Yesterday", lambda: _set_daily_date(-1))
        self._rpt_daily_bar.pack(side=tk.LEFT)

        # Weekly date picker
        self._rpt_weekly_bar = tk.Frame(self._rpt_ctrl_container, bg=config.COLOR_CARD_BG)
        tk.Label(self._rpt_weekly_bar, text="Week Start:", font=config.FONT_BODY_BOLD, bg=config.COLOR_CARD_BG).pack(side=tk.LEFT, padx=(0, 5))
        self.ent_rpt_week_start = DatePickerEntry(self._rpt_weekly_bar, font=config.FONT_BODY, width=12,
                                                   on_date_change=lambda d: self.load_report_text())
        today = datetime.date.today()
        week_start = today - datetime.timedelta(days=today.weekday())
        self.ent_rpt_week_start.insert(0, week_start.strftime("%Y-%m-%d"))
        self.ent_rpt_week_start.pack(side=tk.LEFT, padx=(0, 8))

        def _set_this_week():
            t = datetime.date.today()
            ws = t - datetime.timedelta(days=t.weekday())
            self.ent_rpt_week_start.delete(0, tk.END)
            self.ent_rpt_week_start.insert(0, ws.strftime("%Y-%m-%d"))
            self.load_report_text()

        def _set_last_week():
            t = datetime.date.today()
            ws = t - datetime.timedelta(days=t.weekday() + 7)
            self.ent_rpt_week_start.delete(0, tk.END)
            self.ent_rpt_week_start.insert(0, ws.strftime("%Y-%m-%d"))
            self.load_report_text()

        make_quick_pill(self._rpt_weekly_bar, "This Week", _set_this_week)
        make_quick_pill(self._rpt_weekly_bar, "Last Week", _set_last_week)

        # Monthly controls
        self._rpt_monthly_bar = tk.Frame(self._rpt_ctrl_container, bg=config.COLOR_CARD_BG)
        tk.Label(self._rpt_monthly_bar, text="Month:", font=config.FONT_BODY_BOLD, bg=config.COLOR_CARD_BG).pack(side=tk.LEFT, padx=(0, 5))
        months = [f"{y}-{m:02d}" for y in range(datetime.date.today().year - 1, datetime.date.today().year + 1)
                  for m in range(1, 13)]
        self.cmb_rpt_month = ttk.Combobox(self._rpt_monthly_bar, values=months, font=config.FONT_BODY,
                                           state="readonly", width=10)
        self.cmb_rpt_month.set(datetime.date.today().strftime("%Y-%m"))
        self.cmb_rpt_month.pack(side=tk.LEFT, padx=(0, 6))
        self.cmb_rpt_month.bind("<<ComboboxSelected>>", lambda e: self.load_report_text())

        # Action Buttons on Right
        act_row = tk.Frame(toolbar_card, bg=config.COLOR_CARD_BG)
        act_row.pack(side=tk.RIGHT)

        btn_export = Button(
            act_row,
            text="📊 Export Excel / CSV",
            font=(config.FONT_FAMILY, 9, "bold"),
            bg="#1E4F91",
            fg="#FFFFFF",
            activebackground="#173E73",
            activeforeground="#FFFFFF",
            corner_radius=6,
            height=32,
            cursor="hand2",
            command=self.save_report_csv
        )
        btn_export.pack(side=tk.LEFT, padx=3)

        btn_save_log = Button(
            act_row,
            text="💾 Save Log",
            font=(config.FONT_FAMILY, 9, "bold"),
            bg="#F8FAFC",
            fg="#1E4F91",
            activebackground="#EFF6FF",
            activeforeground="#1E4F91",
            border_width=1,
            border_color="#BFDBFE",
            corner_radius=6,
            height=32,
            cursor="hand2",
            command=self.save_report_txt
        )
        btn_save_log.pack(side=tk.LEFT, padx=3)

        btn_refresh = Button(
            act_row,
            text="🔄 Refresh",
            font=(config.FONT_FAMILY, 9),
            bg="#F8FAFC",
            fg="#64748B",
            activebackground="#F1F5F9",
            activeforeground="#334155",
            border_width=1,
            border_color="#E2E8F0",
            corner_radius=6,
            height=32,
            cursor="hand2",
            command=self.load_report_text
        )
        btn_refresh.pack(side=tk.LEFT, padx=3)

        # ─────────────────────────────────────────────────────────────
        # 2. TOP KPI METRIC CARDS ROW
        # ─────────────────────────────────────────────────────────────
        self._rpt_kpi_row = tk.Frame(self.content_frame, bg=config.COLOR_BG_LIGHT)
        self._rpt_kpi_row.pack(fill=tk.X, pady=(0, 10))

        def create_kpi_stat(parent, title, val_default, icon, bg_c, fg_c, border_c):
            c = tk.Frame(parent, bg=bg_c, bd=1, relief=tk.SOLID, highlightbackground=border_c, highlightthickness=1, padx=12, pady=8)
            lbl_top = tk.Label(c, text=f"{icon}  {title}", font=(config.FONT_FAMILY, 8, "bold"), fg=fg_c, bg=bg_c)
            lbl_top.pack(anchor=tk.W)
            lbl_v = tk.Label(c, text=val_default, font=(config.FONT_FAMILY, 16, "bold"), fg=fg_c, bg=bg_c)
            lbl_v.pack(anchor=tk.W, pady=(2, 0))
            return c, lbl_v

        k1, self._kpi_val_abs = create_kpi_stat(self._rpt_kpi_row, "TOTAL ABSENCES", "0", "🛑", "#FEF2F2", "#991B1B", "#FECACA")
        k1.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 4))

        k2, self._kpi_val_subs = create_kpi_stat(self._rpt_kpi_row, "SUBSTITUTIONS COMPLETED", "0", "✔", "#ECFDF5", "#065F46", "#A7F3D0")
        k2.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=3)

        k3, self._kpi_val_cov = create_kpi_stat(self._rpt_kpi_row, "COVERAGE RATE", "100%", "🛡️", "#EFF6FF", "#1D4ED8", "#BFDBFE")
        k3.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=3)

        k4, self._kpi_val_staff = create_kpi_stat(self._rpt_kpi_row, "FACULTY INVOLVED", "0", "👨‍🏫", "#FFFBEB", "#92400E", "#FDE68A")
        k4.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(4, 0))

        # ─────────────────────────────────────────────────────────────
        # 3. MAIN EXECUTIVE REPORT CONTAINER CARD
        # ─────────────────────────────────────────────────────────────
        main_card = config.create_card_frame(self.content_frame, padx=12, pady=10)
        main_card.pack(fill=tk.BOTH, expand=True)

        # Card Title Bar with Display Mode Switcher
        card_title_bar = tk.Frame(main_card, bg=config.COLOR_CARD_BG)
        card_title_bar.pack(fill=tk.X, pady=(0, 8))

        self.lbl_rpt_banner = tk.Label(
            card_title_bar,
            text=f"🏫 {config.SCHOOL_NAME} • Faculty Substitution Log",
            font=(config.FONT_FAMILY, 11, "bold"),
            fg=config.COLOR_TEXT_MAIN,
            bg=config.COLOR_CARD_BG
        )
        self.lbl_rpt_banner.pack(side=tk.LEFT)

        # Display Mode Segmented Toggle (Table vs Monospace Text)
        mode_toggle_frame = tk.Frame(card_title_bar, bg="#F1F5F9", bd=1, relief=tk.SOLID, highlightbackground="#E2E8F0")
        mode_toggle_frame.pack(side=tk.RIGHT)

        self._rpt_display_mode = tk.StringVar(value="table")

        self.btn_view_table = Button(
            mode_toggle_frame,
            text="📑 Data Grid View",
            font=(config.FONT_FAMILY, 8, "bold"),
            bg="#1E4F91",
            fg="#FFFFFF",
            activebackground="#173E73",
            activeforeground="#FFFFFF",
            corner_radius=6,
            height=26,
            cursor="hand2",
            command=lambda: self._set_report_display_mode("table")
        )
        self.btn_view_table.pack(side=tk.LEFT, padx=2, pady=2)

        self.btn_view_text = Button(
            mode_toggle_frame,
            text="📄 Raw Print Log",
            font=(config.FONT_FAMILY, 8),
            bg="#F1F5F9",
            fg=config.COLOR_TEXT_MAIN,
            activebackground="#E2E8F0",
            activeforeground=config.COLOR_TEXT_MAIN,
            corner_radius=6,
            height=26,
            cursor="hand2",
            command=lambda: self._set_report_display_mode("text")
        )
        self.btn_view_text.pack(side=tk.LEFT, padx=2, pady=2)

        # ───────────────────────────────────────────────
        # VIEW 1: Modern Data Grid Table
        # ───────────────────────────────────────────────
        self._rpt_table_frame = tk.Frame(main_card, bg=config.COLOR_CARD_BG)
        self._rpt_table_frame.pack(fill=tk.BOTH, expand=True)

        cols_rpt = ("period", "class", "subject", "absent", "sub", "status", "ack")
        self.rpt_tree = ttk.Treeview(self._rpt_table_frame, columns=cols_rpt, show="headings", selectmode="browse")

        self.rpt_tree.heading("period", text="Period Bell Timing", anchor=tk.W)
        self.rpt_tree.heading("class", text="Class-Division", anchor=tk.CENTER)
        self.rpt_tree.heading("subject", text="Subject", anchor=tk.W)
        self.rpt_tree.heading("absent", text="Absent Faculty", anchor=tk.W)
        self.rpt_tree.heading("sub", text="Assigned Substitute Teacher", anchor=tk.W)
        self.rpt_tree.heading("status", text="Status", anchor=tk.CENTER)
        self.rpt_tree.heading("ack", text="Faculty Ack", anchor=tk.CENTER)

        self.rpt_tree.column("period", width=145, anchor=tk.W)
        self.rpt_tree.column("class", width=110, anchor=tk.CENTER)
        self.rpt_tree.column("subject", width=135, anchor=tk.W)
        self.rpt_tree.column("absent", width=170, anchor=tk.W)
        self.rpt_tree.column("sub", width=190, anchor=tk.W)
        self.rpt_tree.column("status", width=110, anchor=tk.CENTER)
        self.rpt_tree.column("ack", width=110, anchor=tk.CENTER)

        self.rpt_tree.tag_configure("confirmed_tag", foreground="#059669")
        self.rpt_tree.tag_configure("even_row", background="#FFFFFF")
        self.rpt_tree.tag_configure("odd_row", background="#F8FAFC")

        scrollbar_ty = ttk.Scrollbar(self._rpt_table_frame, orient=tk.VERTICAL, command=self.rpt_tree.yview)
        scrollbar_tx = ttk.Scrollbar(self._rpt_table_frame, orient=tk.HORIZONTAL, command=self.rpt_tree.xview)
        self.rpt_tree.configure(yscrollcommand=scrollbar_ty.set, xscrollcommand=scrollbar_tx.set)
        scrollbar_ty.pack(side=tk.RIGHT, fill=tk.Y)
        scrollbar_tx.pack(side=tk.BOTTOM, fill=tk.X)
        self.rpt_tree.pack(fill=tk.BOTH, expand=True)

        # ───────────────────────────────────────────────
        # VIEW 2: Monospace Raw Print Console (Hidden by default)
        # ───────────────────────────────────────────────
        self._rpt_text_frame = tk.Frame(main_card, bg="#0F172A", bd=1, relief=tk.SOLID, highlightbackground="#1E293B", highlightthickness=1)

        self.txt_report = tk.Text(self._rpt_text_frame, font=config.FONT_MONO, bg="#0F172A", fg="#E2E8F0",
                                   insertbackground="#FFFFFF", wrap=tk.NONE, bd=0, padx=8, pady=8)
        scrollbar_ry = ttk.Scrollbar(self._rpt_text_frame, orient=tk.VERTICAL, command=self.txt_report.yview)
        scrollbar_rx = ttk.Scrollbar(self._rpt_text_frame, orient=tk.HORIZONTAL, command=self.txt_report.xview)
        self.txt_report.configure(yscrollcommand=scrollbar_ry.set, xscrollcommand=scrollbar_rx.set)
        scrollbar_ry.pack(side=tk.RIGHT, fill=tk.Y)
        scrollbar_rx.pack(side=tk.BOTTOM, fill=tk.X)
        self.txt_report.pack(fill=tk.BOTH, expand=True)

        # Initialise with daily view active
        self._switch_report_mode("daily")

    def _set_report_display_mode(self, mode):
        self._rpt_display_mode.set(mode)
        if mode == "table":
            self.btn_view_table.configure(bg="#1E4F91", fg="#FFFFFF", font=(config.FONT_FAMILY, 8, "bold"))
            self.btn_view_text.configure(bg="#F1F5F9", fg=config.COLOR_TEXT_MAIN, font=(config.FONT_FAMILY, 8))
            self._rpt_text_frame.pack_forget()
            self._rpt_table_frame.pack(fill=tk.BOTH, expand=True)
        else:
            self.btn_view_table.configure(bg="#F1F5F9", fg=config.COLOR_TEXT_MAIN, font=(config.FONT_FAMILY, 8))
            self.btn_view_text.configure(bg="#1E4F91", fg="#FFFFFF", font=(config.FONT_FAMILY, 8, "bold"))
            self._rpt_table_frame.pack_forget()
            self._rpt_text_frame.pack(fill=tk.BOTH, expand=True)

    def _switch_report_mode(self, mode):
        self._rpt_mode.set(mode)
        # Highlight active button
        for btn, val in [(self._rpt_btn_daily, "daily"), (self._rpt_btn_weekly, "weekly"), (self._rpt_btn_monthly, "monthly")]:
            if val == mode:
                btn.config(bg="#1E4F91", fg="#FFFFFF", font=(config.FONT_FAMILY, 9, "bold"))
            else:
                btn.config(bg="#F1F5F9", fg="#475569", font=(config.FONT_FAMILY, 9))
        # Show/hide date controls
        self._rpt_daily_bar.pack_forget()
        self._rpt_weekly_bar.pack_forget()
        self._rpt_monthly_bar.pack_forget()
        if mode == "daily":
            self._rpt_daily_bar.pack(side=tk.LEFT)
        elif mode == "weekly":
            self._rpt_weekly_bar.pack(side=tk.LEFT)
        else:
            self._rpt_monthly_bar.pack(side=tk.LEFT)
        self.load_report_text()

    def _get_report_date_range(self):
        """Return (start_str, end_str, label) for current report mode."""
        mode = self._rpt_mode.get()
        if mode == "daily":
            d = self.ent_rpt_date.get().strip()
            return d, d, f"Daily Report — {d}"
        elif mode == "weekly":
            ws_str = self.ent_rpt_week_start.get().strip()
            try:
                ws = datetime.datetime.strptime(ws_str, "%Y-%m-%d").date()
                we = ws + datetime.timedelta(days=6)
                return ws.strftime("%Y-%m-%d"), we.strftime("%Y-%m-%d"), f"Weekly Report — {ws.strftime('%d %b')} to {we.strftime('%d %b %Y')}"
            except ValueError:
                return ws_str, ws_str, f"Weekly Report"
        else:  # monthly
            ym = self.cmb_rpt_month.get()
            try:
                import calendar
                year, month = int(ym[:4]), int(ym[5:7])
                last_day = calendar.monthrange(year, month)[1]
                return f"{ym}-01", f"{ym}-{last_day:02d}", f"Monthly Report — {datetime.date(year, month, 1).strftime('%B %Y')}"
            except Exception:
                return f"{ym}-01", f"{ym}-30", f"Monthly Report"

    def load_report_text(self):
        start_str, end_str, label = self._get_report_date_range()

        # Update Banner Label
        if hasattr(self, "lbl_rpt_banner"):
            self.lbl_rpt_banner.configure(text=f"🏫 {config.SCHOOL_NAME} • {label}")

        # Populate Monospace Text Console
        report_text = reports.generate_range_report_text(start_str, end_str, label)
        self.txt_report.delete("1.0", tk.END)
        self.txt_report.insert(tk.END, report_text)

        # Fetch subs and leaves
        subs = substitution.get_substitutions_by_date_range(start_str, end_str) or []
        leaves = substitution.get_leave_summary_by_range(start_str, end_str) or []
        teachers_involved = len(set(s["substitute_teacher_id"] for s in subs))

        # Update KPI Cards
        if hasattr(self, "_kpi_val_abs"):
            self._kpi_val_abs.config(text=f"{len(leaves)} Staff")
            self._kpi_val_subs.config(text=f"{len(subs)} Slots")
            self._kpi_val_cov.config(text="100%" if (subs or not leaves) else "0%")
            self._kpi_val_staff.config(text=f"{teachers_involved} Teachers")

        # Populate Structured Treeview Grid
        if hasattr(self, "rpt_tree"):
            for item in self.rpt_tree.get_children():
                self.rpt_tree.delete(item)

            if subs:
                subs_sorted = list(subs)
                try:
                    subs_sorted.sort(key=lambda x: (str(x.get("sub_date", "")), int(x.get("period", 0))))
                except Exception:
                    pass

                for idx, s in enumerate(subs_sorted):
                    p_num = s.get("period", 1)
                    timing = config.PERIOD_TIMINGS.get(p_num, "")
                    p_str = f"P{p_num}: {timing}" if timing else f"Period {p_num}"
                    c_str = f"Class {s.get('class_name', '')}-{s.get('division', '')}"
                    abs_str = s.get('absent_teacher_name', 'Faculty')
                    sub_str = s.get('substitute_teacher_name', 'Faculty')

                    row_tag = "even_row" if idx % 2 == 0 else "odd_row"
                    ack_str = "✔ Confirmed" if s.get("teacher_confirmed") else "⏳ Awaiting Ack"
                    self.rpt_tree.insert("", tk.END, values=(
                        p_str, c_str, s.get("subject", ""), abs_str, sub_str, "✔ CONFIRMED", ack_str
                    ), tags=(row_tag, "confirmed_tag"))
            else:
                self.rpt_tree.insert("", tk.END, values=(
                    "—", "All Classes", "Regular Classes", "0 Staff Absent", "Fully Manned", "✔ ALL CLEAR", "✔ ON SCHEDULE"
                ), tags=("confirmed_tag",))

    def save_report_txt(self):
        start_str, end_str, label = self._get_report_date_range()
        mode = self._rpt_mode.get()
        safe_label = label.replace(" ", "_").replace("—", "").replace("/", "-").strip("_")
        filepath = filedialog.asksaveasfilename(
            defaultextension=".txt",
            filetypes=[("Text Files", "*.txt"), ("All Files", "*.*")],
            initialfile=f"Report_{safe_label}.txt",
            title="Save Report as Text"
        )
        if filepath:
            try:
                report_text = reports.generate_range_report_text(start_str, end_str, label)
                with open(filepath, "w", encoding="utf-8") as f:
                    f.write(report_text)
                messagebox.showinfo("Saved", f"Report saved to:\n{filepath}", parent=self)
            except Exception as e:
                messagebox.showerror("Error", str(e), parent=self)

    def save_report_csv(self):
        start_str, end_str, label = self._get_report_date_range()
        safe_label = label.replace(" ", "_").replace("—", "").replace("/", "-").strip("_")
        filepath = filedialog.asksaveasfilename(
            defaultextension=".pdf",
            filetypes=[
                ("PDF Document (*.pdf)", "*.pdf"),
                ("Excel Spreadsheet (*.xlsx)", "*.xlsx"),
                ("A4 CSV File (*.csv)", "*.csv"),
                ("All Files", "*.*")
            ],
            initialfile=f"Report_{safe_label}.pdf",
            title="Export Official A4 Substitution Report (PDF / Excel / CSV)"
        )
        if filepath:
            if filepath.lower().endswith(".pdf"):
                success, msg = reports.export_range_report_pdf(start_str, end_str, filepath)
            elif filepath.lower().endswith(".xlsx"):
                success, msg = reports.export_range_report_excel(start_str, end_str, filepath)
            else:
                success, msg = reports.export_range_report_csv(start_str, end_str, filepath)
            if success:
                messagebox.showinfo("Export Successful", msg, parent=self)
            else:
                messagebox.showerror("Export Failed", msg, parent=self)

    # =========================================================================
    # 6. MASTER SEARCH MODULE
    # =========================================================================
    def show_search_tab(self):
        self.highlight_nav("SEARCH")
        self.clear_content()

        lbl_title = tk.Label(self.content_frame, text="🔍 Omni-Search & Global Directory Lookup", font=config.FONT_TITLE, fg=config.COLOR_TEXT_MAIN, bg=config.COLOR_BG_LIGHT)
        lbl_title.pack(anchor=tk.W, pady=(0, 2))
        lbl_sub = tk.Label(self.content_frame, text="Instant search across all teachers, classes, subjects, rooms, and assignments", font=config.FONT_SMALL, fg=config.COLOR_TEXT_MUTED, bg=config.COLOR_BG_LIGHT)
        lbl_sub.pack(anchor=tk.W, pady=(0, 10))

        search_card = tk.Frame(self.content_frame, bg=config.COLOR_CARD_BG, bd=1, relief=tk.SOLID, highlightbackground=config.COLOR_CARD_BORDER, highlightthickness=1, padx=15, pady=12)
        search_card.pack(fill=tk.X, pady=(0, 12))

        lbl_by = tk.Label(search_card, text="Search By:", font=config.FONT_BODY_BOLD, bg=config.COLOR_CARD_BG)
        lbl_by.pack(side=tk.LEFT, padx=5)

        self.cmb_search_cat = ttk.Combobox(search_card, values=["Teacher Name / ID", "Subject", "Class & Division / Section"], font=config.FONT_BODY, state="readonly", width=24)
        self.cmb_search_cat.set("Teacher Name / ID")
        self.cmb_search_cat.pack(side=tk.LEFT, padx=5)

        lbl_q = tk.Label(search_card, text="Keyword:", font=config.FONT_BODY_BOLD, bg=config.COLOR_CARD_BG)
        lbl_q.pack(side=tk.LEFT, padx=(15, 5))

        self.ent_master_search = PlaceholderEntry(search_card, placeholder="🔍 Enter search keyword...", font=config.FONT_BODY, width=28)
        self.ent_master_search.pack(side=tk.LEFT, padx=5)
        self.ent_master_search.bind("<Return>", lambda e: self.perform_master_search())

        btn_search = Button(search_card, text="🔍 Run Search", font=config.FONT_BODY_BOLD, bg=config.COLOR_SECONDARY, fg="white", bd=0, command=self.perform_master_search)
        btn_search.pack(side=tk.LEFT, padx=15, ipady=3)

        res_frame = tk.Frame(self.content_frame, bg=config.COLOR_CARD_BG, bd=1, relief=tk.SOLID, highlightbackground=config.COLOR_CARD_BORDER, highlightthickness=1, padx=10, pady=10)
        res_frame.pack(fill=tk.BOTH, expand=True)

        cols_search = ("col1", "col2", "col3", "col4", "col5")
        self.search_tree = ttk.Treeview(res_frame, columns=cols_search, show="headings")

        self.search_tree.heading("col1", text="Field 1")
        self.search_tree.heading("col2", text="Field 2")
        self.search_tree.heading("col3", text="Field 3")
        self.search_tree.heading("col4", text="Field 4")
        self.search_tree.heading("col5", text="Field 5")

        scrollbar_y = ttk.Scrollbar(res_frame, orient=tk.VERTICAL, command=self.search_tree.yview)
        scrollbar_x = ttk.Scrollbar(res_frame, orient=tk.HORIZONTAL, command=self.search_tree.xview)
        self.search_tree.configure(yscrollcommand=scrollbar_y.set, xscrollcommand=scrollbar_x.set)
        scrollbar_y.pack(side=tk.RIGHT, fill=tk.Y)
        scrollbar_x.pack(side=tk.BOTTOM, fill=tk.X)
        self.search_tree.pack(fill=tk.BOTH, expand=True)

    def perform_master_search(self):
        cat = self.cmb_search_cat.get()
        kw = self.ent_master_search.get().strip()

        for row in self.search_tree.get_children():
            self.search_tree.delete(row)

        if not kw:
            messagebox.showwarning("Input Warning", "Please enter a search keyword.", parent=self)
            return

        if cat == "Teacher Name / ID":
            self.search_tree.heading("col1", text="Teacher ID")
            self.search_tree.heading("col2", text="Teacher Name")
            self.search_tree.heading("col3", text="Subject")
            self.search_tree.heading("col4", text="Username")
            self.search_tree.heading("col5", text="Status")

            rows = database.fetch_all("SELECT * FROM teachers WHERE teacher_id LIKE %s OR name LIKE %s ORDER BY teacher_id ASC", (f"%{kw}%", f"%{kw}%"))
            for r in rows:
                self.search_tree.insert("", tk.END, values=(r["teacher_id"], r["name"], r["subject"], r["username"], r["status"]))

        elif cat == "Subject":
            self.search_tree.heading("col1", text="Teacher ID")
            self.search_tree.heading("col2", text="Teacher Name")
            self.search_tree.heading("col3", text="Subject")
            self.search_tree.heading("col4", text="Day")
            self.search_tree.heading("col5", text="Class Scheduled")

            kw_clean = kw.lower().strip()
            rows = database.fetch_all(
                "SELECT t.*, tr.name as tname FROM timetable t JOIN teachers tr ON t.teacher_id = tr.teacher_id WHERE LOWER(t.subject) LIKE %s OR LOWER(tr.subject) LIKE %s",
                (f"%{kw_clean}%", f"%{kw_clean}%")
            )
            for r in rows:
                self.search_tree.insert("", tk.END, values=(r["teacher_id"], r["tname"], r["subject"], r["day"], f"Class {r['class_name']}-{r['division']} (Period {r['period']})"))

        elif "Class" in cat:
            self.search_tree.heading("col1", text="Class-Div")
            self.search_tree.heading("col2", text="Day")
            self.search_tree.heading("col3", text="Period")
            self.search_tree.heading("col4", text="Subject")
            self.search_tree.heading("col5", text="Assigned Teacher")

            rows = database.fetch_all(
                "SELECT t.*, tr.name as tname FROM timetable t JOIN teachers tr ON t.teacher_id = tr.teacher_id WHERE CONCAT(t.class_name, t.division) LIKE %s OR t.class_name LIKE %s",
                (f"%{kw}%", f"%{kw}%")
            )
            for r in rows:
                self.search_tree.insert("", tk.END, values=(f"{r['class_name']}-{r['division']}", r["day"], r["period"], r["subject"], f"{r['teacher_id']} - {r['tname']}"))
