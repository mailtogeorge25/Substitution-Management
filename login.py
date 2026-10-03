import os
import tkinter as tk
from tkinter import ttk, messagebox
import config
from config import setup_ttk_styles, SCHOOL_NAME, FONT_FAMILY
import database

try:
    from PIL import Image, ImageDraw
    HAS_PIL = True
except ImportError:
    HAS_PIL = False

if config.HAS_CUSTOMTKINTER:
    import customtkinter as ctk

# Color Palette specified by design requirements
COLOR_NAV_BG = "#1E4F91"       # Deep Navy Header (#1E4F91 / #164A8A)
COLOR_CANVAS_BG = "#F4F9FF"    # Very light blue background (#F4F9FF)
COLOR_PRIMARY_BLUE = "#1769E0" # Primary CTA Blue (#1769E0)
COLOR_TEXT_MAIN = "#12315B"    # Dark text / Navy (#12315B)
COLOR_TEXT_MUTED = "#607A9A"   # Muted secondary text (#607A9A)
COLOR_CARD_BORDER = "#DCE6F2"  # Subtle card border tone
COLOR_WHITE = "#FFFFFF"

class LoginScreen(config.BaseWindow):
    def __init__(self, on_login_success_callback):
        super().__init__()
        setup_ttk_styles(self)
        self.title("Good Shepherd's Central School - Substitution Management System")
        self.on_login_success = on_login_success_callback

        # Set main background
        if config.HAS_CUSTOMTKINTER:
            self.configure(fg_color=COLOR_CANVAS_BG)
        else:
            self.configure(bg=COLOR_CANVAS_BG)

        # Responsive adaptive sizing: fits 1080x660, 1366x768, 1920x1080
        config.setup_adaptive_window(
            self,
            base_width=1080,
            base_height=660,
            min_width=940,
            min_height=580,
            allow_resize=True,
            auto_maximize_compact=False
        )

        # State Variables
        self.selected_role_var = tk.StringVar(value="ADMIN")
        self.remember_me_var = tk.BooleanVar(value=True)
        self.show_password_var = False
        self.role_pills = {}

        # Prepare rounded photo asset if PIL is available
        self._ensure_rounded_photo()

        # Build UI Components
        self.create_widgets()

    def _ensure_rounded_photo(self):
        """Generates a polished anti-aliased rounded school photo if missing."""
        if not HAS_PIL:
            return
        base_dir = os.path.dirname(__file__)
        rounded_path = os.path.join(base_dir, "assets", "school_photo_rounded.png")
        if os.path.exists(rounded_path):
            return

        # Check source photo candidates
        src_candidates = [
            os.path.join(base_dir, "assets", "school_photo.jpg"),
            os.path.join(base_dir, "assets", "school_building.jpg"),
        ]
        src_path = next((p for p in src_candidates if os.path.exists(p)), None)
        if not src_path:
            return

        try:
            im = Image.open(src_path).convert("RGBA")
            target_w, target_h = 360, 480
            src_w, src_h = im.size
            scale = max(target_w / src_w, target_h / src_h)
            new_w, new_h = int(src_w * scale), int(src_h * scale)
            im = im.resize((new_w, new_h), Image.Resampling.LANCZOS)
            left = (new_w - target_w) // 2
            top = (new_h - target_h) // 2
            im = im.crop((left, top, left + target_w, top + target_h))

            mask = Image.new("L", (target_w, target_h), 0)
            draw = ImageDraw.Draw(mask)
            draw.rounded_rectangle((0, 0, target_w, target_h), radius=20, fill=255)

            rounded = Image.new("RGBA", (target_w, target_h), (0, 0, 0, 0))
            rounded.paste(im, (0, 0), mask=mask)
            rounded.save(rounded_path, format="PNG")
        except Exception:
            pass

    def center_window(self):
        config.setup_adaptive_window(self, 1080, 660, min_width=940, min_height=580, allow_resize=True)

    def create_widgets(self):
        base_dir = os.path.dirname(__file__)

        # ─────────────────────────────────────────────────────────────
        # 1. TOP HEADER: Dark Royal-Blue (#1E4F91 / #164A8A)
        # ─────────────────────────────────────────────────────────────
        if config.HAS_CUSTOMTKINTER:
            top_bar = ctk.CTkFrame(self, fg_color=COLOR_NAV_BG, height=56, corner_radius=0)
            top_bar.pack(fill="x", side="top")
            top_bar.pack_propagate(False)

            # Left side: Logo + Text
            left_nav = ctk.CTkFrame(top_bar, fg_color="transparent")
            left_nav.pack(side="left", padx=24, pady=6)

            logo_path = os.path.join(base_dir, "assets", "school_logo_white.png")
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

            # Right side: Tagline
            tagline = ctk.CTkLabel(
                top_bar,
                text="Better Planning  •  Smoother Classes  •  Brighter Futures",
                font=ctk.CTkFont(family=FONT_FAMILY, size=11, slant="italic"),
                text_color="#DBEAFE"
            )
            tagline.pack(side="right", padx=28)

            # ─────────────────────────────────────────────────────────────
            # 2. BOTTOM FOOTER BAR
            # ─────────────────────────────────────────────────────────────
            footer = ctk.CTkFrame(self, fg_color=COLOR_CANVAS_BG, height=44, corner_radius=0)
            footer.pack(fill="x", side="bottom")
            footer.pack_propagate(False)

            foot_inner = ctk.CTkFrame(footer, fg_color="transparent")
            foot_inner.pack(expand=True)

            # Line 1: ──── [crest] Good Shepherd's Central School ────
            foot_top_row = ctk.CTkFrame(foot_inner, fg_color="transparent")
            foot_top_row.pack(pady=(4, 1))

            ctk.CTkFrame(foot_top_row, fg_color="#CBD5E1", height=1, width=70).pack(side="left", padx=(0, 10))

            crest_path = os.path.join(base_dir, "assets", "footer_crest.png")
            if HAS_PIL and os.path.exists(crest_path):
                try:
                    crest_img = ctk.CTkImage(Image.open(crest_path), size=(18, 18))
                    lbl_cr = ctk.CTkLabel(foot_top_row, image=crest_img, text="")
                    lbl_cr.pack(side="left", padx=(0, 6))
                except Exception:
                    pass

            ctk.CTkLabel(
                foot_top_row,
                text="Good Shepherd's Central School",
                font=ctk.CTkFont(family=FONT_FAMILY, size=9, weight="bold"),
                text_color=COLOR_TEXT_MUTED
            ).pack(side="left")

            ctk.CTkFrame(foot_top_row, fg_color="#CBD5E1", height=1, width=70).pack(side="left", padx=(10, 0))

            # Line 2: EDUCATION  •  CHARACTER  •  EXCELLENCE
            ctk.CTkLabel(
                foot_inner,
                text="E D U C A T I O N   •   C H A R A C T E R   •   E X C E L L E N C E",
                font=ctk.CTkFont(family=FONT_FAMILY, size=7, weight="bold"),
                text_color="#94A3B8"
            ).pack(pady=(0, 4))

            # ─────────────────────────────────────────────────────────────
            # 3. MAIN BODY AREA
            # ─────────────────────────────────────────────────────────────
            body = ctk.CTkFrame(self, fg_color="transparent")
            body.pack(fill="both", expand=True)

            # --- RIGHT SIDE: School Campus Photograph (~35% of screen) ---
            photo_candidates = [
                os.path.join(base_dir, "assets", "ref_school_photo_rounded.png"),
                os.path.join(base_dir, "assets", "school_photo_rounded.png"),
                os.path.join(base_dir, "assets", "ref_school_photo.png"),
                os.path.join(base_dir, "assets", "school_photo.jpg"),
            ]
            photo_file = next((p for p in photo_candidates if os.path.exists(p)), None)
            if HAS_PIL and photo_file:
                try:
                    bld_img = ctk.CTkImage(Image.open(photo_file), size=(344, 516))
                    lbl_bld = ctk.CTkLabel(body, image=bld_img, text="", corner_radius=20)
                    lbl_bld.place(relx=1.0, rely=0.5, anchor="e", x=0)
                except Exception:
                    pass

            # --- LEFT SIDE: 4 Feature Highlights ---
            left_col = ctk.CTkFrame(body, fg_color="transparent", width=285, height=520)
            left_col.place(x=15, y=10)
            left_col.pack_propagate(False)

            features = [
                (os.path.join(base_dir, "assets", "badge_calendar.png"), "Easy Substitution", "Manage teacher absences\nand substitutions effortlessly."),
                (os.path.join(base_dir, "assets", "badge_people.png"), "Role Based Access", "Secure login for Admin,\nTeachers and Staff."),
                (os.path.join(base_dir, "assets", "badge_clock.png"), "Real Time Updates", "Get instant notifications\nand updates."),
                (os.path.join(base_dir, "assets", "badge_shield.png"), "Reliable & Secure", "Your data, always protected.")
            ]

            for badge_img_path, title, desc in features:
                row = ctk.CTkFrame(left_col, fg_color="transparent")
                row.pack(fill="x", pady=9)

                if HAS_PIL and os.path.exists(badge_img_path):
                    try:
                        b_img = ctk.CTkImage(Image.open(badge_img_path), size=(44, 44))
                        ctk.CTkLabel(row, image=b_img, text="").pack(side="left", padx=(0, 10))
                    except Exception:
                        pass

                tb = ctk.CTkFrame(row, fg_color="transparent")
                tb.pack(side="left", fill="x", expand=True)

                ctk.CTkLabel(
                    tb,
                    text=title,
                    font=ctk.CTkFont(family=FONT_FAMILY, size=11, weight="bold"),
                    text_color=COLOR_TEXT_MAIN
                ).pack(anchor="w")

                ctk.CTkLabel(
                    tb,
                    text=desc,
                    font=ctk.CTkFont(family=FONT_FAMILY, size=8),
                    text_color=COLOR_TEXT_MUTED,
                    justify="left"
                ).pack(anchor="w")

            # Decorative botanical leaf / curved accent in bottom-left
            deco_path = os.path.join(base_dir, "assets", "deco_wave_leaf.png")
            if HAS_PIL and os.path.exists(deco_path):
                try:
                    deco_img = ctk.CTkImage(Image.open(deco_path), size=(130, 150))
                    lbl_deco = ctk.CTkLabel(left_col, image=deco_img, text="")
                    lbl_deco.pack(side="bottom", anchor="sw", padx=0, pady=0)
                except Exception:
                    pass

            # --- CENTER: White Floating Login Card ---
            card = ctk.CTkFrame(
                body,
                fg_color=COLOR_WHITE,
                corner_radius=20,
                border_width=1,
                border_color=COLOR_CARD_BORDER,
                width=380,
                height=490
            )
            card.place(relx=0.5, rely=0.5, anchor="center")
            card.pack_propagate(False)

            # School Emblem in Card
            emblem_path = os.path.join(base_dir, "assets", "school_emblem_blue.png")
            if HAS_PIL and os.path.exists(emblem_path):
                try:
                    emblem_img = ctk.CTkImage(Image.open(emblem_path), size=(42, 38))
                    lbl_emb = ctk.CTkLabel(card, image=emblem_img, text="")
                    lbl_emb.pack(pady=(10, 2))
                except Exception:
                    pass

            ctk.CTkLabel(
                card,
                text="GOOD SHEPHERD'S",
                font=ctk.CTkFont(family=FONT_FAMILY, size=12, weight="bold"),
                text_color=COLOR_NAV_BG
            ).pack()

            ctk.CTkLabel(
                card,
                text="CENTRAL SCHOOL",
                font=ctk.CTkFont(family=FONT_FAMILY, size=12, weight="bold"),
                text_color=COLOR_NAV_BG
            ).pack()

            ctk.CTkLabel(
                card,
                text="S U B S T I T U T I O N   M A N A G E M E N T   S Y S T E M",
                font=ctk.CTkFont(family=FONT_FAMILY, size=7, weight="bold"),
                text_color=COLOR_PRIMARY_BLUE
            ).pack(pady=(1, 5))

            ctk.CTkLabel(
                card,
                text="Welcome Back!",
                font=ctk.CTkFont(family=FONT_FAMILY, size=16, weight="bold"),
                text_color=COLOR_TEXT_MAIN
            ).pack(pady=(0, 1))

            ctk.CTkLabel(
                card,
                text="Sign in to your account to continue",
                font=ctk.CTkFont(family=FONT_FAMILY, size=8),
                text_color=COLOR_TEXT_MUTED
            ).pack(pady=(0, 6))

            # Role Selector Pill: [ Admin | Teacher | Principal ]
            pill_container = ctk.CTkFrame(
                card,
                fg_color="#F1F5F9",
                corner_radius=8,
                border_width=1,
                border_color="#E2E8F0",
                height=34
            )
            pill_container.pack(fill="x", padx=24, pady=(0, 8))
            pill_container.pack_propagate(False)

            roles = [
                ("Admin", "ADMIN"),
                ("Teacher", "TEACHER"),
                ("Principal", "HOD / PRINCIPAL")
            ]

            def select_role(role_code):
                self.selected_role_var.set(role_code)
                for r_code, btn in self.role_pills.items():
                    if r_code == role_code:
                        btn.configure(
                            fg_color=COLOR_PRIMARY_BLUE,
                            text_color=COLOR_WHITE,
                            font=ctk.CTkFont(family=FONT_FAMILY, size=9, weight="bold")
                        )
                    else:
                        btn.configure(
                            fg_color="transparent",
                            text_color=COLOR_TEXT_MUTED,
                            font=ctk.CTkFont(family=FONT_FAMILY, size=9, weight="normal")
                        )

                if role_code == "TEACHER":
                    self.ent_user.configure(placeholder_text="👤  e.g. T026 or username")
                else:
                    self.ent_user.configure(placeholder_text="👤  Username or Staff ID")

            for idx, (label_txt, r_code) in enumerate(roles):
                if idx == 2:
                    # Subtle vertical separator line between Teacher and Principal
                    ctk.CTkFrame(pill_container, fg_color="#CBD5E1", width=1, height=18).pack(side="left", pady=8)

                is_active = (r_code == "ADMIN")
                btn = ctk.CTkButton(
                    pill_container,
                    text=label_txt,
                    font=ctk.CTkFont(family=FONT_FAMILY, size=9, weight="bold" if is_active else "normal"),
                    fg_color=COLOR_PRIMARY_BLUE if is_active else "transparent",
                    text_color=COLOR_WHITE if is_active else COLOR_TEXT_MUTED,
                    hover_color="#1256BC" if is_active else "#E2E8F0",
                    corner_radius=6,
                    height=26,
                    width=0,
                    command=lambda rc=r_code: select_role(rc)
                )
                btn.pack(side="left", fill="x", expand=True, padx=2, pady=3)
                self.role_pills[r_code] = btn

            # Form box for inputs and buttons
            form_box = ctk.CTkFrame(card, fg_color="transparent")
            form_box.pack(fill="x", padx=24)

            # Username Input (Do NOT call .focus() so placeholder stays visible on startup)
            self.ent_user = ctk.CTkEntry(
                form_box,
                placeholder_text="👤  Username or Staff ID",
                font=ctk.CTkFont(family=FONT_FAMILY, size=9),
                height=36,
                corner_radius=8,
                border_width=1,
                border_color="#CBD5E1",
                fg_color=COLOR_WHITE,
                text_color=COLOR_TEXT_MAIN
            )
            self.ent_user.pack(fill="x", pady=(0, 6))

            # Password Input + Eye Visibility Toggle
            pass_row = ctk.CTkFrame(form_box, fg_color="transparent")
            pass_row.pack(fill="x", pady=(0, 5))

            self.ent_pass = ctk.CTkEntry(
                pass_row,
                placeholder_text="🔒  Password",
                show="•",
                font=ctk.CTkFont(family=FONT_FAMILY, size=9),
                height=36,
                corner_radius=8,
                border_width=1,
                border_color="#CBD5E1",
                fg_color=COLOR_WHITE,
                text_color=COLOR_TEXT_MAIN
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
                text_color=COLOR_TEXT_MUTED,
                command=toggle_password_visibility
            )
            btn_eye.pack(side="right", padx=(4, 0))

            # Remember me & Forgot Password row
            opts_row = ctk.CTkFrame(form_box, fg_color="transparent")
            opts_row.pack(fill="x", pady=(2, 8))

            chk_remember = ctk.CTkCheckBox(
                opts_row,
                text="Remember me",
                variable=self.remember_me_var,
                font=ctk.CTkFont(family=FONT_FAMILY, size=8),
                text_color=COLOR_TEXT_MUTED,
                checkbox_width=15,
                checkbox_height=15,
                corner_radius=4,
                border_width=1,
                border_color="#CBD5E1",
                fg_color=COLOR_PRIMARY_BLUE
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
                font=ctk.CTkFont(family=FONT_FAMILY, size=8),
                text_color=COLOR_PRIMARY_BLUE,
                hover_color=COLOR_WHITE,
                fg_color="transparent",
                width=0,
                height=18,
                command=on_forgot_password
            )
            btn_forgot.pack(side="right")

            # Sign In Button (Uses existing authentication)
            btn_login = ctk.CTkButton(
                form_box,
                text="→  Sign In",
                font=ctk.CTkFont(family=FONT_FAMILY, size=11, weight="bold"),
                height=38,
                corner_radius=8,
                fg_color=COLOR_PRIMARY_BLUE,
                hover_color="#1256BC",
                text_color=COLOR_WHITE,
                command=self.handle_login
            )
            btn_login.pack(fill="x", pady=(0, 6))

            # Enter key triggers login
            self.ent_user.bind("<Return>", lambda e: self.handle_login())
            self.ent_pass.bind("<Return>", lambda e: self.handle_login())

            # Divider: ────────────  OR  ────────────
            div_row = ctk.CTkFrame(form_box, fg_color="transparent")
            div_row.pack(fill="x", pady=(2, 6))

            ctk.CTkFrame(div_row, fg_color="#E2E8F0", height=1).pack(side="left", fill="x", expand=True)
            ctk.CTkLabel(div_row, text="OR", font=ctk.CTkFont(family=FONT_FAMILY, size=7, weight="bold"), text_color="#94A3B8").pack(side="left", padx=8)
            ctk.CTkFrame(div_row, fg_color="#E2E8F0", height=1).pack(side="left", fill="x", expand=True)

            # MySQL Database Settings Button (Uses existing functionality)
            btn_db = ctk.CTkButton(
                form_box,
                text="🗄  MySQL Database Settings",
                font=ctk.CTkFont(family=FONT_FAMILY, size=8, weight="bold"),
                height=30,
                corner_radius=8,
                fg_color=COLOR_WHITE,
                hover_color="#F8FAFC",
                text_color=COLOR_PRIMARY_BLUE,
                border_width=1,
                border_color="#CBD5E1",
                command=self.open_db_settings_dialog
            )
            btn_db.pack(fill="x")

        else:
            # Fallback for standard Tkinter if CustomTkinter is absent
            center_wrapper = tk.Frame(self, bg=COLOR_CANVAS_BG)
            center_wrapper.place(relx=0.5, rely=0.5, anchor="center")

            card = tk.Frame(center_wrapper, bg=COLOR_WHITE, bd=1, relief=tk.SOLID, padx=28, pady=24)
            card.pack()

            tk.Label(card, text="GOOD SHEPHERD'S CENTRAL SCHOOL", font=config.FONT_HEADER, fg=COLOR_NAV_BG, bg=COLOR_WHITE).pack()
            tk.Label(card, text="Welcome Back!", font=config.FONT_TITLE, fg=COLOR_TEXT_MAIN, bg=COLOR_WHITE).pack(pady=(8, 2))

            self.ent_user = config.PlaceholderEntry(card, placeholder="Username", font=config.FONT_BODY)
            self.ent_user.pack(fill=tk.X, pady=8)
            self.ent_pass = config.PlaceholderEntry(card, placeholder="Password", is_password=True, font=config.FONT_BODY)
            self.ent_pass.pack(fill=tk.X, pady=8)

            btn_sub = config.Button(card, text="Sign In", bg=COLOR_PRIMARY_BLUE, fg="white", command=self.handle_login)
            btn_sub.pack(fill=tk.X, pady=10)

    # ─────────────────────────────────────────────────────────────
    # PRESERVED EXISTING AUTHENTICATION & DATABASE LOGIC
    # ─────────────────────────────────────────────────────────────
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

        lbl_head = tk.Label(dlg, text="MySQL Database Settings", font=config.FONT_HEADER, fg=COLOR_NAV_BG)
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

        btn_save = config.Button(dlg, text="Save & Test Connection", font=config.FONT_BODY_BOLD, bg=COLOR_PRIMARY_BLUE, fg="white", bd=0, command=save_and_test)
        btn_save.pack(pady=20, ipadx=10, ipady=5)
