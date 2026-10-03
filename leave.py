import datetime
import database
import config

def mark_teacher_leave(teacher_id, leave_date_str, leave_type="Casual Leave", reason="Absent", half_day_session=None):
    """
    Mark a teacher absent on a given date.
    half_day_session: None = full day, 'Morning' = periods 1-4 only, 'Afternoon' = periods 5-8 only.
    Cancels any existing substitution duties assigned to this teacher on this date so an absent teacher is NEVER assigned any class.
    Returns status + list of affected regular periods.
    """
    # Check duplicate leave
    existing = database.fetch_one(
        "SELECT * FROM leave_records WHERE teacher_id = %s AND leave_date = %s",
        (teacher_id, leave_date_str)
    )
    if existing:
        return False, f"Teacher {teacher_id} is already marked on leave on {leave_date_str}.", []

    # Build reason string to include half-day info
    stored_reason = reason
    if half_day_session:
        stored_reason = f"[{half_day_session} Half Day] {reason}"

    sql = """
        INSERT INTO leave_records (teacher_id, leave_date, leave_type, reason, status)
        VALUES (%s, %s, %s, %s, 'APPROVED')
    """
    success, result = database.execute_query(sql, (teacher_id, leave_date_str, leave_type, stored_reason))
    if not success:
        return False, f"Database error: {result}", []

    # CRITICAL: Cancel any existing substitution duties where this teacher was previously assigned as a substitute on this date!
    database.execute_query(
        "DELETE FROM substitutions WHERE substitute_teacher_id = %s AND sub_date = %s",
        (teacher_id, leave_date_str)
    )

    # Get affected regular timetable slots that now require substitution
    affected_slots = get_affected_periods(teacher_id, leave_date_str, half_day_session)
    return True, f"Leave marked successfully. {len(affected_slots)} class period(s) affected.", affected_slots

def get_affected_periods(teacher_id, leave_date_str, half_day_session=None):
    """
    Find all scheduled class periods affected by a teacher's absence on a given date.
    half_day_session: None = all periods, 'Morning' = periods 1-4, 'Afternoon' = periods 5-8.
    """
    try:
        dt = datetime.datetime.strptime(leave_date_str, "%Y-%m-%d")
        day_name = dt.strftime("%A")
    except ValueError:
        return []

    sql = """
        SELECT t.*, tr.name as absent_teacher_name
        FROM timetable t
        JOIN teachers tr ON t.teacher_id = tr.teacher_id
        WHERE t.teacher_id = %s AND t.day = %s
        ORDER BY t.period ASC
    """
    slots = database.fetch_all(sql, (teacher_id, day_name))

    # Filter periods based on half-day session
    if half_day_session == "Morning":
        slots = [s for s in slots if s["period"] <= config.MORNING_LAST_PERIOD]
    elif half_day_session == "Afternoon":
        slots = [s for s in slots if s["period"] >= config.AFTERNOON_FIRST_PERIOD]

    for s in slots:
        # Check if any other active teacher has designated this class as their priority class
        req_rows = database.fetch_all(
            "SELECT teacher_id FROM teacher_priority_class WHERE class_name = %s AND division = %s AND teacher_id != %s",
            (s["class_name"], s["division"], teacher_id)
        )
        s["has_priority_request"] = bool(req_rows)
        s["priority_requester_ids"] = [r["teacher_id"] for r in req_rows]

    return slots

def is_teacher_on_leave(teacher_id, leave_date_str):
    """Check if a teacher is marked on leave on a given date."""
    res = database.fetch_one(
        "SELECT * FROM leave_records WHERE teacher_id = %s AND leave_date = %s",
        (teacher_id, leave_date_str)
    )
    return res is not None

def get_all_leaves(leave_date_str=None):
    """Fetch all leave records, optionally filtered by date."""
    if leave_date_str:
        sql = """
            SELECT l.*, tr.name as teacher_name, tr.subject, tr.department
            FROM leave_records l
            JOIN teachers tr ON l.teacher_id = tr.teacher_id
            WHERE l.leave_date = %s
            ORDER BY l.leave_date DESC, tr.name ASC
        """
        return database.fetch_all(sql, (leave_date_str,))
    else:
        sql = """
            SELECT l.*, tr.name as teacher_name, tr.subject, tr.department
            FROM leave_records l
            JOIN teachers tr ON l.teacher_id = tr.teacher_id
            ORDER BY l.leave_date DESC, tr.name ASC
        """
        return database.fetch_all(sql)

def get_leave_by_id(leave_id):
    """Retrieve details for a single leave record."""
    sql = """
        SELECT l.*, tr.name as teacher_name, tr.subject, tr.department
        FROM leave_records l
        JOIN teachers tr ON l.teacher_id = tr.teacher_id
        WHERE l.leave_id = %s
    """
    return database.fetch_one(sql, (leave_id,))

def get_associated_substitutions(teacher_id, leave_date_str):
    """Retrieve all substitutions assigned for an absent teacher on a given date."""
    sql = """
        SELECT s.*, tr.name as substitute_teacher_name, tr.subject as substitute_subject
        FROM substitutions s
        JOIN teachers tr ON s.substitute_teacher_id = tr.teacher_id
        WHERE s.absent_teacher_id = %s AND s.sub_date = %s AND s.status = 'CONFIRMED'
        ORDER BY s.period ASC
    """
    return database.fetch_all(sql, (teacher_id, leave_date_str))

def cancel_leave(leave_id, cancel_associated_substitutions=True):
    """
    Cancel / undo a leave record.
    Optionally cancels all substitution duties that were arranged for this teacher's absence.
    """
    leave_rec = database.fetch_one("SELECT * FROM leave_records WHERE leave_id = %s", (leave_id,))
    if not leave_rec:
        return False, "Leave record not found."

    tid = leave_rec["teacher_id"]
    ldate = str(leave_rec["leave_date"])

    subs_cancelled = 0
    if cancel_associated_substitutions:
        subs = database.fetch_all(
            "SELECT sub_id FROM substitutions WHERE absent_teacher_id = %s AND sub_date = %s",
            (tid, ldate)
        )
        if subs:
            subs_cancelled = len(subs)
            database.execute_query(
                "DELETE FROM substitutions WHERE absent_teacher_id = %s AND sub_date = %s",
                (tid, ldate)
            )

    sql = "DELETE FROM leave_records WHERE leave_id = %s"
    success, result = database.execute_query(sql, (leave_id,))
    if success:
        sub_msg = f" Also revoked {subs_cancelled} associated substitution duty/duties." if subs_cancelled > 0 else ""
        return True, f"Leave record cancelled successfully.{sub_msg}"
    return False, f"Database error: {result}"

