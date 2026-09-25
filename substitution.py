import datetime
import config
import database
import leave

def get_substitute_candidates(absent_teacher_id, sub_date_str, period, class_name, division, subject):
    """
    Finds and ranks candidate substitute teachers based on 4 Priority Rules:
    1. Same Class Teacher (+100 pts)
    2. Same Subject Teacher (+50 pts)
    3. Other Free Teacher (+10 pts)
    4. Workload Balancing (-15 pts per existing substitution today)

    STRICT GUARANTEES & OVERLAP PREVENTION:
    - Teachers marked absent / on leave on sub_date_str are COMPLETELY EXCLUDED.
    - Teachers with a regular class in period P are COMPLETELY EXCLUDED.
    - Teachers already assigned to another substitution in period P are COMPLETELY EXCLUDED.
    """
    try:
        dt = datetime.datetime.strptime(sub_date_str, "%Y-%m-%d")
        day_name = dt.strftime("%A")
    except ValueError:
        return []

    # Get all active teachers except absent teacher
    sql_teachers = "SELECT * FROM teachers WHERE status = 'ACTIVE' AND teacher_id != %s"
    all_teachers = database.fetch_all(sql_teachers, (absent_teacher_id,))

    candidates = []

    for t in all_teachers:
        tid = t["teacher_id"]
        tname = t["name"]
        tsubject = t["subject"]

        # Conflict Filter 1: ABSENT / ON LEAVE FILTER
        if leave.is_teacher_on_leave(tid, sub_date_str):
            continue

        # Conflict Filter 2: REGULAR CLASS OVERLAP FILTER
        reg_class = database.fetch_one(
            "SELECT * FROM timetable WHERE teacher_id = %s AND day = %s AND period = %s",
            (tid, day_name, period)
        )
        if reg_class:
            continue

        # Conflict Filter 3: SUBSTITUTION OVERLAP FILTER
        existing_sub = database.fetch_one(
            "SELECT * FROM substitutions WHERE substitute_teacher_id = %s AND sub_date = %s AND period = %s AND status = 'CONFIRMED'",
            (tid, sub_date_str, period)
        )
        if existing_sub:
            continue

        # --- CANDIDATE IS COMPLETELY FREE & NON-OVERLAPPING ---
        score = 0
        reasons = []

        # Rule 1: Same Class Teacher (normally teaches another subject to affected class)
        class_teaching_entry = database.fetch_one(
            "SELECT DISTINCT subject FROM timetable WHERE teacher_id = %s AND class_name = %s AND division = %s",
            (tid, class_name, division)
        )
        is_same_class = False
        if class_teaching_entry:
            is_same_class = True
            score += 100
            reasons.append(f"Teaches Class {class_name}-{division} ({class_teaching_entry['subject']})")

        # Rule 2: Same Subject Teacher
        is_same_subject = (tsubject.lower() == subject.lower())
        if is_same_subject:
            score += 50
            reasons.append(f"Teaches {tsubject}")

        # Rule 3: Other Free Teacher
        if not is_same_class and not is_same_subject:
            score += 10
            reasons.append(f"Free in Period {period}")

        # Rule 4: Substitution Workload Balancing
        sub_count_row = database.fetch_one(
            "SELECT COUNT(*) as count FROM substitutions WHERE substitute_teacher_id = %s AND sub_date = %s AND status = 'CONFIRMED'",
            (tid, sub_date_str)
        )
        subs_today = sub_count_row["count"] if sub_count_row else 0

        # Workload penalty (-15 points per sub today)
        score -= (subs_today * 15)

        # Priority Rating Label
        if is_same_class:
            priority = "High"
        elif is_same_subject:
            priority = "Medium"
        else:
            priority = "Low"

        reason_str = " | ".join(reasons)

        candidates.append({
            "teacher_id": tid,
            "name": tname,
            "subject": tsubject,
            "score": score,
            "priority": priority,
            "reason": reason_str,
            "subs_today": subs_today
        })

    # Sort candidates by score DESC, then subs_today ASC, then name ASC
    candidates.sort(key=lambda x: (-x["score"], x["subs_today"], x["name"]))

    return candidates

def check_substitution_conflict(substitute_teacher_id, sub_date_str, period):
    """Enforces strict non-overlapping validation before confirming a substitute."""
    # 1. Absent / On Leave Check
    if leave.is_teacher_on_leave(substitute_teacher_id, sub_date_str):
        return True, "Selected teacher is marked absent / on leave for this date."

    # 2. Regular Class Overlap Check
    try:
        dt = datetime.datetime.strptime(sub_date_str, "%Y-%m-%d")
        day_name = dt.strftime("%A")
    except ValueError:
        return True, "Invalid date format."

    reg_class = database.fetch_one(
        "SELECT * FROM timetable WHERE teacher_id = %s AND day = %s AND period = %s",
        (substitute_teacher_id, day_name, period)
    )
    if reg_class:
        return True, f"Overlap Conflict: Teacher has regular class ({reg_class['class_name']}-{reg_class['division']} {reg_class['subject']}) during Period {period}."

    # 3. Existing Substitution Overlap Check
    existing_sub = database.fetch_one(
        "SELECT * FROM substitutions WHERE substitute_teacher_id = %s AND sub_date = %s AND period = %s AND status = 'CONFIRMED'",
        (substitute_teacher_id, sub_date_str, period)
    )
    if existing_sub:
        return True, f"Overlap Conflict: Teacher is already assigned to substitute in Class {existing_sub['class_name']}-{existing_sub['division']} during Period {period}."

    return False, "No conflict detected."

def is_class_slot_substituted(sub_date_str, period, class_name, division):
    """
    Checks if a specific class period is already substituted on a date.
    Returns the existing substitution dictionary with substitute details, or None.
    """
    sql = """
        SELECT s.*, tr.name as substitute_teacher_name, tr.subject as substitute_subject
        FROM substitutions s
        JOIN teachers tr ON s.substitute_teacher_id = tr.teacher_id
        WHERE s.sub_date = %s AND s.period = %s AND s.class_name = %s AND s.division = %s AND s.status = 'CONFIRMED'
    """
    return database.fetch_one(sql, (sub_date_str, period, class_name, division))

def get_class_substitutions_today(sub_date_str, class_name, division):
    """
    Retrieves all confirmed substitutions for a given class section on a date.
    """
    sql = """
        SELECT s.*, tr.name as substitute_teacher_name
        FROM substitutions s
        JOIN teachers tr ON s.substitute_teacher_id = tr.teacher_id
        WHERE s.sub_date = %s AND s.class_name = %s AND s.division = %s AND s.status = 'CONFIRMED'
        ORDER BY s.period ASC
    """
    return database.fetch_all(sql, (sub_date_str, class_name, division))

def confirm_substitution(sub_date_str, period, class_name, division, subject, absent_teacher_id, substitute_teacher_id, reason_assigned, assigned_by="ADMIN", allow_reassign=False):
    """
    Validates non-overlap constraints and records a confirmed substitution in MySQL.

    STRICT GUARANTEE:
    Once a class is substituted, it CANNOT be substituted again unless explicitly cancelled/reassigned.
    """
    # 1. Rule Check: Class period already substituted?
    existing_sub = is_class_slot_substituted(sub_date_str, period, class_name, division)
    if existing_sub and not allow_reassign:
        return False, f"Rule Enforced: Class {class_name}-{division} (Period {period}) is already substituted on {sub_date_str} by {existing_sub['substitute_teacher_name']}. Once a class is substituted, it cannot be substituted again."

    # 2. Daily limit per class section check (if configured in config.MAX_SUBS_PER_CLASS_PER_DAY)
    max_daily = getattr(config, "MAX_SUBS_PER_CLASS_PER_DAY", None)
    if max_daily is not None:
        today_subs = get_class_substitutions_today(sub_date_str, class_name, division)
        today_subs_other = [s for s in today_subs if s["period"] != period]
        if len(today_subs_other) >= max_daily:
            prev_sub = today_subs_other[0]
            return False, f"Rule Enforced: Class {class_name}-{division} has already received a substitution today (Period {prev_sub['period']} by {prev_sub['substitute_teacher_name']}). Once a class is substituted, it cannot be substituted again today."

    # 3. Check teacher conflicts
    has_conflict, error_msg = check_substitution_conflict(substitute_teacher_id, sub_date_str, period)
    if has_conflict:
        return False, error_msg

    # 4. If reassigning explicitly, delete old record first
    if allow_reassign and existing_sub:
        database.execute_query(
            "DELETE FROM substitutions WHERE sub_date = %s AND period = %s AND class_name = %s AND division = %s",
            (sub_date_str, period, class_name, division)
        )

    sql = """
        INSERT INTO substitutions (sub_date, period, class_name, division, subject, absent_teacher_id, substitute_teacher_id, status, assigned_by, reason_assigned)
        VALUES (%s, %s, %s, %s, %s, %s, %s, 'CONFIRMED', %s, %s)
    """
    success, result = database.execute_query(
        sql,
        (sub_date_str, period, class_name, division, subject, absent_teacher_id, substitute_teacher_id, assigned_by, reason_assigned)
    )

    if success:
        return True, "Substitution confirmed successfully."
    return False, f"Database error: {result}"

def auto_assign_all_substitutions_for_date(sub_date_str, target_absent_teacher_id=None, assigned_by="1_CLICK_AUTO_SYSTEM"):
    """
    Single-click automated substitution engine.
    Finds all absent teachers and affected slots for sub_date_str, evaluates candidate priority
    with strict non-overlapping constraints, and confirms optimal substitutions in a single operation.
    """
    if target_absent_teacher_id:
        absent_teachers = [{"teacher_id": target_absent_teacher_id}]
    else:
        absent_leaves = leave.get_all_leaves(sub_date_str)
        if not absent_leaves:
            return 0, 0, 0, ["No teachers marked on leave for this date."]
        absent_teachers = [{"teacher_id": l["teacher_id"]} for l in absent_leaves]

    assigned_count = 0
    skipped_count = 0
    unassigned_count = 0
    summary_details = []

    # Collect all affected slots across all absent teachers
    all_affected_slots = []
    for at in absent_teachers:
        absent_tid = at["teacher_id"]
        t_info = database.fetch_one("SELECT name FROM teachers WHERE teacher_id = %s", (absent_tid,))
        absent_name = t_info["name"] if t_info else absent_tid

        affected_slots = leave.get_affected_periods(absent_tid, sub_date_str)
        for s in affected_slots:
            s["absent_teacher_name"] = absent_name
            all_affected_slots.append(s)

    # CRITICAL: Priority-First Ordering (Urgent -> High -> Medium -> Normal, then Period ASC)
    all_affected_slots.sort(key=lambda s: (-s.get("priority_weight", 0), s["period"], s["class_name"]))

    for slot in all_affected_slots:
        absent_tid = slot["teacher_id"]
        period = slot["period"]
        cname = slot["class_name"]
        div = slot["division"]
        subject = slot["subject"]
        priority_level = slot.get("priority_level", "NORMAL")
        instructions = slot.get("instructions", "")

        # Rule Check 1: Once a class period is substituted, it must NOT be substituted again
        existing_sub = is_class_slot_substituted(sub_date_str, period, cname, div)
        if existing_sub:
            skipped_count += 1
            summary_details.append(
                f"⏭ Period {period} (Class {cname}-{div}): Already substituted by {existing_sub['substitute_teacher_name']} (Skipped - cannot be substituted again)."
            )
            continue

        # Rule Check 2: Check daily limit per class if enabled
        max_daily = getattr(config, "MAX_SUBS_PER_CLASS_PER_DAY", None)
        if max_daily is not None:
            today_subs = get_class_substitutions_today(sub_date_str, cname, div)
            if len(today_subs) >= max_daily:
                skipped_count += 1
                summary_details.append(
                    f"⏭ Period {period} (Class {cname}-{div}): Class reached daily limit (Already substituted in Period {today_subs[0]['period']} by {today_subs[0]['substitute_teacher_name']})."
                )
                continue

        # Query non-overlapping candidate teachers
        candidates = get_substitute_candidates(
            absent_teacher_id=absent_tid,
            sub_date_str=sub_date_str,
            period=period,
            class_name=cname,
            division=div,
            subject=subject
        )

        if not candidates:
            unassigned_count += 1
            pri_tag = f" [{priority_level} Priority]" if priority_level != "NORMAL" else ""
            summary_details.append(f"❌ Period {period} (Class {cname}-{div} {subject}){pri_tag}: No available non-overlapping free teacher.")
            continue

        # Pick top-ranked non-overlapping candidate
        best_cand = candidates[0]

        pri_note = f"[{priority_level} PRIORITY]" if priority_level != "NORMAL" else ""
        instr_note = f" Note: {instructions}" if instructions else ""
        assignment_reason = f"1-Click Auto {pri_note}{instr_note} ({best_cand['priority']} Priority Match): {best_cand['reason']}".strip()

        success, msg = confirm_substitution(
            sub_date_str=sub_date_str,
            period=period,
            class_name=cname,
            division=div,
            subject=subject,
            absent_teacher_id=absent_tid,
            substitute_teacher_id=best_cand["teacher_id"],
            reason_assigned=assignment_reason,
            assigned_by=assigned_by
        )

        pri_badge = f" [⭐ {priority_level} PRIORITY]" if priority_level != "NORMAL" else ""
        if success:
            assigned_count += 1
            summary_details.append(
                f"✔ Period {period} (Class {cname}-{div} {subject}){pri_badge}: Assigned {best_cand['name']} [{best_cand['priority']} Priority Match]"
            )
        else:
            unassigned_count += 1
            summary_details.append(f"⚠️ Period {period} (Class {cname}-{div}): Failed ({msg})")

    return assigned_count, skipped_count, unassigned_count, summary_details

def get_substitutions_by_date(sub_date_str):
    """Retrieve all confirmed substitutions for a given date."""
    sql = """
        SELECT s.*, 
               t_abs.name as absent_teacher_name, 
               t_sub.name as substitute_teacher_name,
               t_sub.subject as substitute_subject
        FROM substitutions s
        JOIN teachers t_abs ON s.absent_teacher_id = t_abs.teacher_id
        JOIN teachers t_sub ON s.substitute_teacher_id = t_sub.teacher_id
        WHERE s.sub_date = %s AND s.status = 'CONFIRMED'
        ORDER BY s.period ASC, s.class_name ASC
    """
    return database.fetch_all(sql, (sub_date_str,))

def get_substitutions_by_teacher(teacher_id, sub_date_str):
    """Retrieve substitution duties assigned to a specific teacher on a date."""
    sql = """
        SELECT s.*, t_abs.name as absent_teacher_name
        FROM substitutions s
        JOIN teachers t_abs ON s.absent_teacher_id = t_abs.teacher_id
        WHERE s.substitute_teacher_id = %s AND s.sub_date = %s AND s.status = 'CONFIRMED'
        ORDER BY s.period ASC
    """
    return database.fetch_all(sql, (teacher_id, sub_date_str))

def cancel_substitution(sub_id):
    """Cancel a substitution duty."""
    sql = "DELETE FROM substitutions WHERE sub_id = %s"
    success, result = database.execute_query(sql, (sub_id,))
    if success:
        return True, "Substitution cancelled successfully."
    return False, f"Database error: {result}"

# =====================================================================
# TEACHER CLASS SUBSTITUTION PRIORITY MANAGEMENT
# =====================================================================

PRIORITY_WEIGHTS = {
    "URGENT": 3,
    "HIGH": 2,
    "MEDIUM": 1,
    "NORMAL": 0
}

def set_class_substitution_priority(teacher_id, day, period, class_name, division, priority_level="HIGH", instructions="", sub_date=None):
    """
    Saves or updates a teacher's substitution priority and instructions for a class slot.
    - If sub_date is provided (YYYY-MM-DD), priority applies specifically to that date.
    - If sub_date is None, priority applies recurringly to that weekly timetable slot.
    """
    priority_level = (priority_level or "HIGH").upper()
    if priority_level not in PRIORITY_WEIGHTS:
        priority_level = "HIGH"

    # Delete any existing priority record for this exact slot & date scope
    if sub_date:
        del_sql = """
            DELETE FROM class_substitution_priorities 
            WHERE teacher_id = %s AND day = %s AND period = %s AND class_name = %s AND division = %s AND sub_date = %s
        """
        database.execute_query(del_sql, (teacher_id, day, period, class_name, division, sub_date))
    else:
        del_sql = """
            DELETE FROM class_substitution_priorities 
            WHERE teacher_id = %s AND day = %s AND period = %s AND class_name = %s AND division = %s AND sub_date IS NULL
        """
        database.execute_query(del_sql, (teacher_id, day, period, class_name, division))

    sql = """
        INSERT INTO class_substitution_priorities (teacher_id, day, period, class_name, division, priority_level, sub_date, instructions)
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
    """
    success, result = database.execute_query(
        sql, 
        (teacher_id, day, period, class_name, division, priority_level, sub_date, (instructions or "").strip())
    )
    if success:
        return True, f"Substitution priority for Class {class_name}-{division} Period {period} set to {priority_level}."
    return False, f"Database error: {result}"

def get_class_substitution_priority(teacher_id, day, period, class_name=None, division=None, sub_date=None):
    """
    Retrieves the active substitution priority for a teacher's class slot.
    Checks date-specific priority first, then falls back to recurring timetable slot priority.
    """
    # 1. Date-specific priority
    if sub_date:
        sql_date = """
            SELECT * FROM class_substitution_priorities
            WHERE teacher_id = %s AND day = %s AND period = %s AND sub_date = %s
            LIMIT 1
        """
        res = database.fetch_one(sql_date, (teacher_id, day, period, sub_date))
        if res:
            return res

    # 2. Recurring timetable slot priority
    sql_general = """
        SELECT * FROM class_substitution_priorities
        WHERE teacher_id = %s AND day = %s AND period = %s AND sub_date IS NULL
        LIMIT 1
    """
    return database.fetch_one(sql_general, (teacher_id, day, period))

def clear_class_substitution_priority(teacher_id, day, period, class_name=None, division=None, sub_date=None):
    """Resets/clears substitution priority for a class slot."""
    if sub_date:
        sql = "DELETE FROM class_substitution_priorities WHERE teacher_id = %s AND day = %s AND period = %s AND (sub_date = %s OR sub_date IS NULL)"
        success, result = database.execute_query(sql, (teacher_id, day, period, sub_date))
    else:
        sql = "DELETE FROM class_substitution_priorities WHERE teacher_id = %s AND day = %s AND period = %s"
        success, result = database.execute_query(sql, (teacher_id, day, period))

    if success:
        return True, "Substitution priority reset to Normal."
    return False, f"Database error: {result}"

def get_teacher_class_priorities(teacher_id, sub_date=None):
    """
    Fetches all substitution priorities set by a teacher.
    Returns a dict mapping (day, period) -> priority record.
    """
    if sub_date:
        sql = """
            SELECT * FROM class_substitution_priorities
            WHERE teacher_id = %s AND (sub_date = %s OR sub_date IS NULL)
            ORDER BY sub_date DESC
        """
        rows = database.fetch_all(sql, (teacher_id, sub_date))
    else:
        sql = "SELECT * FROM class_substitution_priorities WHERE teacher_id = %s"
        rows = database.fetch_all(sql, (teacher_id,))

    pri_map = {}
    for r in rows:
        key = (r["day"], r["period"])
        if key not in pri_map:
            pri_map[key] = r
    return pri_map

