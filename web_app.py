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
        if "teacher_id" not in session and not session.get("is_principal"):
            return redirect(url_for("login"))
        return f(*args, **kwargs)
    return decorated_function

def principal_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not session.get("is_principal"):
            return redirect(url_for("login"))
        return f(*args, **kwargs)
    return decorated_function

@app.route("/")
def index():
    if session.get("is_principal"):
        return redirect(url_for("principal_dashboard"))
    if "teacher_id" in session:
        return redirect(url_for("dashboard"))
    return redirect(url_for("login"))

@app.route("/login", methods=["GET", "POST"])
def login():
    if session.get("is_principal"):
        return redirect(url_for("principal_dashboard"))
    if "teacher_id" in session:
        return redirect(url_for("dashboard"))

    error = None
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "").strip()

        if not username or not password:
            error = "Please enter both Username/Teacher ID and Password."
            return render_template("login.html", error=error)

        # 1. Check users table (for Admin, Principal/HOD, or registered accounts)
        user_row = database.fetch_one(
            "SELECT * FROM users WHERE LOWER(username) = LOWER(%s) AND password = %s",
            (username, password)
        )
        teacher = None

        if user_row:
            u_role = user_row.get("role", "").upper()
            if u_role in ("HOD", "PRINCIPAL", "ADMIN"):
                session.permanent = True
                session["user_role"] = u_role
                session["is_principal"] = True
                session["username"] = user_row["username"]
                session["user_name"] = "Principal Office"
                return redirect(url_for("principal_dashboard"))

            if user_row.get("teacher_id"):
                teacher = database.fetch_one(
                    "SELECT * FROM teachers WHERE teacher_id = %s",
                    (user_row["teacher_id"],)
                )

        # 2. Check teachers table directly by teacher_id or username
        if not teacher:
            teacher = database.fetch_one(
                "SELECT * FROM teachers WHERE (LOWER(username) = LOWER(%s) OR LOWER(teacher_id) = LOWER(%s)) AND password = %s",
                (username, username, password)
            )

        if teacher:
            if teacher.get("status") != "ACTIVE":
                error = "Your teacher account is currently inactive. Contact school admin."
                return render_template("login.html", error=error)

            session.permanent = True
            session["user_role"] = "TEACHER"
            session["teacher_id"] = teacher["teacher_id"]
            session["teacher_name"] = teacher["name"]
            session["teacher_subject"] = teacher["subject"]
            session["username"] = teacher.get("username", username)
            return redirect(url_for("dashboard"))
        else:
            error = "Invalid Username/Teacher ID or Password. Please try again."

    return render_template("login.html", error=error)

@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))

@app.route("/principal")
@principal_required
def principal_dashboard():
    """Executive Principal Dashboard: Master substitution board, leave registry, and analytics."""
    target_date = request.args.get("date", "").strip()
    today_dt = datetime.date.today()
    if not target_date:
        target_date = today_dt.strftime("%Y-%m-%d")

    try:
        current_dt = datetime.datetime.strptime(target_date, "%Y-%m-%d").date()
    except ValueError:
        current_dt = today_dt
        target_date = current_dt.strftime("%Y-%m-%d")

    yesterday_date = (current_dt - datetime.timedelta(days=1)).strftime("%Y-%m-%d")
    tomorrow_date = (current_dt + datetime.timedelta(days=1)).strftime("%Y-%m-%d")
    today_date = today_dt.strftime("%Y-%m-%d")
    display_date_str = current_dt.strftime("%A, %d %B %Y")

    all_teachers = database.fetch_all("SELECT * FROM teachers WHERE status = 'ACTIVE'") or []
    total_faculty_count = len(all_teachers)

    leaves = database.fetch_all("""
        SELECT l.*, t.name as teacher_name, t.subject
        FROM leave_records l
        JOIN teachers t ON l.teacher_id = t.teacher_id
        WHERE l.leave_date = %s
        ORDER BY t.name ASC
    """, (target_date,)) or []

    faculty_absent_count = len(leaves)
    faculty_present_count = max(0, total_faculty_count - faculty_absent_count)
    attendance_rate = round((faculty_present_count / total_faculty_count * 100), 1) if total_faculty_count else 100.0

    substitutions = substitution.get_substitutions_by_date(target_date) or []
    substitutions_count = len(substitutions)

    workload_tally = {}
    for s in substitutions:
        tid = s.get("substitute_teacher_id")
        tname = s.get("substitute_teacher_name", tid)
        tsubj = s.get("substitute_subject", "")
        c_label = f"{s.get('class_name')}-{s.get('division')}"
        if tid not in workload_tally:
            workload_tally[tid] = {"name": tname, "subject": tsubj, "count": 0, "classes": []}
        workload_tally[tid]["count"] += 1
        if c_label not in workload_tally[tid]["classes"]:
            workload_tally[tid]["classes"].append(c_label)

    timings = {
        1: "08:30 AM - 09:15 AM",
        2: "09:15 AM - 09:55 AM",
        3: "10:10 AM - 10:50 AM",
        4: "10:50 AM - 11:30 AM",
        5: "11:30 AM - 12:10 PM",
        6: "12:40 PM - 01:20 PM",
        7: "01:20 PM - 02:00 PM",
        8: "02:00 PM - 02:40 PM",
        9: "02:40 PM - 03:20 PM"
    }

    coverage_rate = 100.0 if substitutions_count > 0 or faculty_absent_count == 0 else 0.0

    return render_template(
        "principal_dashboard.html",
        target_date=target_date,
        today_date=today_date,
        yesterday_date=yesterday_date,
        tomorrow_date=tomorrow_date,
        display_date_str=display_date_str,
        total_faculty_count=total_faculty_count,
        faculty_absent_count=faculty_absent_count,
        faculty_present_count=faculty_present_count,
        attendance_rate=attendance_rate,
        substitutions=substitutions,
        substitutions_count=substitutions_count,
        coverage_rate=coverage_rate,
        uncovered_count=0,
        leaves=leaves,
        workload_tally=workload_tally,
        timings=timings
    )

@app.route("/principal/export-csv")
@principal_required
def export_principal_csv():
    """One-click download of official institution CSV report for the selected date."""
    target_date = request.args.get("date", "").strip() or datetime.date.today().strftime("%Y-%m-%d")
    import tempfile
    import reports
    from flask import send_file

    with tempfile.NamedTemporaryFile(suffix=".csv", delete=False) as tmp:
        tmp_path = tmp.name

    success, msg = reports.export_substitution_report_csv(target_date, tmp_path)
    if success and os.path.exists(tmp_path):
        return send_file(
            tmp_path,
            as_attachment=True,
            download_name=f"GSCS_Substitution_Report_{target_date}.csv",
            mimetype="text/csv"
        )
    return "Failed to generate report", 500

@app.route("/principal/export-excel")
@principal_required
def export_principal_excel():
    """One-click download of official institution Colourful Excel report for the selected date."""
    target_date = request.args.get("date", "").strip() or datetime.date.today().strftime("%Y-%m-%d")
    import tempfile
    import reports
    from flask import send_file

    with tempfile.NamedTemporaryFile(suffix=".xlsx", delete=False) as tmp:
        tmp_path = tmp.name

    success, msg = reports.export_range_report_excel(target_date, target_date, tmp_path)
    if success and os.path.exists(tmp_path):
        return send_file(
            tmp_path,
            as_attachment=True,
            download_name=f"GSCS_Substitution_Report_{target_date}.xlsx",
            mimetype="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
        )
    return "Failed to generate Excel report", 500

@app.route("/principal/export-pdf")
@principal_required
def export_principal_pdf():
    """One-click download of official institution PDF report for the selected date."""
    target_date = request.args.get("date", "").strip() or datetime.date.today().strftime("%Y-%m-%d")
    import tempfile
    import reports
    from flask import send_file

    with tempfile.NamedTemporaryFile(suffix=".pdf", delete=False) as tmp:
        tmp_path = tmp.name

    success, msg = reports.export_range_report_pdf(target_date, target_date, tmp_path)
    if success and os.path.exists(tmp_path):
        return send_file(
            tmp_path,
            as_attachment=True,
            download_name=f"GSCS_Substitution_Report_{target_date}.pdf",
            mimetype="application/pdf"
        )
    return f"Failed to generate PDF report: {msg}", 500

@app.route("/dashboard")
@login_required
def dashboard():
    teacher_id = session["teacher_id"]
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
    slot_map = {}
    for s in regular_slots:
        p = s["period"]
        if p not in slot_map:
            slot_map[p] = [s]
        else:
            slot_map[p].append(s)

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
                "sub_id": sub.get("sub_id"),
                "is_regular": False,
                "class_name": sub["class_name"],
                "division": sub["division"],
                "subject": sub["subject"],
                "room": sub.get("room_no") or "Main Building",
                "absent_teacher": sub.get("absent_teacher_name") or "Absent Teacher",
                "badge_text": "SUBSTITUTE",
                "is_priority_class": False,
                "teacher_confirmed": bool(sub.get("teacher_confirmed")),
                "teacher_confirmed_at": str(sub.get("teacher_confirmed_at") or "")
            })
        elif p in slot_map:
            slots_in_p = slot_map[p]
            if len(slots_in_p) == 1:
                slot = slots_in_p[0]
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
                # Combined / multi-class session (e.g. Music classes in a single room)
                combined_classes = ", ".join([f"{s['class_name']}-{s['division']}" for s in slots_in_p])
                c_subject = slots_in_p[0]["subject"]
                c_room = slots_in_p[0].get("room_no") or "Music Room"
                is_pri = any(priority_class and s["class_name"] == priority_class["class_name"] and s["division"] == priority_class["division"] for s in slots_in_p)
                periods_data.append({
                    "period": p,
                    "is_sub": False,
                    "is_regular": True,
                    "class_name": combined_classes,
                    "division": "(Combined)",
                    "subject": c_subject,
                    "room": c_room,
                    "badge_text": "COMBINED",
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

@app.route("/api/confirm-substitution", methods=["POST"])
@login_required
def api_confirm_substitution():
    """Allows assigned teacher to confirm acceptance of a substitution duty."""
    try:
        teacher_id = session.get("teacher_id")
        if not teacher_id:
            return jsonify({"success": False, "message": "Unauthorized: Please log in."}), 401

        data = request.get_json(silent=True) or request.form or {}
        sub_id = data.get("sub_id")
        if not sub_id:
            return jsonify({"success": False, "message": "Missing substitution ID."}), 400

        try:
            sub_id = int(sub_id)
        except (ValueError, TypeError):
            return jsonify({"success": False, "message": "Invalid substitution ID format."}), 400

        success, msg = substitution.confirm_substitution_by_teacher(sub_id, teacher_id)
        now_time = datetime.datetime.now().strftime("%H:%M")
        return jsonify({
            "success": success,
            "message": msg,
            "confirmed_at": now_time
        })
    except Exception as e:
        return jsonify({"success": False, "message": f"Server processing error: {str(e)}"}), 500

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5050))
    print(f"🚀 Starting Teacher Mobile Portal on http://0.0.0.0:{port}")
    app.run(host="0.0.0.0", port=port, debug=False)
