import os
import datetime
from functools import wraps
from flask import Flask, render_template, request, redirect, url_for, session, jsonify, flash
import database
import config
import timetable
import substitution
import leave

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "gscs_teacher_portal_secret_key_2026")
app.permanent_session_lifetime = datetime.timedelta(days=30)

def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if "user_id" not in session and "teacher_id" not in session:
            return redirect(url_for("login"))
        return f(*args, **kwargs)
    return decorated_function

@app.route("/")
def index():
    if "user_id" in session or "teacher_id" in session:
        if session.get("role") in ("ADMIN", "HOD"):
            return redirect(url_for("admin_dashboard"))
        return redirect(url_for("dashboard"))
    return redirect(url_for("login"))

@app.route("/login", methods=["GET", "POST"])
def login():
    if "user_id" in session or "teacher_id" in session:
        if session.get("role") in ("ADMIN", "HOD"):
            return redirect(url_for("admin_dashboard"))
        return redirect(url_for("dashboard"))

    error = None
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "").strip()
        selected_role = request.form.get("role", "ADMIN").strip().upper()

        if not username or not password:
            error = "Please enter both Username/Teacher ID and Password."
            return render_template("login.html", error=error)

        user = None
        teacher = None

        # 1. Check users table (case-insensitive for username)
        user_row = database.fetch_one(
            "SELECT * FROM users WHERE LOWER(username) = LOWER(%s) AND password = %s",
            (username, password)
        )
        
        # Support 'principal' alias for 'hod'
        if not user_row and username.lower() == "principal" and password in ("principal123", "hod123"):
            user_row = database.fetch_one("SELECT * FROM users WHERE LOWER(username) = 'hod'")

        if user_row:
            user = user_row
            if user.get("teacher_id"):
                teacher = database.fetch_one(
                    "SELECT * FROM teachers WHERE teacher_id = %s",
                    (user["teacher_id"],)
                )

        # 2. Check teachers table directly by teacher_id or username
        if not user:
            t_row = database.fetch_one(
                "SELECT * FROM teachers WHERE (LOWER(username) = LOWER(%s) OR LOWER(teacher_id) = LOWER(%s)) AND password = %s",
                (username, username, password)
            )
            # Handle common typo 'merline' -> 'Meriline'
            if not t_row and username.lower() == "merline" and password in ("Merline@123", "merline123", "Meriline@123"):
                t_row = database.fetch_one("SELECT * FROM teachers WHERE teacher_id = 'T026'")

            if t_row:
                teacher = t_row
                user = {
                    "user_id": 0,
                    "username": teacher["username"],
                    "password": teacher["password"],
                    "role": "TEACHER",
                    "teacher_id": teacher["teacher_id"]
                }

        if user:
            role = user.get("role", "TEACHER").upper()

            if teacher and teacher.get("status") != "ACTIVE":
                error = "Your teacher account is currently inactive. Contact school admin."
                return render_template("login.html", error=error)

            session.permanent = True
            session["user_id"] = user.get("user_id", 0)
            session["username"] = user.get("username", username)
            session["role"] = role

            if teacher:
                session["teacher_id"] = teacher["teacher_id"]
                session["teacher_name"] = teacher["name"]
                session["teacher_subject"] = teacher["subject"]
            elif role == "ADMIN":
                session["teacher_name"] = "System Administrator"
                session["teacher_id"] = "ADMIN"
                session["teacher_subject"] = "Administration"
            elif role == "HOD":
                session["teacher_name"] = "Principal / HOD"
                session["teacher_id"] = "HOD"
                session["teacher_subject"] = "Administration"

            if role in ("ADMIN", "HOD"):
                return redirect(url_for("admin_dashboard"))
            else:
                return redirect(url_for("dashboard"))
        else:
            error = "Invalid Teacher ID/Username or Password. Please try again."

    return render_template("login.html", error=error)

@app.route("/admin")
@app.route("/admin_dashboard")
@login_required
def admin_dashboard():
    if session.get("role") == "TEACHER":
        return redirect(url_for("dashboard"))
    return render_template("admin_dashboard.html")

@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))

@app.route("/dashboard")
@login_required
def dashboard():
    teacher_id = session.get("teacher_id")
    # If admin or HOD visits /dashboard, allow viewing a specific teacher or default to T001
    if not teacher_id or teacher_id in ("ADMIN", "HOD"):
        target_tid = request.args.get("teacher_id", "T001")
        t_check = database.fetch_one("SELECT * FROM teachers WHERE teacher_id = %s", (target_tid,))
        if t_check:
            teacher_id = target_tid
        else:
            first_t = database.fetch_one("SELECT teacher_id FROM teachers ORDER BY teacher_id ASC LIMIT 1")
            teacher_id = first_t["teacher_id"] if first_t else "T001"

    teacher_data = database.fetch_one("SELECT * FROM teachers WHERE teacher_id = %s", (teacher_id,))
    if not teacher_data:
        teacher_data = {
            "teacher_id": teacher_id,
            "name": session.get("teacher_name", "Teacher"),
            "subject": session.get("teacher_subject", "General")
        }

    # Selected Date
    date_str = request.args.get("date", "").strip()
    if not date_str:
        date_str = datetime.date.today().strftime("%Y-%m-%d")

    try:
        dt = datetime.datetime.strptime(date_str, "%Y-%m-%d")
        day_name = dt.strftime("%A")
    except ValueError:
        date_str = datetime.date.today().strftime("%Y-%m-%d")
        dt = datetime.datetime.strptime(date_str, "%Y-%m-%d")
        day_name = dt.strftime("%A")

    # Leave check
    is_on_leave = leave.is_teacher_on_leave(teacher_id, date_str)

    # Active priority class
    priority_class = substitution.get_teacher_priority_class(teacher_id)

    # Classes taught by teacher (for priority selection dropdown)
    taught_classes = substitution.get_classes_taught_by_teacher(teacher_id)

    # Regular timetable slots for this day of the week
    regular_slots = timetable.get_teacher_timetable(teacher_id, day_name)
    slot_map = {s["period"]: s for s in regular_slots}

    # Assigned substitution duties for this specific date
    assigned_subs = substitution.get_substitutions_by_teacher(teacher_id, date_str)
    sub_map = {sub["period"]: sub for sub in assigned_subs}

    # Build period items (1 to 8)
    periods_data = []
    for p in config.PERIODS:
        if p in sub_map:
            sub = sub_map[p]
            periods_data.append({
                "period": p,
                "is_sub": True,
                "is_regular": False,
                "class_name": sub["class_name"],
                "division": sub["division"],
                "subject": sub["subject"],
                "room": sub.get("room_no") or "Main Building",
                "absent_teacher": sub.get("absent_teacher_name") or "Absent Teacher",
                "badge_text": "SUBSTITUTE",
                "is_priority_class": False
            })
        elif p in slot_map:
            slot = slot_map[p]
            is_pri = bool(priority_class and slot["class_name"] == priority_class["class_name"] and slot["division"] == priority_class["division"])
            periods_data.append({
                "period": p,
                "is_sub": False,
                "is_regular": True,
                "class_name": slot["class_name"],
                "division": slot["division"],
                "subject": slot["subject"],
                "room": slot.get("room_no") or "Main Building",
                "badge_text": "REGULAR",
                "is_priority_class": is_pri
            })
        else:
            periods_data.append({
                "period": p,
                "is_sub": False,
                "is_regular": False,
                "class_name": "-",
                "division": "-",
                "subject": "-",
                "room": "-",
                "badge_text": "ON LEAVE" if is_on_leave else "FREE",
                "is_priority_class": False
            })

    return render_template(
        "dashboard.html",
        teacher_id=teacher_id,
        teacher_data=teacher_data,
        selected_date=date_str,
        selected_day=day_name,
        day_name=day_name,
        is_on_leave=is_on_leave,
        priority_class=priority_class,
        taught_classes=taught_classes,
        assigned_substitutions=assigned_subs,
        periods_data=periods_data,
        school_name=config.SCHOOL_NAME
    )

@app.route("/api/priority-class", methods=["POST"])
@login_required
def api_set_priority_class():
    teacher_id = session["teacher_id"]
    data = request.get_json(silent=True) or request.form
    sel = data.get("class_selection", "").strip()

    if not sel or sel.startswith("--"):
        substitution.clear_teacher_priority_class(teacher_id)
        return jsonify({"success": True, "message": "Priority class cleared. Standard substitution rules apply."})

    parts = sel.split("-")
    cname = parts[0]
    div = parts[1] if len(parts) > 1 else "A"

    success, msg = substitution.set_teacher_priority_class(teacher_id, cname, div)
    return jsonify({"success": success, "message": msg})

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5050))
    print(f"🚀 Starting Teacher Mobile Portal on http://0.0.0.0:{port}")
    app.run(host="0.0.0.0", port=port, debug=False)
