import datetime
import database

def mark_teacher_leave(teacher_id, leave_date_str, leave_type="Casual Leave", reason="Absent"):
    """
    Mark a teacher absent on a given date.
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

    sql = """
        INSERT INTO leave_records (teacher_id, leave_date, leave_type, reason, status)
        VALUES (%s, %s, %s, %s, 'APPROVED')
    """
    success, result = database.execute_query(sql, (teacher_id, leave_date_str, leave_type, reason))
    if not success:
        return False, f"Database error: {result}", []

    # CRITICAL: Cancel any existing substitution duties where this teacher was previously assigned as a substitute on this date!
    database.execute_query(
        "DELETE FROM substitutions WHERE substitute_teacher_id = %s AND sub_date = %s",
        (teacher_id, leave_date_str)
    )

    # Get affected regular timetable slots that now require substitution
    affected_slots = get_affected_periods(teacher_id, leave_date_str)
    return True, f"Leave marked successfully. {len(affected_slots)} class period(s) affected.", affected_slots

def get_affected_periods(teacher_id, leave_date_str):
    """Find all scheduled class periods affected by a teacher's absence on a given date, enriched with teacher substitution priorities."""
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

    # Fetch teacher's designated priority class (one class chosen by teacher)
    pri_row = database.fetch_one("SELECT * FROM teacher_priority_class WHERE teacher_id = %s", (teacher_id,))
    pri_cname = pri_row["class_name"] if pri_row else None
    pri_div = pri_row["division"] if pri_row else None

    for s in slots:
        if pri_cname and s["class_name"] == pri_cname and s["division"] == pri_div:
            s["is_priority"] = True
            s["priority_level"] = "PRIORITY"
            s["priority_weight"] = 1
        else:
            s["is_priority"] = False
            s["priority_level"] = "NORMAL"
            s["priority_weight"] = 0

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

def cancel_leave(leave_id):
    """Cancel a leave record."""
    sql = "DELETE FROM leave_records WHERE leave_id = %s"
    success, result = database.execute_query(sql, (leave_id,))
    if success:
        return True, "Leave record cancelled successfully."
    return False, f"Database error: {result}"
