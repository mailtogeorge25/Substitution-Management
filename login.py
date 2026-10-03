import os
import tkinter as tk
from tkinter import ttk, messagebox
import config
from config import setup_ttk_styles, SCHOOL_NAME, FONT_FAMILY, COLOR_PRIMARY, COLOR_SECONDARY, COLOR_TEXT_MAIN, COLOR_TEXT_MUTED
import database

try:
    from PIL import Image
    HAS_PIL = True
except ImportError:
    HAS_PIL = False

if config.HAS_CUSTOMTKINTER:
    import customtkinter as ctk

class LoginScreen(config.BaseWindow):
    def __init__(self, on_login_success_callback):
        super().__init__()
        setup_ttk_styles(self)
        self.title(f"{SCHOOL_NAME} - Substitution Management System")
        self.on_login_success = on_login_success_callback

        # Set appearance to clean airy canvas
        if config.HAS_CUSTOMTKINTER:
            self.configure(fg_color="#EDF4FD")
        else:
            self.configure(bg="#EDF4FD")

        # Responsive adaptive sizing (16:10 ratio like modern laptops)
        config.setup_adaptive_window(
            self,
            base_width=1040,
            base_height=650,
            min_width=920,
            min_height=580,
            allow_resize=True,
            auto_maximize_compact=False
        )

        # State Variables
        self.selected_role_var = tk.StringVar(value="ADMIN")
        self.remember_me_var = tk.BooleanVar(value=True)
        self.show_password_var = False
        self.role_pills = {}

        # Build UI Components
        self.create_widgets()

    def center_window(self):
        config.setup_adaptive_window(self, 1040, 650, min_width=920, min_height=580, allow_resize=True)

    def create_widgets(self):
        # ─────────────────────────────────────────────────────────────
        # 1. TOP NAVIGATION BAR (Deep Royal Blue #1E3A8A)
        # ─────────────────────────────────────────────────────────────
        if config.HAS_CUSTOMTKINTER:
            top_bar = ctk.CTkFrame(self, fg_color="#1E3A8A", height=56, corner_radius=0)
            top_bar.pack(fill="x", side="top")
            top_bar.pack_propagate(False)

            # Left Brand in top bar
            left_nav = ctk.CTkFrame(top_bar, fg_color="transparent")
            left_nav.pack(side="left", padx=20, pady=6)

            logo_path = os.path.join(os.path.dirname(__file__), "assets", "school_logo_white.png")
            if HAS_PIL and os.path.exists(logo_path):
                try:
                    logo_img = ctk.CTkImage(Image.open(logo_path), size=(36, 28))
                    lbl_logo = ctk.CTkLabel(left_nav, image=logo_img, text="")
                    lbl_logo.pack(side="left", padx=(0, 10))
                except Exception:
                    pass

            titles_box = ctk.CTkFrame(left_nav, fg_color="transparent")
            titles_box.pack(side="left")

            lbl_h1 = ctk.CTkLabel(
                titles_box,
                text="Good Shepherd's Central School",
                font=ctk.CTkFont(family=FONT_FAMILY, size=14, weight="bold"),
                text_color="#FFFFFF"
            )
            lbl_h1.pack(anchor="w")

            lbl_h2 = ctk.CTkLabel(
                titles_box,
                text="Substitution Management System",
                font=ctk.CTkFont(family=FONT_FAMILY, size=9),
                text_color="#BFDBFE"
            )
            lbl_h2.pack(anchor="w")

            # Right Tagline in top bar
            tagline = ctk.CTkLabel(
                top_bar,
                text="Better Planning  •  Smoother Classes  •  Brighter Futures",
                font=ctk.CTkFont(family=FONT_FAMILY, size=11, slant="italic"),
                text_color="#DBEAFE"
            )
            tagline.pack(side="right", padx=24)

            # ─────────────────────────────────────────────────────────────
            # 2. BOTTOM FOOTER BAR (Clean Light Slate #EDF4FD)
            # ─────────────────────────────────────────────────────────────
            footer = ctk.CTkFrame(self, fg_color="#EDF4FD", height=38, corner_radius=0)
            footer.pack(fill="x", side="bottom")
            footer.pack_propagate(False)

            foot_lbl = ctk.CTkLabel(
                footer,
                text="🏛  Good Shepherd's Central School    |    E D U C A T I O N   •   C H A R A C T E R   •   E X C E L L E N C E",
                font=ctk.CTkFont(family=FONT_FAMILY, size=8, weight="bold"),
                text_color="#64748B"
            )
            foot_lbl.pack(pady=8)

            # ─────────────────────────────────────────────────────────────
            # 3. MAIN BODY CONTAINER (3 Columns: Features | Card | Campus)
            # ─────────────────────────────────────────────────────────────
            body = ctk.CTkFrame(self, fg_color="transparent")
            body.pack(fill="both", expand=True, padx=20, pady=6)

            # --- LEFT COLUMN: Feature Highlights ---
            left_col = ctk.CTkFrame(body, fg_color="transparent", width=250)
            left_col.pack(side="left", fill="y", padx=(10, 15), pady=16)
            left_col.pack_propagate(False)

            features = [
                ("📅", "#DBEAFE", "#2563EB", "Easy Substitution", "Manage teacher absences\nand substitutions effortlessly."),
                ("👥", "#D1FAE5", "#059669", "Role Based Access", "Secure login for Admin,\nTeachers and Staff."),
                ("🕒", "#EDE9FE", "#7C3AED", "Real Time Updates", "Get instant notifications\nand updates."),
                ("🛡️", "#FEE2E2", "#DC2626", "Reliable & Secure", "Your data, always protected.")
            ]

            for icon, bg_col, fg_col, title, desc in features:
                row = ctk.CTkFrame(left_col, fg_color="transparent")
                row.pack(fill="x", pady=12)

                badge = ctk.CTkFrame(row, fg_color=bg_col, width=38, height=38, corner_radius=19)
                badge.pack(side="left", padx=(0, 10))
                badge.pack_propagate(False)

                lbl_ic = ctk.CTkLabel(badge, text=icon, font=ctk.CTkFont(size=14))
                lbl_ic.pack(expand=True)

                tb = ctk.CTkFrame(row, fg_color="transparent")
                tb.pack(side="left", fill="x", expand=True)

                ctk.CTkLabel(
                    tb,
                    text=title,
                    font=ctk.CTkFont(family=FONT_FAMILY, size=11, weight="bold"),
                    text_color="#0F172A"
                ).pack(anchor="w")

                ctk.CTkLabel(
                    tb,
                    text=desc,
                    font=ctk.CTkFont(family=FONT_FAMILY, size=8),
                    text_color="#64748B",
                    justify="left"
                ).pack(anchor="w")

            # --- CENTER COLUMN: Elevated White Login Card ---
            card = ctk.CTkFrame(
                body,
                fg_color="#FFFFFF",
                corner_radius=18,
                border_width=1,
                border_color="#E2E8F0",
                width=420
            )
            card.pack(side="left", fill="y", padx=15, pady=6)
            card.pack_propagate(False)

            # School Emblem in Card
            emblem_path = os.path.join(os.path.dirname(__file__), "assets", "school_emblem_blue.png")
            if HAS_PIL and os.path.exists(emblem_path):
                try:
                    emblem_img = ctk.CTkImage(Image.open(emblem_path), size=(44, 38))
                    lbl_emb = ctk.CTkLabel(card, image=emblem_img, text="")
                    lbl_emb.pack(pady=(12, 2))
                except Exception:
                    pass

            ctk.CTkLabel(
                card,
                text="GOOD SHEPHERD'S",
                font=ctk.CTkFont(family=FONT_FAMILY, size=12, weight="bold"),
                text_color="#1E3A8A"
            ).pack()

            ctk.CTkLabel(
                card,
                text="CENTRAL SCHOOL",
                font=ctk.CTkFont(family=FONT_FAMILY, size=12, weight="bold"),
                text_color="#1E3A8A"
            ).pack()

            ctk.CTkLabel(
                card,
                text="S U B S T I T U T I O N   M A N A G E M E N T   S Y S T E M",
                font=ctk.CTkFont(family=FONT_FAMILY, size=7, weight="bold"),
                text_color="#3B82F6"
            ).pack(pady=(1, 6))

            ctk.CTkLabel(
                card,
                text="Welcome Back!",
                font=ctk.CTkFont(family=FONT_FAMILY, size=16, weight="bold"),
                text_color="#0F172A"
            ).pack(pady=(0, 1))

            ctk.CTkLabel(
                card,
                text="Sign in to your account to continue",
                font=ctk.CTkFont(family=FONT_FAMILY, size=8),
                text_color="#64748B"
            ).pack(pady=(0, 8))

            # Role Selector Pill: [ Admin | Teacher | Principal ]
            pill_container = ctk.CTkFrame(
                card,
                fg_color="#F1F5F9",
                corner_radius=8,
                border_width=1,
                border_color="#E2E8F0",
                height=34
            )
            pill_container.pack(fill="x", padx=28, pady=(0, 10))
            pill_container.pack_propagate(False)

            roles = [
                ("👤 Admin", "ADMIN"),
                ("🎓 Teacher", "TEACHER"),
                ("👤 Principal", "HOD / PRINCIPAL")
            ]

            def select_role(role_code):
                self.selected_role_var.set(role_code)
                for r_code, btn in self.role_pills.items():
                    if r_code == role_code:
                        btn.configure(fg_color="#2563EB", text_color="#FFFFFF")
                    else:
                        btn.configure(fg_color="transparent", text_color="#64748B")

                if role_code == "TEACHER":
                    self.ent_user.configure(placeholder_text="👤  e.g. T026 or username")
                else:
                    self.ent_user.configure(placeholder_text="👤  e.g. admin or username")

            for label_txt, r_code in roles:
                is_active = (r_code == "ADMIN")
                btn = ctk.CTkButton(
                    pill_container,
                    text=label_txt,
                    font=ctk.CTkFont(family=FONT_FAMILY, size=9, weight="bold" if is_active else "normal"),
                    fg_color="#2563EB" if is_active else "transparent",
                    text_color="#FFFFFF" if is_active else "#64748B",
                    hover_color="#1D4ED8" if is_active else "#E2E8F0",
                    corner_radius=6,
                    height=26,
                    width=0,
                    command=lambda rc=r_code: select_role(rc)
                )
                btn.pack(side="left", fill="x", expand=True, padx=2, pady=3)
                self.role_pills[r_code] = btn

            # Username Input
            form_box = ctk.CTkFrame(card, fg_color="transparent")
            form_box.pack(fill="x", padx=28)

            self.ent_user = ctk.CTkEntry(
                form_box,
                placeholder_text="👤  Username or Staff ID",
                font=ctk.CTkFont(family=FONT_FAMILY, size=10),
                height=36,
                corner_radius=8,
                border_width=1,
                border_color="#CBD5E1",
                fg_color="#FFFFFF",
                text_color="#0F172A"
            )
            self.ent_user.pack(fill="x", pady=(0, 8))
            self.ent_user.focus()

            # Password Input + Eye Visibility Toggle
            pass_row = ctk.CTkFrame(form_box, fg_color="transparent")
            pass_row.pack(fill="x", pady=(0, 6))

            self.ent_pass = ctk.CTkEntry(
                pass_row,
                placeholder_text="🔒  Password",
                show="•",
                font=ctk.CTkFont(family=FONT_FAMILY, size=10),
                height=36,
                corner_radius=8,
                border_width=1,
                border_color="#CBD5E1",
                fg_color="#FFFFFF",
                text_color="#0F172A"
            )
            self.ent_pass.pack(side="left", fill="x", expand=True)

            def toggle_password_visibility():
                self.show_password_var = not self.show_password_var
                if self.show_password_var:
                    self.ent_pass.configure(show="")
                    btn_eye.configure(text="🔒")
                else:
                    self.ent_pass.configure(show="•")
                    btn_eye.configure(text="👁")

            btn_eye = ctk.CTkButton(
                pass_row,
                text="👁",
                font=ctk.CTkFont(family=FONT_FAMILY, size=11),
                width=32,
                height=36,
                corner_radius=8,
                fg_color="#F1F5F9",
                hover_color="#E2E8F0",
                text_color="#64748B",
                command=toggle_password_visibility
            )
            btn_eye.pack(side="right", padx=(4, 0))

            # Remember me & Forgot password row
            opts_row = ctk.CTkFrame(form_box, fg_color="transparent")
            opts_row.pack(fill="x", pady=(2, 10))

            chk_remember = ctk.CTkCheckBox(
                opts_row,
                text="Remember me",
                variable=self.remember_me_var,
                font=ctk.CTkFont(family=FONT_FAMILY, size=9),
                text_color="#64748B",
                checkbox_width=16,
                checkbox_height=16,
                corner_radius=4,
                border_width=1,
                border_color="#CBD5E1",
                fg_color="#2563EB"
            )
            chk_remember.pack(side="left")

            def on_forgot_password():
                messagebox.showinfo(
                    "Password Assistance",
                    "For security reasons, teacher and staff account passwords are reset by the School Administrator or HOD.\n\nPlease contact the school administration office.",
                    parent=self
                )

            btn_forgot = ctk.CTkButton(
                opts_row,
                text="Forgot Password?",
                font=ctk.CTkFont(family=FONT_FAMILY, size=9),
                text_color="#2563EB",
                hover_color="#FFFFFF",
                fg_color="transparent",
                width=0,
                height=18,
                command=on_forgot_password
            )
            btn_forgot.pack(side="right")

            # Sign In Button
            btn_login = ctk.CTkButton(
                form_box,
                text="→  Sign In",
                font=ctk.CTkFont(family=FONT_FAMILY, size=11, weight="bold"),
                height=38,
                corner_radius=8,
                fg_color="#2563EB",
                hover_color="#1D4ED8",
                text_color="#FFFFFF",
                command=self.handle_login
            )
            btn_login.pack(fill="x", pady=(0, 8))

            # Bind Enter key to submit
            self.ent_user.bind("<Return>", lambda e: self.handle_login())
            self.ent_pass.bind("<Return>", lambda e: self.handle_login())

            # Subtle OR Divider
            div_row = ctk.CTkFrame(form_box, fg_color="transparent")
            div_row.pack(fill="x", pady=(2, 8))

            ctk.CTkFrame(div_row, fg_color="#E2E8F0", height=1).pack(side="left", fill="x", expand=True)
            ctk.CTkLabel(div_row, text="OR", font=ctk.CTkFont(family=FONT_FAMILY, size=7, weight="bold"), text_color="#94A3B8").pack(side="left", padx=8)
            ctk.CTkFrame(div_row, fg_color="#E2E8F0", height=1).pack(side="left", fill="x", expand=True)

            # Database Settings Button
            btn_db = ctk.CTkButton(
                form_box,
                text="🗄  MySQL Database Settings",
                font=ctk.CTkFont(family=FONT_FAMILY, size=9, weight="bold"),
                height=32,
                corner_radius=8,
                fg_color="#FFFFFF",
                hover_color="#F8FAFC",
                text_color="#2563EB",
                border_width=1,
                border_color="#CBD5E1",
                command=self.open_db_settings_dialog
            )
            btn_db.pack(fill="x", pady=(0, 6))

            # --- RIGHT COLUMN: School Campus Building Photo ---
            right_col = ctk.CTkFrame(body, fg_color="transparent", width=310)
            right_col.pack(side="right", fill="both", expand=True, padx=(10, 5), pady=6)

            building_path = os.path.join(os.path.dirname(__file__), "assets", "school_building.jpg")
            if HAS_PIL and os.path.exists(building_path):
                try:
                    bld_img = ctk.CTkImage(Image.open(building_path), size=(300, 480))
                    lbl_bld = ctk.CTkLabel(right_col, image=bld_img, text="", corner_radius=16)
                    lbl_bld.pack(expand=True)
                except Exception:
                    pass

        else:
            # Fallback for standard Tkinter if CustomTkinter is absent
            center_wrapper = tk.Frame(self, bg="#EDF4FD")
            center_wrapper.place(relx=0.5, rely=0.5, anchor="center")

            card = tk.Frame(center_wrapper, bg="#FFFFFF", bd=1, relief=tk.SOLID, padx=28, pady=24)
            card.pack()

            tk.Label(card, text="GOOD SHEPHERD'S CENTRAL SCHOOL", font=config.FONT_HEADER, fg=COLOR_PRIMARY, bg="#FFFFFF").pack()
            tk.Label(card, text="Welcome Back!", font=config.FONT_TITLE, fg=COLOR_PRIMARY, bg="#FFFFFF").pack(pady=(8, 2))

            self.ent_user = config.PlaceholderEntry(card, placeholder="Username", font=config.FONT_BODY)
            self.ent_user.pack(fill=tk.X, pady=8)
            self.ent_pass = config.PlaceholderEntry(card, placeholder="Password", is_password=True, font=config.FONT_BODY)
            self.ent_pass.pack(fill=tk.X, pady=8)

            btn_sub = config.Button(card, text="Sign In", bg=COLOR_SECONDARY, fg="white", command=self.handle_login)
            btn_sub.pack(fill=tk.X, pady=10)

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
        dlg = config.BaseToplevel(self)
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
            ent = config.PlaceholderEntry(frm, placeholder=f"Enter {label_text.replace(':', '')}", is_password=(key == "password"), font=config.FONT_BODY)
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

        btn_save = config.Button(dlg, text="Save & Test Connection", font=config.FONT_BODY_BOLD, bg=config.COLOR_SECONDARY, fg="white", bd=0, command=save_and_test)
        btn_save.pack(pady=20, ipadx=10, ipady=5)
