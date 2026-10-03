import tkinter as tk
from tkinter import ttk, messagebox
import datetime
import config
from config import Button, setup_ttk_styles, PlaceholderEntry, SCHOOL_NAME, DatePickerEntry
import database
import timetable
import substitution
import leave

class TeacherDashboard(config.BaseWindow):
    def __init__(self, user_info, on_logout):
        super().__init__()
        setup_ttk_styles(self)
        self.user_info = user_info
        self.on_logout = on_logout
        self.teacher_id = user_info.get("teacher_id") or "T001"

        # Load Teacher Data
        self.teacher_data = database.fetch_one("SELECT * FROM teachers WHERE teacher_id = %s", (self.teacher_id,))
        if not self.teacher_data:
            self.teacher_data = {"teacher_id": self.teacher_id, "name": "Teacher", "subject": "General", "department": "General"}

        self.title(f"Teacher Dashboard - {self.teacher_data['name']}")
        self.configure(bg="#0F172A") # Dark theme frame

        # Responsive adaptive sizing: fits 1366x768, 1280x720, 1920x1080 and DPI scaled school systems
        config.setup_adaptive_window(
            self,
            base_width=980,
            base_height=650,
            min_width=750,
            min_height=460,
            allow_resize=True,
            auto_maximize_compact=True
        )

        self.create_mobile_shell()

    def center_window(self):
        config.setup_adaptive_window(self, 980, 650, min_width=750, min_height=460, allow_resize=True)

    def create_mobile_shell(self):
        # Emulated Modern Dashboard Shell Card
        shell = tk.Frame(self, bg=config.COLOR_BG_LIGHT, bd=1, relief=tk.SOLID, highlightbackground=config.COLOR_CARD_BORDER, highlightthickness=1)
        shell.pack(padx=12, pady=12, fill=tk.BOTH, expand=True)

        # Header Bar (Deep Slate Navy)
        header = tk.Frame(shell, bg=config.COLOR_PRIMARY, height=76)
        header.pack(fill=tk.X)
        header.pack_propagate(False)

        top_brand = tk.Frame(header, bg=config.COLOR_PRIMARY)
        top_brand.pack(side=tk.LEFT, padx=15, pady=12)

        lbl_crest = tk.Label(
            top_brand,
            text="🏫 GSCS",
            font=(config.FONT_FAMILY, 9, "bold"),
            fg="#38BDF8",
            bg="#1E293B",
            padx=8,
            pady=3
        )
        lbl_crest.pack(side=tk.LEFT, padx=(0, 10))

        title_col = tk.Frame(top_brand, bg=config.COLOR_PRIMARY)
        title_col.pack(side=tk.LEFT)

        lbl_school = tk.Label(
            title_col,
            text=SCHOOL_NAME,
            font=(config.FONT_FAMILY, 10, "bold"),
            fg="#FFFFFF",
            bg=config.COLOR_PRIMARY
        )
        lbl_school.pack(anchor=tk.W)

        lbl_welcome = tk.Label(
            title_col,
            text=f"Welcome, {self.teacher_data['name']} ({self.teacher_id}) • Staff Portal",
            font=(config.FONT_FAMILY, 9),
            fg="#94A3B8",
            bg=config.COLOR_PRIMARY
        )
        lbl_welcome.pack(anchor=tk.W)

        btn_logout = Button(
            header,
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
        btn_logout.pack(side=tk.RIGHT, padx=15, pady=16)

        # Date Control Bar
        ctrl_bar = tk.Frame(shell, bg=config.COLOR_CARD_BG, height=48, bd=1, relief=tk.SOLID, highlightbackground=config.COLOR_CARD_BORDER, highlightthickness=1)
        ctrl_bar.pack(fill=tk.X, padx=12, pady=(10, 4))

        lbl_date_tag = tk.Label(ctrl_bar, text="Selected Date:", font=config.FONT_BODY_BOLD, bg=config.COLOR_CARD_BG)
        lbl_date_tag.pack(side=tk.LEFT, padx=(12, 5), pady=8)

        self.ent_view_date = DatePickerEntry(ctrl_bar, font=config.FONT_BODY, width=12, on_date_change=lambda d: self.load_schedule())
        self.ent_view_date.insert(0, datetime.date.today().strftime("%Y-%m-%d"))
        self.ent_view_date.pack(side=tk.LEFT, padx=5, pady=8)

        btn_refresh = Button(ctrl_bar, text="🔄 Load Schedule", font=config.FONT_BODY_BOLD, bg=config.COLOR_SECONDARY, fg="white", bd=0, command=self.load_schedule)
        btn_refresh.pack(side=tk.LEFT, padx=10, pady=8)

        # Priority Class Selection Card (Teacher chooses ONE class they teach as priority)
        pri_card = tk.Frame(shell, bg=config.COLOR_CARD_BG, bd=1, relief=tk.SOLID, highlightbackground=config.COLOR_CARD_BORDER, highlightthickness=1)
        pri_card.pack(fill=tk.X, padx=12, pady=(4, 6))

        lbl_pri_title = tk.Label(
            pri_card,
            text="⭐ My Priority Class for Substitution:",
            font=config.FONT_BODY_BOLD,
            fg=config.COLOR_PRIMARY,
            bg=config.COLOR_CARD_BG
        )
        lbl_pri_title.pack(side=tk.LEFT, padx=(12, 6), pady=8)

        # Populate classes taught by this teacher
        self.taught_classes = substitution.get_classes_taught_by_teacher(self.teacher_id)
        pri_values = ["-- No Priority Class --"] + [f"Class {c['class_name']}-{c['division']}" for c in self.taught_classes]

        self.cmb_priority_class = ttk.Combobox(pri_card, values=pri_values, font=config.FONT_BODY, state="readonly", width=22)
        self.cmb_priority_class.pack(side=tk.LEFT, padx=5, pady=8)

        btn_save_pri = Button(
            pri_card,
            text="Save Priority Class",
            font=config.FONT_BODY_BOLD,
            bg=config.COLOR_ACCENT,
            fg="white",
            bd=0,
            command=self.save_priority_class
        )
        btn_save_pri.pack(side=tk.LEFT, padx=6, pady=8)

        btn_clear_pri = Button(
            pri_card,
            text="Clear",
            font=config.FONT_BODY,
            bg="#CBD5E1",
            fg=config.COLOR_TEXT_MAIN,
            bd=0,
            command=self.clear_priority_class
        )
        btn_clear_pri.pack(side=tk.LEFT, padx=3, pady=8)

        self.lbl_pri_status = tk.Label(
            pri_card,
            text="",
            font=config.FONT_SMALL,
            fg=config.COLOR_TEXT_MUTED,
            bg=config.COLOR_CARD_BG
        )
        self.lbl_pri_status.pack(side=tk.LEFT, padx=8, pady=8)

        # Main Body with proportional expansion for both tables
        body_frame = tk.Frame(shell, bg=config.COLOR_BG_LIGHT)
        body_frame.pack(fill=tk.BOTH, expand=True, padx=12, pady=(0, 10))

        # Section 1: Today's Regular Timetable
        sec1_frame = tk.Frame(body_frame, bg=config.COLOR_BG_LIGHT)
        sec1_frame.pack(fill=tk.BOTH, expand=True, pady=(0, 6))

        lbl_sec1 = tk.Label(sec1_frame, text="📅 MY SCHEDULE & PRIORITY CLASS STATUS", font=config.FONT_HEADER, fg=config.COLOR_PRIMARY, bg=config.COLOR_BG_LIGHT)
        lbl_sec1.pack(anchor=tk.W, pady=(2, 4))

        tree1_container = tk.Frame(sec1_frame, bg=config.COLOR_CARD_BG, bd=1, relief=tk.RIDGE)
        tree1_container.pack(fill=tk.BOTH, expand=True)

        cols_tt = ("period", "class", "subject", "room", "status", "priority")
        self.tt_tree = ttk.Treeview(tree1_container, columns=cols_tt, show="headings", height=5, selectmode="browse")

        self.tt_tree.heading("period", text="Period")
        self.tt_tree.heading("class", text="Class-Div")
        self.tt_tree.heading("subject", text="Subject")
        self.tt_tree.heading("room", text="Room")
        self.tt_tree.heading("status", text="Status")
        self.tt_tree.heading("priority", text="Substitution Priority")

        self.tt_tree.column("period", width=65, anchor="center")
        self.tt_tree.column("class", width=85, anchor="center")
        self.tt_tree.column("subject", width=160)
        self.tt_tree.column("room", width=100)
        self.tt_tree.column("status", width=110, anchor="center")
        self.tt_tree.column("priority", width=160, anchor="center")

        self.tt_tree.tag_configure("priority_tag", foreground="#B45309")
        self.tt_tree.tag_configure("normal_tag", foreground=config.COLOR_TEXT_MAIN)

        scrollbar_y1 = ttk.Scrollbar(tree1_container, orient=tk.VERTICAL, command=self.tt_tree.yview)
        scrollbar_x1 = ttk.Scrollbar(tree1_container, orient=tk.HORIZONTAL, command=self.tt_tree.xview)
        self.tt_tree.configure(yscrollcommand=scrollbar_y1.set, xscrollcommand=scrollbar_x1.set)
        scrollbar_y1.pack(side=tk.RIGHT, fill=tk.Y)
        scrollbar_x1.pack(side=tk.BOTTOM, fill=tk.X)
        self.tt_tree.pack(fill=tk.BOTH, expand=True)

        # Section 2: Substitution Duties Assigned
        sec2_frame = tk.Frame(body_frame, bg=config.COLOR_BG_LIGHT)
        sec2_frame.pack(fill=tk.BOTH, expand=True, pady=(4, 0))

        lbl_sec2 = tk.Label(sec2_frame, text="⚡ SUBSTITUTION DUTIES ASSIGNED TO ME", font=config.FONT_HEADER, fg=config.COLOR_ACCENT, bg=config.COLOR_BG_LIGHT)
        lbl_sec2.pack(anchor=tk.W, pady=(2, 4))

        tree2_container = tk.Frame(sec2_frame, bg=config.COLOR_CARD_BG, bd=1, relief=tk.RIDGE)
        tree2_container.pack(fill=tk.BOTH, expand=True)

        cols_sub = ("period", "class", "subject", "absent_teacher", "reason")
        self.sub_tree = ttk.Treeview(tree2_container, columns=cols_sub, show="headings", height=4)

        self.sub_tree.heading("period", text="Period")
        self.sub_tree.heading("class", text="Class")
        self.sub_tree.heading("subject", text="Subject")
        self.sub_tree.heading("absent_teacher", text="Absent Teacher")
        self.sub_tree.heading("reason", text="Assignment Note")

        self.sub_tree.column("period", width=70, anchor="center")
        self.sub_tree.column("class", width=90, anchor="center")
        self.sub_tree.column("subject", width=140)
        self.sub_tree.column("absent_teacher", width=160)
        self.sub_tree.column("reason", width=240)

        scrollbar_y2 = ttk.Scrollbar(tree2_container, orient=tk.VERTICAL, command=self.sub_tree.yview)
        scrollbar_x2 = ttk.Scrollbar(tree2_container, orient=tk.HORIZONTAL, command=self.sub_tree.xview)
        self.sub_tree.configure(yscrollcommand=scrollbar_y2.set, xscrollcommand=scrollbar_x2.set)
        scrollbar_y2.pack(side=tk.RIGHT, fill=tk.Y)
        scrollbar_x2.pack(side=tk.BOTTOM, fill=tk.X)
        self.sub_tree.pack(fill=tk.BOTH, expand=True)

        self.load_teacher_priority_selection()
        self.load_schedule()

    def load_teacher_priority_selection(self):
        pri = substitution.get_teacher_priority_class(self.teacher_id)
        if pri:
            val = f"Class {pri['class_name']}-{pri['division']}"
            self.cmb_priority_class.set(val)
            self.lbl_pri_status.config(
                text=f"✔ Active: You are prioritized to substitute {val} whenever they are free",
                fg="#059669"
            )
        else:
            self.cmb_priority_class.set("-- No Priority Class --")
            self.lbl_pri_status.config(
                text="No priority class set (standard substitution rules apply)",
                fg=config.COLOR_TEXT_MUTED
            )

    def save_priority_class(self):
        sel = self.cmb_priority_class.get()
        if not sel or sel.startswith("--"):
            self.clear_priority_class()
            return

        class_str = sel.replace("Class ", "").strip()
        parts = class_str.split("-")
        cname = parts[0]
        div = parts[1] if len(parts) > 1 else "A"

        success, msg = substitution.set_teacher_priority_class(self.teacher_id, cname, div)
        if success:
            messagebox.showinfo(
                "Priority Class Saved",
                f"Class {cname}-{div} is now set as your Priority Class!\n\nWhenever Class {cname}-{div} is free (due to an absent teacher) and you are free, you will be prioritized first to substitute them.",
                parent=self
            )
            self.load_teacher_priority_selection()
            self.load_schedule()
        else:
            messagebox.showerror("Error", msg, parent=self)

    def clear_priority_class(self):
        substitution.clear_teacher_priority_class(self.teacher_id)
        messagebox.showinfo("Priority Cleared", "Priority class cleared. Standard substitution rules will apply.", parent=self)
        self.load_teacher_priority_selection()
        self.load_schedule()

    def load_schedule(self):
        date_str = self.ent_view_date.get().strip()
        try:
            dt = datetime.datetime.strptime(date_str, "%Y-%m-%d")
            day_name = dt.strftime("%A")
        except ValueError:
            messagebox.showerror("Invalid Date", "Please enter date in YYYY-MM-DD format.", parent=self)
            return

        # Clear Trees
        for row in self.tt_tree.get_children():
            self.tt_tree.delete(row)
        for row in self.sub_tree.get_children():
            self.sub_tree.delete(row)

        # 1. Check if teacher is on leave today
        on_leave = leave.is_teacher_on_leave(self.teacher_id, date_str)

        # Fetch regular timetable entries for this day
        regular_slots = timetable.get_teacher_timetable(self.teacher_id, day_name)
        slot_map = {s["period"]: s for s in regular_slots}

        # Check teacher's active priority class
        pri_row = substitution.get_teacher_priority_class(self.teacher_id)
        pri_cname = pri_row["class_name"] if pri_row else None
        pri_div = pri_row["division"] if pri_row else None

        # Render 9 Periods
        for p in config.PERIODS:
            if p in slot_map:
                s = slot_map[p]
                status = "ON LEAVE" if on_leave else "Regular Class"

                is_pri = (pri_cname and s["class_name"] == pri_cname and s["division"] == pri_div)
                if is_pri:
                    pri_badge = "⭐ MY PRIORITY CLASS"
                    tag = "priority_tag"
                else:
                    pri_badge = "-"
                    tag = "normal_tag"

                self.tt_tree.insert("", tk.END, values=(
                    p, f"{s['class_name']}-{s['division']}", s["subject"], s["room_no"], status, pri_badge
                ), tags=(tag,))
            else:
                status = "ON LEAVE" if on_leave else "FREE PERIOD"
                self.tt_tree.insert("", tk.END, values=(
                    p, "-", "-", "-", status, "-"
                ), tags=("normal_tag",))

        # 2. Fetch Substitution Duties Assigned to this teacher
        assigned_subs = substitution.get_substitutions_by_teacher(self.teacher_id, date_str)
        if assigned_subs:
            for sub in assigned_subs:
                self.sub_tree.insert("", tk.END, values=(
                    sub["period"],
                    f"{sub['class_name']}-{sub['division']}",
                    sub["subject"],
                    sub["absent_teacher_name"],
                    sub["reason_assigned"] or "Covering Duty"
                ))
        else:
            self.sub_tree.insert("", tk.END, values=("-", "No Substitutions", "No substitution duties assigned for today", "-", "-"))

    def logout(self):
        if messagebox.askyesno("Logout", "Logout from Teacher Dashboard?", parent=self):
            self.destroy()
            self.on_logout()
