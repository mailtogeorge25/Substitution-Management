import datetime
import random
import config
import database
import leave

def is_physical_education_teacher(subject_str):
    """Check if teacher's subject represents Physical Education / PET / Sports."""
    if not subject_str:
        return False
    s = subject_str.strip().lower()
    return any(k in s for k in ["physical education", "p.e", "pet", "sports", "games"]) or s == "pt"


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
    all_teachers = database.fetch_all(sql_teachers, (absent_teacher_id,)) or []

    # Pre-fetch confirmed substitutions for sub_date_str to count existing duties
    subs_today_records = database.fetch_all(
        "SELECT substitute_teacher_id FROM substitutions WHERE sub_date = %s AND status = 'CONFIRMED'",
        (sub_date_str,)
    ) or []
    sub_count_by_tid = {}
    for row in subs_today_records:
        s_tid = str(row.get("substitute_teacher_id", ""))
        sub_count_by_tid[s_tid] = sub_count_by_tid.get(s_tid, 0) + 1

    teacher_sub_map = {str(t["teacher_id"]): t.get("subject", "") for t in all_teachers}
    total_pe_subs_today = sum(
        1 for row in subs_today_records
        if is_physical_education_teacher(teacher_sub_map.get(str(row.get("substitute_teacher_id", ""))))
    )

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
            import timetable as tt_mod
            is_combined_cand = (
                tt_mod.is_senior_computer_elective(class_name, division, subject) and
                tt_mod.is_senior_computer_elective(existing_sub["class_name"], existing_sub["division"], existing_sub["subject"]) and
                existing_sub.get("absent_teacher_id") == absent_teacher_id
            )
            if not is_combined_cand:
                continue

        # --- CANDIDATE IS COMPLETELY FREE & NON-OVERLAPPING ---
        subs_today = sub_count_by_tid.get(str(tid), 0)

        # Physical Education (PT) Duty Quota & Regulated Policy
        is_pe_teacher = is_physical_education_teacher(tsubject)
        is_subject_pe = is_physical_education_teacher(subject)

        pe_quota_exceeded = False
        if is_pe_teacher and not is_subject_pe:
            max_pe_per_teacher = getattr(config, "MAX_PE_SUBS_PER_TEACHER_PER_DAY", 2)
            max_total_pe = getattr(config, "MAX_TOTAL_PE_SUBS_PER_DAY", 3)
            if subs_today >= max_pe_per_teacher or total_pe_subs_today >= max_total_pe:
                pe_quota_exceeded = True

        score = 0
        reasons = []

        # Rule 0: Priority Class Request (Candidate teacher designated this class as their Priority Class)
        pri_class = get_teacher_priority_class(tid)
        is_priority_request = False
        if pri_class and pri_class["class_name"] == class_name and pri_class["division"] == division:
            is_priority_request = True
            score += 300
            reasons.append(f"⭐ Priority Class Request (Designated Class {class_name}-{division})")

        # Rule 1: Same Class Teacher (normally teaches another subject to affected class)
        class_teaching_entry = database.fetch_one(
            "SELECT DISTINCT subject FROM timetable WHERE teacher_id = %s AND class_name = %s AND division = %s LIMIT 1",
            (tid, class_name, division)
        )
        is_same_class = False
        if class_teaching_entry:
            is_same_class = True
            score += 100
            reasons.append(f"Teaches Class {class_name}-{division} ({class_teaching_entry['subject']})")

        # Rule 2: Same Subject Teacher
        is_same_subject = (tsubject.strip().lower() == subject.strip().lower()) if (tsubject and subject) else False
        if is_same_subject:
            score += 50
            reasons.append(f"Teaches {tsubject}")

        # Rule PE: Physical Education Substitution (Regulated & Flexible)
        if is_pe_teacher and getattr(config, "ENABLE_PE_UNIVERSAL_SUBSTITUTION", True):
            if is_subject_pe:
                pe_boost = 60
                reasons.append(f"🏅 PE Specialist for Physical Education Class (+{pe_boost})")
                score += pe_boost
            elif pe_quota_exceeded:
                # Soft Quota Reached: Available as fallback so classes are never left unattended
                pe_demote = 20
                reasons.append(f"⚠️ PT Quota Reached (Fallback Candidate, -{pe_demote})")
                score -= pe_demote
            else:
                min_b = getattr(config, "PE_RANDOM_MIN_BOOST", 15)
                max_b = getattr(config, "PE_RANDOM_MAX_BOOST", 30)
                pe_boost = random.randint(min_b, max_b)
                reasons.append(f"🏅 Physical Education Activity (+{pe_boost})")
                score += pe_boost

        # Rule 3: Other Free Teacher
        if not is_same_class and not is_same_subject and not is_priority_request and not is_pe_teacher:
            score += 10
            reasons.append(f"Free in Period {period}")

        # Rule 4: Substitution Workload Balancing
        penalty_per_sub = 20 if is_pe_teacher else 15
        score -= (subs_today * penalty_per_sub)

        # Priority Rating Label
        if is_priority_request:
            priority = "⭐ Priority Choice"
        elif is_same_class:
            priority = "High"
        elif is_pe_teacher:
            if is_subject_pe:
                priority = "PE Specialist"
            elif pe_quota_exceeded:
                priority = "PE (Quota Reached - Fallback)"
            else:
                priority = "PE / Sports (Activity)"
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
            "subs_today": subs_today,
            "is_priority_request": is_priority_request,
            "is_pe_teacher": is_pe_teacher,
            "tie_breaker": random.random()
        })

    # Sort candidates by score DESC, then subs_today ASC, then random tie-breaker, then name ASC
    candidates.sort(key=lambda x: (-x["score"], x["subs_today"], x.get("tie_breaker", 0), x["name"]))

    return candidates

def check_substitution_conflict(substitute_teacher_id, sub_date_str, period, class_name=None, division=None, subject=None, absent_teacher_id=None):
    """Enforces strict non-overlapping validation before confirming a substitute, with allowable unified substitute for combined senior batches."""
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
        import timetable as tt_mod
        if class_name and subject:
            # Allow unified substitute across combined senior computer batch (e.g. 11-SCI Computer + 11-COM in Lab)
            if (tt_mod.is_senior_computer_elective(class_name, division, subject) and
                tt_mod.is_senior_computer_elective(existing_sub["class_name"], existing_sub["division"], existing_sub["subject"]) and
                (absent_teacher_id is None or existing_sub.get("absent_teacher_id") == absent_teacher_id)):
                return False, "Allowed unified substitute for combined senior elective."

            # Allow unified substitute across combined music classes in a single room
            if (tt_mod.is_music_subject(subject) and
                tt_mod.is_music_subject(existing_sub["subject"]) and
                (absent_teacher_id is None or existing_sub.get("absent_teacher_id") == absent_teacher_id)):
                return False, "Allowed unified substitute for combined music classes in a single room."
        return True, f"Overlap Conflict: Teacher is already assigned to substitute in Class {existing_sub['class_name']}-{existing_sub['division']} during Period {period}."

    return False, "No conflict detected."

def is_class_slot_substituted(sub_date_str, period, class_name, division, absent_teacher_id=None, subject=None):
    """
    Checks if a specific class period is already substituted on a date.
    Optionally filters by absent_teacher_id or subject to support parallel elective slots.
    Returns the existing substitution dictionary with substitute details, or None.
    """
    conditions = [
        "s.sub_date = %s",
        "s.period = %s",
        "s.class_name = %s",
        "s.division = %s",
        "s.status = 'CONFIRMED'"
    ]
    params = [sub_date_str, period, class_name, division]

    if absent_teacher_id:
        conditions.append("s.absent_teacher_id = %s")
        params.append(absent_teacher_id)
    elif subject:
        conditions.append("LOWER(s.subject) = %s")
        params.append(subject.strip().lower())

    sql = f"""
        SELECT s.*, tr.name as substitute_teacher_name, tr.subject as substitute_subject
        FROM substitutions s
        JOIN teachers tr ON s.substitute_teacher_id = tr.teacher_id
        WHERE {" AND ".join(conditions)}
    """
    return database.fetch_one(sql, tuple(params))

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
    Automatically coordinates unified substitute for combined senior elective batches (e.g. 11-SCI CS + 11-COM in Lab).

    STRICT GUARANTEE:
    Once a class slot for an absent teacher/subject is substituted, it CANNOT be substituted again unless explicitly cancelled/reassigned.
    """
    # 1. Rule Check: Slot already substituted?
    existing_sub = is_class_slot_substituted(sub_date_str, period, class_name, division, absent_teacher_id=absent_teacher_id, subject=subject)
    if existing_sub and not allow_reassign:
        return False, f"Rule Enforced: Class {class_name}-{division} {subject} (Period {period}) is already substituted on {sub_date_str} by {existing_sub['substitute_teacher_name']}. Once a class is substituted, it cannot be substituted again."

    # 2. Daily limit per class section check (if configured in config.MAX_SUBS_PER_CLASS_PER_DAY)
    max_daily = getattr(config, "MAX_SUBS_PER_CLASS_PER_DAY", None)
    if max_daily is not None:
        today_subs = get_class_substitutions_today(sub_date_str, class_name, division)
        today_subs_other = [s for s in today_subs if s["period"] != period]
        if len(today_subs_other) >= max_daily:
            prev_sub = today_subs_other[0]
            return False, f"Rule Enforced: Class {class_name}-{division} has already received a substitution today (Period {prev_sub['period']} by {prev_sub['substitute_teacher_name']}). Once a class is substituted, it cannot be substituted again today."

    # 3. Check teacher conflicts with combined elective exemption
    has_conflict, error_msg = check_substitution_conflict(
        substitute_teacher_id, sub_date_str, period,
        class_name=class_name, division=division, subject=subject, absent_teacher_id=absent_teacher_id
    )
    if has_conflict:
        return False, error_msg

    # 4. If reassigning explicitly, delete old record first
    if allow_reassign and existing_sub:
        database.execute_query(
            "DELETE FROM substitutions WHERE sub_date = %s AND period = %s AND class_name = %s AND division = %s AND absent_teacher_id = %s",
            (sub_date_str, period, class_name, division, absent_teacher_id)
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
        # 5. Auto-sync unified substitute for paired combined elective slot or combined music classes
        import timetable as tt_mod
        if tt_mod.is_senior_computer_elective(class_name, division, subject) or tt_mod.is_music_subject(subject):
            try:
                dt = datetime.datetime.strptime(sub_date_str, "%Y-%m-%d")
                day_name = dt.strftime("%A")
                companion_slots = database.fetch_all(
                    "SELECT * FROM timetable WHERE teacher_id = %s AND day = %s AND period = %s AND NOT (class_name = %s AND division = %s)",
                    (absent_teacher_id, day_name, period, class_name, division)
                )
                for cs in companion_slots:
                    is_cs_companion = (tt_mod.is_senior_computer_elective(class_name, division, subject) and 
                                       tt_mod.is_senior_computer_elective(cs["class_name"], cs["division"], cs["subject"]))
                    is_music_companion = (tt_mod.is_music_subject(subject) and tt_mod.is_music_subject(cs["subject"]))

                    if is_cs_companion or is_music_companion:
                        c_existing = is_class_slot_substituted(sub_date_str, period, cs["class_name"], cs["division"], absent_teacher_id=absent_teacher_id, subject=cs["subject"])
                        if not c_existing:
                            s_lower = (subject or "").lower()
                            if is_music_companion:
                                c_reason = f"🎵 Unified Substitute: Combined Music classes in single room with Class {class_name}-{division}."
                            elif "english" in s_lower:
                                c_reason = f"⚡ Unified Substitute: Combined Class {class_name} Science & Commerce English batch with Class {class_name}-{division}."
                            elif any(k in s_lower for k in ["physical", "pe", "sports", "pt"]):
                                c_reason = f"⚡ Unified Substitute: Combined Class {class_name} Science & Commerce PE batch on Ground with Class {class_name}-{division}."
                            else:
                                c_reason = f"⚡ Unified Substitute: Combined Senior Computer batch (+1 CS & +1 COM in Lab) with Class {class_name}-{division}."
                            database.execute_query(
                                "INSERT INTO substitutions (sub_date, period, class_name, division, subject, absent_teacher_id, substitute_teacher_id, status, assigned_by, reason_assigned) VALUES (%s, %s, %s, %s, %s, %s, %s, 'CONFIRMED', %s, %s)",
                                (sub_date_str, period, cs["class_name"], cs["division"], cs["subject"], absent_teacher_id, substitute_teacher_id, assigned_by, c_reason)
                            )
            except Exception:
                pass

        return True, "Substitution confirmed successfully."
    return False, f"Database error: {result}"

def auto_assign_all_substitutions_for_date(sub_date_str, target_absent_teacher_id=None, assigned_by="1_CLICK_AUTO_SYSTEM", progress_callback=None):
    """
    Single-click automated substitution engine.
    Finds all absent teachers and affected slots for sub_date_str, evaluates candidate priority
    with strict non-overlapping constraints, and confirms optimal substitutions in a single operation.
    Optionally reports real-time progress via progress_callback(current_idx, total_slots, slot_info, action_status, message, stats_dict).
    """
    if target_absent_teacher_id:
        absent_teachers = [{"teacher_id": target_absent_teacher_id}]
    else:
        absent_leaves = leave.get_all_leaves(sub_date_str)
        if not absent_leaves:
            if progress_callback:
                progress_callback(0, 0, None, "COMPLETE", "No teachers marked on leave for this date.", {"assigned": 0, "skipped": 0, "unassigned": 0})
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

    # Order affected slots by Period ASC, Class ASC
    all_affected_slots.sort(key=lambda s: (s["period"], s["class_name"], s["division"]))
    total_slots = len(all_affected_slots)

    if progress_callback:
        progress_callback(0, total_slots, None, "START", f"Detected {total_slots} affected period slots to evaluate.", {"assigned": 0, "skipped": 0, "unassigned": 0})

    for idx, slot in enumerate(all_affected_slots, start=1):
        absent_tid = slot["teacher_id"]
        period = slot["period"]
        cname = slot["class_name"]
        div = slot["division"]
        subject = slot["subject"]
        priority_level = slot.get("priority_level", "NORMAL")
        instructions = slot.get("instructions", "")

        # Rule Check 1: Once a class slot is substituted, it must NOT be substituted again
        existing_sub = is_class_slot_substituted(sub_date_str, period, cname, div, absent_teacher_id=absent_tid, subject=subject)
        if existing_sub:
            skipped_count += 1
            is_unified = "Unified Substitute" in (existing_sub.get("reason_assigned") or "")
            tag = "⚡ Unified Lab Batch Protected" if is_unified else "Protected"
            msg_skip = f"⏭ Period {period} (Class {cname}-{div} {subject}): Substituted by {existing_sub['substitute_teacher_name']} ({tag})."
            summary_details.append(msg_skip)
            if progress_callback:
                progress_callback(idx, total_slots, slot, "SKIPPED", msg_skip, {"assigned": assigned_count, "skipped": skipped_count, "unassigned": unassigned_count})
            continue

        # Rule Check 2: Check daily limit per class if enabled
        max_daily = getattr(config, "MAX_SUBS_PER_CLASS_PER_DAY", None)
        if max_daily is not None:
            today_subs = get_class_substitutions_today(sub_date_str, cname, div)
            if len(today_subs) >= max_daily:
                skipped_count += 1
                msg_limit = f"⏭ Period {period} (Class {cname}-{div}): Class reached daily limit (Already substituted in Period {today_subs[0]['period']})."
                summary_details.append(msg_limit)
                if progress_callback:
                    progress_callback(idx, total_slots, slot, "SKIPPED", msg_limit, {"assigned": assigned_count, "skipped": skipped_count, "unassigned": unassigned_count})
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
            msg_none = f"❌ Period {period} (Class {cname}-{div} {subject}): No available non-overlapping free teacher."
            summary_details.append(msg_none)
            if progress_callback:
                progress_callback(idx, total_slots, slot, "UNASSIGNED", msg_none, {"assigned": assigned_count, "skipped": skipped_count, "unassigned": unassigned_count})
            continue

        # Pick top-ranked non-overlapping candidate
        best_cand = candidates[0]

        is_pri_req = best_cand.get("is_priority_request", False)
        is_pe = best_cand.get("is_pe_teacher", False)
        pri_note = "[⭐ TEACHER PRIORITY REQUEST] " if is_pri_req else ("[🏅 PE ACTIVITY] " if is_pe else "")
        assignment_reason = f"1-Click Auto {pri_note}({best_cand['priority']}): {best_cand['reason']}".strip()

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

        pri_badge = " [⭐ Priority Request Filled]" if is_pri_req else (" [🏅 PE Universal Substitution]" if is_pe else "")
        if success:
            assigned_count += 1
            msg_ok = f"✔ Period {period} (Class {cname}-{div} {subject}){pri_badge}: Assigned {best_cand['name']} [{best_cand['priority']}]"
            summary_details.append(msg_ok)
            if progress_callback:
                progress_callback(idx, total_slots, slot, "ASSIGNED", msg_ok, {"assigned": assigned_count, "skipped": skipped_count, "unassigned": unassigned_count})
        else:
            unassigned_count += 1
            msg_err = f"⚠️ Period {period} (Class {cname}-{div}): Failed ({msg})"
            summary_details.append(msg_err)
            if progress_callback:
                progress_callback(idx, total_slots, slot, "ERROR", msg_err, {"assigned": assigned_count, "skipped": skipped_count, "unassigned": unassigned_count})

    if progress_callback:
        progress_callback(total_slots, total_slots, None, "COMPLETE", "1-Click Auto Allocation Complete.", {"assigned": assigned_count, "skipped": skipped_count, "unassigned": unassigned_count})

    return assigned_count, skipped_count, unassigned_count, summary_details

def get_substitutions_by_date(sub_date_str):
    """Retrieve all confirmed substitutions for a given date."""
    sql = """
        SELECT s.*, 
               t_abs.name as absent_teacher_name, 
               t_sub.name as substitute_teacher_name,
               t_sub.subject as substitute_subject,
               (SELECT room_no FROM timetable tt 
                WHERE tt.teacher_id = s.absent_teacher_id 
                  AND tt.period = s.period 
                  AND tt.class_name = s.class_name 
                  AND tt.division = s.division 
                LIMIT 1) as room_no
        FROM substitutions s
        JOIN teachers t_abs ON s.absent_teacher_id = t_abs.teacher_id
        JOIN teachers t_sub ON s.substitute_teacher_id = t_sub.teacher_id
        WHERE s.sub_date = %s AND s.status = 'CONFIRMED'
        ORDER BY s.period ASC, s.class_name ASC
    """
    return database.fetch_all(sql, (sub_date_str,))

def get_substitutions_by_date_range(start_date_str, end_date_str):
    """Retrieve all confirmed substitutions between two dates (inclusive). Used for weekly/monthly reports."""
    sql = """
        SELECT s.*,
               t_abs.name as absent_teacher_name,
               t_sub.name as substitute_teacher_name,
               t_sub.subject as substitute_subject,
               (SELECT room_no FROM timetable tt 
                WHERE tt.teacher_id = s.absent_teacher_id 
                  AND tt.period = s.period 
                  AND tt.class_name = s.class_name 
                  AND tt.division = s.division 
                LIMIT 1) as room_no
        FROM substitutions s
        JOIN teachers t_abs ON s.absent_teacher_id = t_abs.teacher_id
        JOIN teachers t_sub ON s.substitute_teacher_id = t_sub.teacher_id
        WHERE s.sub_date BETWEEN %s AND %s AND s.status = 'CONFIRMED'
        ORDER BY s.sub_date ASC, s.period ASC, s.class_name ASC
    """
    return database.fetch_all(sql, (start_date_str, end_date_str))

def get_leave_summary_by_range(start_date_str, end_date_str):
    """Count leaves and list absent teachers in a date range. Used for weekly/monthly reports."""
    sql = """
        SELECT l.leave_date, tr.name as teacher_name, tr.teacher_id,
               l.leave_type, l.reason, l.status
        FROM leave_records l
        JOIN teachers tr ON l.teacher_id = tr.teacher_id
        WHERE l.leave_date BETWEEN %s AND %s
        ORDER BY l.leave_date ASC, tr.name ASC
    """
    return database.fetch_all(sql, (start_date_str, end_date_str))

def get_substitutions_by_teacher(teacher_id, sub_date_str):
    """Retrieve substitution duties assigned to a specific teacher on a date."""
    sql = """
        SELECT s.*, t_abs.name as absent_teacher_name,
               (SELECT room_no FROM timetable tt 
                WHERE tt.teacher_id = s.absent_teacher_id 
                  AND tt.period = s.period 
                  AND tt.class_name = s.class_name 
                  AND tt.division = s.division 
                LIMIT 1) as room_no
        FROM substitutions s
        JOIN teachers t_abs ON s.absent_teacher_id = t_abs.teacher_id
        WHERE s.substitute_teacher_id = %s AND s.sub_date = %s AND s.status = 'CONFIRMED'
        ORDER BY s.period ASC
    """
    return database.fetch_all(sql, (teacher_id, sub_date_str))

def confirm_substitution_by_teacher(sub_id, teacher_id):
    """
    Allows assigned teacher to confirm acceptance of a substitution duty.
    Note: Teachers cannot decline substitution duties — confirmation only.
    """
    sub = database.fetch_one("SELECT * FROM substitutions WHERE sub_id = %s", (sub_id,))
    if not sub:
        return False, "Substitution assignment not found."
    
    sub_tid = str(sub.get("substitute_teacher_id") or "").strip().upper()
    req_tid = str(teacher_id or "").strip().upper()
    if sub_tid != req_tid:
        return False, f"Unauthorized: This duty is assigned to {sub_tid}, not {req_tid}."
    
    now_ts = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    sql = """
        UPDATE substitutions 
        SET teacher_confirmed = 1, teacher_confirmed_at = %s 
        WHERE sub_id = %s
    """
    success, result = database.execute_query(sql, (now_ts, sub_id))
    if success:
        return True, "Substitution duty confirmed and acknowledged successfully."
    return False, f"Database error: {result}"

def cancel_substitution(sub_id):
    """Cancel a substitution duty."""
    sql = "DELETE FROM substitutions WHERE sub_id = %s"
    success, result = database.execute_query(sql, (sub_id,))
    if success:
        return True, "Substitution cancelled successfully."
    return False, f"Database error: {result}"

# =====================================================================
# TEACHER PRIORITY CLASS MANAGEMENT
# =====================================================================

def get_classes_taught_by_teacher(teacher_id):
    """Fetches list of distinct (class_name, division) taught by the teacher."""
    sql = """
        SELECT DISTINCT class_name, division
        FROM timetable
        WHERE teacher_id = %s
        ORDER BY class_name ASC, division ASC
    """
    return database.fetch_all(sql, (teacher_id,))

def get_teacher_priority_class(teacher_id):
    """Retrieves the single priority class chosen by the teacher, or None."""
    sql = "SELECT * FROM teacher_priority_class WHERE teacher_id = %s"
    return database.fetch_one(sql, (teacher_id,))

def set_teacher_priority_class(teacher_id, class_name, division):
    """Sets the teacher's single priority class for substitution."""
    sql = """
        INSERT INTO teacher_priority_class (teacher_id, class_name, division)
        VALUES (%s, %s, %s)
        ON DUPLICATE KEY UPDATE class_name = VALUES(class_name), division = VALUES(division)
    """
    success, result = database.execute_query(sql, (teacher_id, class_name, division))
    if success:
        return True, f"Class {class_name}-{division} set as your priority class."
    return False, f"Database error: {result}"

def clear_teacher_priority_class(teacher_id):
    """Clears the teacher's priority class."""
    sql = "DELETE FROM teacher_priority_class WHERE teacher_id = %s"
    success, result = database.execute_query(sql, (teacher_id,))
    if success:
        return True, "Priority class cleared."
    return False, f"Database error: {result}"

