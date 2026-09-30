import tkinter as tk
from tkinter import ttk, messagebox
import config
from config import Button, setup_ttk_styles, PlaceholderEntry, SCHOOL_NAME, FONT_FAMILY
import database

class LoginScreen(tk.Tk):
    def __init__(self, on_login_success_callback):
        super().__init__()
        setup_ttk_styles(self)
        self.title(f"{SCHOOL_NAME} - Login")
        self.configure(bg=config.COLOR_BG_LIGHT)
        self.on_login_success = on_login_success_callback

        # Responsive adaptive sizing: fits 1366x768, 1280x720, 1920x1080, and scaled displays
        config.setup_adaptive_window(
            self,
            base_width=460,
            base_height=520,
            min_width=380,
            min_height=420,
            allow_resize=True,
            auto_maximize_compact=False
        )

        # Build UI Components
        self.create_widgets()

    def center_window(self):
        config.setup_adaptive_window(self, 460, 520, min_width=380, min_height=420, allow_resize=True)

    def create_widgets(self):
        # Outer Canvas: Subtle off-white background with vertical & horizontal centering
        canvas_bg = config.COLOR_BG_LIGHT  # #F8FAFC
        self.configure(bg=canvas_bg)

        # Center Container that holds the floating auth card
        center_wrapper = tk.Frame(self, bg=canvas_bg)
        center_wrapper.place(relx=0.5, rely=0.5, anchor="center")

        # Soft shadow simulation layer (1px offset subtle border)
        shadow_frame = tk.Frame(
            center_wrapper,
            bg="#E2E8F0",
            bd=1,
            relief=tk.SOLID
        )
        shadow_frame.pack(padx=8, pady=8)

        # Main Elevated Authentication Card (Clean White, 1px border, 400px width)
        card = tk.Frame(
            shadow_frame,
            bg="#FFFFFF",
            bd=1,
            relief=tk.SOLID,
            highlightbackground="#E2E8F0",
            highlightthickness=1,
            padx=28,
            pady=26
        )
        card.pack()

        # 1. School Brand Badge Pill (Top Center)
        brand_row = tk.Frame(card, bg="#FFFFFF")
        brand_row.pack(pady=(0, 6))

        lbl_badge = tk.Label(
            brand_row,
            text="🏫 GOOD SHEPHERD'S CENTRAL SCHOOL",
            font=(config.FONT_FAMILY, 8, "bold"),
            fg="#64748B",
            bg="#F1F5F9",
            padx=10,
            pady=3
        )
        lbl_badge.pack()

        # 2. Card Header & Subtitle
        lbl_title = tk.Label(
            card,
            text="Sign In to Your Account",
            font=(config.FONT_FAMILY, 15, "bold"),
            fg="#0F172A",
            bg="#FFFFFF"
        )
        lbl_title.pack(pady=(4, 2))

        lbl_sub = tk.Label(
            card,
            text="Select your role and enter credentials to continue",
            font=(config.FONT_FAMILY, 9),
            fg="#64748B",
            bg="#FFFFFF"
        )
        lbl_sub.pack(pady=(0, 14))

        # 3. Role Selector: Unified Segmented Pill Control [ Admin | Teacher | Principal ]
        self.selected_role_var = tk.StringVar(value="ADMIN")

        pill_container = tk.Frame(
            card,
            bg="#F1F5F9",
            bd=1,
            relief=tk.SOLID,
            highlightbackground="#E2E8F0",
            highlightthickness=1,
            padx=3,
            pady=3
        )
        pill_container.pack(fill=tk.X, pady=(0, 14))

        self.role_pills = {}
        roles = [
            ("Admin", "ADMIN"),
            ("Teacher", "TEACHER"),
            ("Principal", "HOD / PRINCIPAL")
        ]

        def select_role_pill(role_code):
            self.selected_role_var.set(role_code)
            for r_code, btn in self.role_pills.items():
                if r_code == role_code:
                    btn.config(
                        bg="#0F172A",
                        fg="#FFFFFF",
                        relief=tk.FLAT
                    )
                else:
                    btn.config(
                        bg="#F1F5F9",
                        fg="#64748B",
                        relief=tk.FLAT
                    )
            if role_code == "TEACHER":
                self.ent_user.placeholder = "e.g. T026 or username"
            else:
                self.ent_user.placeholder = "e.g. admin or username"

        for label_txt, r_code in roles:
            is_active = (r_code == "ADMIN")
            btn = Button(
                pill_container,
                text=label_txt,
                font=(config.FONT_FAMILY, 9, "bold" if is_active else "normal"),
                bg="#0F172A" if is_active else "#F1F5F9",
                fg="#FFFFFF" if is_active else "#64748B",
                bd=0,
                cursor="hand2",
                padx=12,
                pady=4,
                command=lambda rc=r_code: select_role_pill(rc)
            )
            btn.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=1)
            self.role_pills[r_code] = btn

        # 4. Form Inputs (Stacked Medium Labels & Flat Softly Rounded Inputs)
        lbl_user = tk.Label(
            card,
            text="Username or Staff ID",
            font=(config.FONT_FAMILY, 9, "bold"),
            fg="#334155",
            bg="#FFFFFF"
        )
        lbl_user.pack(anchor=tk.W, pady=(0, 3))

        self.ent_user = PlaceholderEntry(
            card,
            placeholder="e.g. admin or T001",
            font=(config.FONT_FAMILY, 10),
            bg="#FFFFFF",
            highlightbackground="#CBD5E1",
            highlightcolor=config.COLOR_SECONDARY
        )
        self.ent_user.pack(fill=tk.X, ipady=5, pady=(0, 10))
        self.ent_user.focus()

        lbl_pass = tk.Label(
            card,
            text="Password",
            font=(config.FONT_FAMILY, 9, "bold"),
            fg="#334155",
            bg="#FFFFFF"
        )
        lbl_pass.pack(anchor=tk.W, pady=(0, 3))

        self.ent_pass = PlaceholderEntry(
            card,
            placeholder="Enter your password",
            is_password=True,
            font=(config.FONT_FAMILY, 10),
            bg="#FFFFFF",
            highlightbackground="#CBD5E1",
            highlightcolor=config.COLOR_SECONDARY
        )
        self.ent_pass.pack(fill=tk.X, ipady=5, pady=(0, 14))

        # Enter key triggers sign in
        self.ent_pass.bind("<Return>", lambda event: self.handle_login())
        self.ent_user.bind("<Return>", lambda event: self.handle_login())

        # 5. Prominent Full-Width Solid Primary Submit Button
        btn_login = Button(
            card,
            text="Sign In  →",
            font=(config.FONT_FAMILY, 10, "bold"),
            bg=config.COLOR_SECONDARY,
            fg="#FFFFFF",
            activebackground="#1D4ED8",
            activeforeground="#FFFFFF",
            bd=0,
            cursor="hand2",
            command=self.handle_login
        )
        btn_login.pack(fill=tk.X, ipady=6, pady=(0, 12))

        # 6. Quick Demo Autofill Bar
        quick_frame = tk.Frame(card, bg="#FFFFFF")
        quick_frame.pack(fill=tk.X, pady=(0, 10))

        lbl_quick = tk.Label(
            quick_frame,
            text="Quick Demo:",
            font=(config.FONT_FAMILY, 8),
            fg="#94A3B8",
            bg="#FFFFFF"
        )
        lbl_quick.pack(side=tk.LEFT)

        def quick_fill(u, p, r):
            select_role_pill(r)
            self.ent_user.delete(0, tk.END)
            self.ent_user.insert(0, u)
            self.ent_pass.delete(0, tk.END)
            self.ent_pass.insert(0, p)

        btn_q_admin = Button(
            quick_frame,
            text="Admin",
            font=(config.FONT_FAMILY, 8, "bold"),
            bg="#F1F5F9",
            fg="#334155",
            bd=0,
            cursor="hand2",
            padx=6,
            pady=2,
            command=lambda: quick_fill("admin", "admin123", "ADMIN")
        )
        btn_q_admin.pack(side=tk.LEFT, padx=3)

        btn_q_teach = Button(
            quick_frame,
            text="Teacher",
            font=(config.FONT_FAMILY, 8, "bold"),
            bg="#F1F5F9",
            fg="#334155",
            bd=0,
            cursor="hand2",
            padx=6,
            pady=2,
            command=lambda: quick_fill("merline", "Merline@123", "TEACHER")
        )
        btn_q_teach.pack(side=tk.LEFT, padx=3)

        btn_q_hod = Button(
            quick_frame,
            text="Principal",
            font=(config.FONT_FAMILY, 8, "bold"),
            bg="#F1F5F9",
            fg="#334155",
            bd=0,
            cursor="hand2",
            padx=6,
            pady=2,
            command=lambda: quick_fill("principal", "principal123", "HOD / PRINCIPAL")
        )
        btn_q_hod.pack(side=tk.LEFT, padx=3)

        # 7. Discreet Minimalist Supplementary Link (Bottom)
        btn_db_settings = Button(
            card,
            text="⚙ MySQL Database Settings",
            font=(config.FONT_FAMILY, 8),
            fg="#94A3B8",
            bg="#FFFFFF",
            activeforeground="#475569",
            activebackground="#FFFFFF",
            bd=0,
            cursor="hand2",
            command=self.open_db_settings_dialog
        )
        btn_db_settings.pack()


    def handle_login(self):
        username = self.ent_user.get().strip()
        password = self.ent_pass.get().strip()
        selected_role = self.selected_role_var.get()

        if not username or not password:
            messagebox.showwarning("Input Error", "Please enter both Username and Password.", parent=self)
            return

        # Query users table
        user = database.fetch_one(
            "SELECT * FROM users WHERE username = %s AND password = %s",
            (username, password)
        )

        if not user:
            # Also check teachers table directly by username or teacher_id if logging in as teacher
            teacher = database.fetch_one(
                "SELECT * FROM teachers WHERE (username = %s OR teacher_id = %s) AND password = %s",
                (username, username, password)
            )
            if teacher and "TEACHER" in selected_role:
                user = {
                    "user_id": 0,
                    "username": teacher["username"],
                    "password": teacher["password"],
                    "role": "TEACHER",
                    "teacher_id": teacher["teacher_id"]
                }

        if not user:
            messagebox.showerror("Login Failed", "Invalid Username or Password. Please try again.", parent=self)
            return

        # Role mismatch validation
        mapped_role = "HOD" if "HOD" in selected_role else selected_role
        if user["role"] != mapped_role and user["role"] != "ADMIN":
            messagebox.showwarning("Role Mismatch", f"User '{username}' is registered as {user['role']}. Please select the correct role.", parent=self)
            return

        # Success - destroy login and trigger callback
        user_info = {
            "user_id": user["user_id"],
            "username": user["username"],
            "role": user["role"],
            "teacher_id": user.get("teacher_id")
        }
        self.destroy()
        self.on_login_success(user_info)

    def open_db_settings_dialog(self):
        """Open DB configuration popup."""
        dlg = tk.Toplevel(self)
        dlg.title("MySQL Connection Settings")
        dlg.configure(bg=config.COLOR_BG_LIGHT)
        dlg.transient(self)
        dlg.grab_set()

        config.setup_adaptive_window(dlg, base_width=420, base_height=420, min_width=360, min_height=360, allow_resize=True)

        cfg = config.get_db_config()

        lbl_head = tk.Label(dlg, text="MySQL Database Settings", font=config.FONT_HEADER, fg=config.COLOR_PRIMARY)
        lbl_head.pack(pady=15)

        fields = [
            ("Host:", "host", cfg["host"]),
            ("Port:", "port", str(cfg["port"])),
            ("Username:", "user", cfg["user"]),
            ("Password:", "password", cfg["password"]),
            ("Database Name:", "database", cfg["database"])
        ]

        entries = {}

        for label_text, key, val in fields:
            frm = tk.Frame(dlg)
            frm.pack(fill=tk.X, padx=30, pady=5)
            lbl = tk.Label(frm, text=label_text, font=config.FONT_BODY_BOLD, width=15, anchor="w")
            lbl.pack(side=tk.LEFT)
            ent = PlaceholderEntry(frm, placeholder=f"Enter {label_text.replace(':', '')}", is_password=(key == "password"), font=config.FONT_BODY)
            ent.insert(0, val)
            ent.pack(side=tk.RIGHT, fill=tk.X, expand=True)
            entries[key] = ent

        def save_and_test():
            new_cfg = {
                "host": entries["host"].get().strip(),
                "port": int(entries["port"].get().strip() or 3306),
                "user": entries["user"].get().strip(),
                "password": entries["password"].get().strip(),
                "database": entries["database"].get().strip()
            }
            config.save_db_config(new_cfg)
            success, msg = database.init_database()
            if success:
                messagebox.showinfo("Success", "Database connection successful and initialized!", parent=dlg)
                dlg.destroy()
            else:
                messagebox.showerror("Connection Failed", f"Could not connect to MySQL:\n{msg}", parent=dlg)

        btn_save = Button(dlg, text="Save & Test Connection", font=config.FONT_BODY_BOLD, bg=config.COLOR_SECONDARY, fg="white", bd=0, command=save_and_test)
        btn_save.pack(pady=20, ipadx=10, ipady=5)
