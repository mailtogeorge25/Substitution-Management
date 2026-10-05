import sys
import tkinter as tk
from tkinter import messagebox
import database
from login import LoginScreen
from admin import AdminDashboard
from teacher import TeacherDashboard
from hod import HODDashboard

class ApplicationManager:
    def __init__(self):
        self.current_window = None

    def start(self):
        """Initialize database and launch login window."""
        # Attempt database initialization
        db_success, db_msg = database.init_database()
        if not db_success:
            print(f"Database Warning: {db_msg}")
            # Note: App will still open login screen where user can configure DB settings

        self.show_login()

    def show_login(self):
        """Displays the Login Screen."""
        if self.current_window:
            try:
                self.current_window.destroy()
            except Exception:
                pass

        self.current_window = LoginScreen(on_login_success_callback=self.on_login_success)
        self.current_window.mainloop()

    def on_login_success(self, user_info):
        """Routes user to appropriate dashboard based on role."""
        role = user_info.get("role", "ADMIN").upper()

        if role == "ADMIN":
            self.current_window = AdminDashboard(user_info, on_logout=self.show_login)
        elif role in ("HOD", "PRINCIPAL"):
            self.current_window = HODDashboard(user_info, on_logout=self.show_login)
        elif role == "TEACHER":
            self.current_window = TeacherDashboard(user_info, on_logout=self.show_login)
        else:
            messagebox.showerror("Role Error", f"Unknown user role: {role}")
            self.show_login()
            return

        self.current_window.mainloop()

def main():
    app = ApplicationManager()
    app.start()

if __name__ == "__main__":
    main()
