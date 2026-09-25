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
        self.geometry("850x700")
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
        shell.pack(padx=25, pady=25, fill=tk.BOTH, expand=True)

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
        btn_refresh.pack(side=tk.LEFT, padx=15, pady=10)

        # Main Scrollable Body
        body_frame = tk.Frame(shell, bg=config.COLOR_BG_LIGHT)
        body_frame.pack(fill=tk.BOTH, expand=True, padx=15, pady=(0, 15))

        # Section 1: Today's Regular Timetable
        lbl_sec1 = tk.Label(body_frame, text="📅 MY DAILY SCHEDULE & FREE PERIODS", font=config.FONT_HEADER, fg=config.COLOR_PRIMARY, bg=config.COLOR_BG_LIGHT)
        lbl_sec1.pack(anchor=tk.W, pady=(5, 5))

        cols_tt = ("period", "class", "subject", "room", "status")
        self.tt_tree = ttk.Treeview(body_frame, columns=cols_tt, show="headings", height=8)

        self.tt_tree.heading("period", text="Period")
        self.tt_tree.heading("class", text="Class-Div")
        self.tt_tree.heading("subject", text="Subject")
        self.tt_tree.heading("room", text="Room")
        self.tt_tree.heading("status", text="Status")

        self.tt_tree.column("period", width=70, anchor="center")
        self.tt_tree.column("class", width=90, anchor="center")
        self.tt_tree.column("subject", width=160)
        self.tt_tree.column("room", width=100)
        self.tt_tree.column("status", width=110, anchor="center")

        self.tt_tree.pack(fill=tk.X, pady=(0, 15))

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
        self.sub_tree.column("reason", width=200)

        self.sub_tree.pack(fill=tk.X)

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

        # Render 8 Periods
        for p in config.PERIODS:
            if p in slot_map:
                s = slot_map[p]
                status = "ON LEAVE" if on_leave else "Regular Class"
                self.tt_tree.insert("", tk.END, values=(
                    p, f"{s['class_name']}-{s['division']}", s["subject"], s["room_no"], status
                ))
            else:
                status = "ON LEAVE" if on_leave else "FREE PERIOD"
                self.tt_tree.insert("", tk.END, values=(
                    p, "-", "-", "-", status
                ))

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
