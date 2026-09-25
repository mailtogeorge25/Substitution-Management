import tkinter as tk
from tkinter import ttk, messagebox
import datetime
import config
from config import Button, setup_ttk_styles, PlaceholderEntry, SCHOOL_NAME
import database
import timetable
import substitution
import leave

class TeacherDashboard(tk.Tk):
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
        self.geometry("960x720")
        self.resizable(False, False)
        self.configure(bg="#0F172A") # Dark theme mimicking smartphone app UI frame

        self.center_window()
        self.create_mobile_shell()

    def center_window(self):
        self.update_idletasks()
        width = self.winfo_width()
        height = self.winfo_height()
        x = (self.winfo_screenwidth() // 2) - (width // 2)
        y = (self.winfo_screenheight() // 2) - (height // 2)
        self.geometry(f"{width}x{height}+{x}+{y}")

    def create_mobile_shell(self):
        # Emulated Mobile/Tablet Outer Shell Card
        shell = tk.Frame(self, bg=config.COLOR_BG_LIGHT, bd=2, relief=tk.RAISED)
        shell.pack(padx=20, pady=20, fill=tk.BOTH, expand=True)

        # Header Bar
        header = tk.Frame(shell, bg=config.COLOR_PRIMARY, height=90)
        header.pack(fill=tk.X)
        header.pack_propagate(False)

        lbl_school = tk.Label(
            header,
            text=SCHOOL_NAME,
            font=(config.FONT_FAMILY, 10, "bold"),
            fg=config.COLOR_SECONDARY,
            bg=config.COLOR_PRIMARY
        )
        lbl_school.pack(pady=(12, 2))

        lbl_welcome = tk.Label(
            header,
            text=f"Welcome, {self.teacher_data['name']} ({self.teacher_id})",
            font=(config.FONT_FAMILY, 13, "bold"),
            fg="white",
            bg=config.COLOR_PRIMARY
        )
        lbl_welcome.pack()

        btn_logout = Button(
            header,
            text="Logout",
            font=config.FONT_SMALL,
            bg=config.COLOR_DANGER,
            fg="white",
            bd=0,
            cursor="hand2",
            command=self.logout
        )
        btn_logout.place(relx=0.92, rely=0.3, anchor="center")

        # Date Control Bar
        ctrl_bar = tk.Frame(shell, bg=config.COLOR_CARD_BG, height=50, bd=1, relief=tk.RIDGE)
        ctrl_bar.pack(fill=tk.X, padx=15, pady=10)

        lbl_date_tag = tk.Label(ctrl_bar, text="Selected Date:", font=config.FONT_BODY_BOLD, bg=config.COLOR_CARD_BG)
        lbl_date_tag.pack(side=tk.LEFT, padx=(15, 5), pady=10)

        self.ent_view_date = PlaceholderEntry(ctrl_bar, placeholder="YYYY-MM-DD", font=config.FONT_BODY, width=14)
        self.ent_view_date.insert(0, datetime.date.today().strftime("%Y-%m-%d"))
        self.ent_view_date.pack(side=tk.LEFT, padx=5, pady=10)

        btn_refresh = Button(ctrl_bar, text="🔄 Load Schedule", font=config.FONT_BODY_BOLD, bg=config.COLOR_SECONDARY, fg="white", bd=0, command=self.load_schedule)
        btn_refresh.pack(side=tk.LEFT, padx=10, pady=10)

        btn_prioritize = Button(ctrl_bar, text="⭐ Prioritize Selected Class", font=config.FONT_BODY_BOLD, bg=config.COLOR_WARNING, fg="white", bd=0, command=self.open_prioritize_dialog)
        btn_prioritize.pack(side=tk.LEFT, padx=10, pady=10)

        # Main Scrollable Body
        body_frame = tk.Frame(shell, bg=config.COLOR_BG_LIGHT)
        body_frame.pack(fill=tk.BOTH, expand=True, padx=15, pady=(0, 15))

        # Section 1: Today's Regular Timetable
        lbl_sec1 = tk.Label(body_frame, text="📅 MY SCHEDULE & CLASS SUBSTITUTION PRIORITIES", font=config.FONT_HEADER, fg=config.COLOR_PRIMARY, bg=config.COLOR_BG_LIGHT)
        lbl_sec1.pack(anchor=tk.W, pady=(5, 5))

        cols_tt = ("period", "class", "subject", "room", "status", "priority", "instructions")
        self.tt_tree = ttk.Treeview(body_frame, columns=cols_tt, show="headings", height=8, selectmode="browse")

        self.tt_tree.heading("period", text="Period")
        self.tt_tree.heading("class", text="Class-Div")
        self.tt_tree.heading("subject", text="Subject")
        self.tt_tree.heading("room", text="Room")
        self.tt_tree.heading("status", text="Status")
        self.tt_tree.heading("priority", text="Sub Priority")
        self.tt_tree.heading("instructions", text="Substitute Topic / Notes")

        self.tt_tree.column("period", width=55, anchor="center")
        self.tt_tree.column("class", width=75, anchor="center")
        self.tt_tree.column("subject", width=140)
        self.tt_tree.column("room", width=85)
        self.tt_tree.column("status", width=95, anchor="center")
        self.tt_tree.column("priority", width=110, anchor="center")
        self.tt_tree.column("instructions", width=220)

        self.tt_tree.tag_configure("pri_urgent", foreground="#DC2626")
        self.tt_tree.tag_configure("pri_high", foreground="#D97706")
        self.tt_tree.tag_configure("pri_medium", foreground="#2563EB")
        self.tt_tree.tag_configure("pri_normal", foreground=config.COLOR_TEXT_MAIN)

        self.tt_tree.pack(fill=tk.X, pady=(0, 15))
        self.tt_tree.bind("<Double-1>", lambda e: self.open_prioritize_dialog())

        # Section 2: Substitution Duties Assigned
        lbl_sec2 = tk.Label(body_frame, text="⚡ SUBSTITUTION DUTIES ASSIGNED TO ME", font=config.FONT_HEADER, fg=config.COLOR_ACCENT, bg=config.COLOR_BG_LIGHT)
        lbl_sec2.pack(anchor=tk.W, pady=(5, 5))

        cols_sub = ("period", "class", "subject", "absent_teacher", "reason")
        self.sub_tree = ttk.Treeview(body_frame, columns=cols_sub, show="headings", height=5)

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

        self.sub_tree.pack(fill=tk.X)

        self.load_schedule()

    def open_prioritize_dialog(self):
        sel = self.tt_tree.selection()
        if not sel:
            messagebox.showinfo("Select Class", "Please select a scheduled class period from the table to set substitution priority.", parent=self)
            return

        item = self.tt_tree.item(sel[0])
        vals = item["values"]
        if not vals or vals[1] == "-":
            messagebox.showinfo("Invalid Selection", "Free periods cannot be prioritized. Please select a regular class.", parent=self)
            return

        period = int(vals[0])
        class_parts = str(vals[1]).split("-")
        class_name = class_parts[0]
        division = class_parts[1] if len(class_parts) > 1 else "A"
        subject = str(vals[2])

        date_str = self.ent_view_date.get().strip()
        try:
            dt = datetime.datetime.strptime(date_str, "%Y-%m-%d")
            day_name = dt.strftime("%A")
        except ValueError:
            messagebox.showerror("Invalid Date", "Please enter date in YYYY-MM-DD format first.", parent=self)
            return

        # Fetch current priority if any
        current_pri = substitution.get_class_substitution_priority(
            self.teacher_id, day_name, period, class_name, division, date_str
        )

        # Create Modal Window
        dlg = tk.Toplevel(self)
        dlg.title("⭐ Set Class Substitution Priority")
        dlg.geometry("500x470")
        dlg.resizable(False, False)
        dlg.configure(bg=config.COLOR_BG_LIGHT)
        dlg.transient(self)
        dlg.grab_set()

        # Center Dialog relative to self
        self.update_idletasks()
        dlg_x = self.winfo_x() + (self.winfo_width() // 2) - 250
        dlg_y = self.winfo_y() + (self.winfo_height() // 2) - 235
        dlg.geometry(f"500x470+{dlg_x}+{dlg_y}")

        # Header Frame
        hdr = tk.Frame(dlg, bg=config.COLOR_PRIMARY, height=70)
        hdr.pack(fill=tk.X)
        hdr.pack_propagate(False)

        lbl_h = tk.Label(hdr, text="⭐ CLASS SUBSTITUTION PRIORITY", font=config.FONT_HEADER, fg="white", bg=config.COLOR_PRIMARY)
        lbl_h.pack(pady=(12, 2))

        lbl_subh = tk.Label(hdr, text=f"Class {class_name}-{division} | Period {period} | {subject}", font=config.FONT_BODY, fg=config.COLOR_SIDEBAR_TEXT, bg=config.COLOR_PRIMARY)
        lbl_subh.pack()

        # Body Container Card
        card = tk.Frame(dlg, bg=config.COLOR_CARD_BG, bd=1, relief=tk.RIDGE, padx=20, pady=15)
        card.pack(fill=tk.BOTH, expand=True, padx=20, pady=15)

        # 1. Priority Level Dropdown
        lbl_p = tk.Label(card, text="Substitution Priority Tier:", font=config.FONT_BODY_BOLD, bg=config.COLOR_CARD_BG)
        lbl_p.pack(anchor=tk.W, pady=(0, 4))

        pri_options = [
            "⚡ URGENT (Immediate coverage essential / Examination)",
            "⭐ HIGH (Crucial syllabus / Board class / Lab session)",
            "MEDIUM (Standard lesson / Regular class)",
            "NORMAL (Standard / Low priority)"
        ]
        cmb_pri = ttk.Combobox(card, values=pri_options, font=config.FONT_BODY, state="readonly")
        
        default_idx = 1 # default to HIGH
        if current_pri:
            cur_lvl = current_pri["priority_level"].upper()
            if cur_lvl == "URGENT":
                default_idx = 0
            elif cur_lvl == "HIGH":
                default_idx = 1
            elif cur_lvl == "MEDIUM":
                default_idx = 2
            elif cur_lvl == "NORMAL":
                default_idx = 3
        cmb_pri.current(default_idx)
        cmb_pri.pack(fill=tk.X, pady=(0, 12))

        # 2. Substitute Instructions / Syllabus
        lbl_inst = tk.Label(card, text="Lesson Topic / Instructions for Substitute Teacher:", font=config.FONT_BODY_BOLD, bg=config.COLOR_CARD_BG)
        lbl_inst.pack(anchor=tk.W, pady=(0, 4))

        ent_inst = PlaceholderEntry(card, placeholder="e.g. Conduct Chapter 4 exercise 4.2 revision questions", font=config.FONT_BODY)
        if current_pri and current_pri.get("instructions"):
            ent_inst.insert(0, current_pri["instructions"])
        ent_inst.pack(fill=tk.X, pady=(0, 12))

        # 3. Scope Selection
        lbl_scope = tk.Label(card, text="Application Scope:", font=config.FONT_BODY_BOLD, bg=config.COLOR_CARD_BG)
        lbl_scope.pack(anchor=tk.W, pady=(0, 4))

        scope_var = tk.StringVar(value="DATE")
        rb_date = tk.Radiobutton(card, text=f"Apply for this specific date ({date_str}, {day_name})", variable=scope_var, value="DATE", bg=config.COLOR_CARD_BG, font=config.FONT_BODY)
        rb_date.pack(anchor=tk.W, pady=2)

        rb_recurring = tk.Radiobutton(card, text=f"Apply recurringly to all {day_name}s (Weekly Slot)", variable=scope_var, value="RECURRING", bg=config.COLOR_CARD_BG, font=config.FONT_BODY)
        rb_recurring.pack(anchor=tk.W, pady=2)

        # 4. Action Buttons
        btn_bar = tk.Frame(card, bg=config.COLOR_CARD_BG)
        btn_bar.pack(fill=tk.X, pady=(15, 0))

        def do_save():
            sel_text = cmb_pri.get()
            if "URGENT" in sel_text:
                lvl = "URGENT"
            elif "HIGH" in sel_text:
                lvl = "HIGH"
            elif "MEDIUM" in sel_text:
                lvl = "MEDIUM"
            else:
                lvl = "NORMAL"

            note = ent_inst.get().strip()
            target_date = date_str if scope_var.get() == "DATE" else None

            success, msg = substitution.set_class_substitution_priority(
                teacher_id=self.teacher_id,
                day=day_name,
                period=period,
                class_name=class_name,
                division=division,
                priority_level=lvl,
                instructions=note,
                sub_date=target_date
            )
            if success:
                messagebox.showinfo("Priority Saved", f"Class {class_name}-{division} (Period {period}) substitution priority updated to {lvl}!", parent=dlg)
                dlg.destroy()
                self.load_schedule()
            else:
                messagebox.showerror("Error", msg, parent=dlg)

        def do_reset():
            if messagebox.askyesno("Reset Priority", f"Reset substitution priority for Class {class_name}-{division} Period {period} to Normal?", parent=dlg):
                target_date = date_str if scope_var.get() == "DATE" else None
                substitution.clear_class_substitution_priority(
                    teacher_id=self.teacher_id,
                    day=day_name,
                    period=period,
                    class_name=class_name,
                    division=division,
                    sub_date=target_date
                )
                messagebox.showinfo("Reset", "Substitution priority reset to Normal.", parent=dlg)
                dlg.destroy()
                self.load_schedule()

        btn_save = Button(btn_bar, text="✔ Save Priority", font=config.FONT_BODY_BOLD, bg=config.COLOR_ACCENT, fg="white", bd=0, command=do_save)
        btn_save.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=4, ipady=5)

        if current_pri:
            btn_reset = Button(btn_bar, text="Reset to Normal", font=config.FONT_BODY, bg=config.COLOR_DANGER, fg="white", bd=0, command=do_reset)
            btn_reset.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=4, ipady=5)

        btn_cancel = Button(btn_bar, text="Cancel", font=config.FONT_BODY, bg="#CBD5E1", fg=config.COLOR_TEXT_MAIN, bd=0, command=dlg.destroy)
        btn_cancel.pack(side=tk.LEFT, padx=4, ipady=5)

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

        # Render 8 Periods
        for p in config.PERIODS:
            if p in slot_map:
                s = slot_map[p]
                status = "ON LEAVE" if on_leave else "Regular Class"

                pri = substitution.get_class_substitution_priority(
                    self.teacher_id, day_name, p, s["class_name"], s["division"], date_str
                )
                if pri:
                    pri_lvl = pri["priority_level"].upper()
                    if pri_lvl == "URGENT":
                        pri_badge = "⚡ URGENT"
                    elif pri_lvl == "HIGH":
                        pri_badge = "⭐ HIGH"
                    elif pri_lvl == "MEDIUM":
                        pri_badge = "MEDIUM"
                    else:
                        pri_badge = "Normal"
                    instr = pri.get("instructions", "") or "-"
                    tag = f"pri_{pri_lvl.lower()}"
                else:
                    pri_badge = "Normal"
                    instr = "-"
                    tag = "pri_normal"

                self.tt_tree.insert("", tk.END, values=(
                    p, f"{s['class_name']}-{s['division']}", s["subject"], s["room_no"], status, pri_badge, instr
                ), tags=(tag,))
            else:
                status = "ON LEAVE" if on_leave else "FREE PERIOD"
                self.tt_tree.insert("", tk.END, values=(
                    p, "-", "-", "-", status, "-", "-"
                ), tags=("pri_normal",))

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
