import database
import config

def add_timetable_entry(teacher_id, day, period, class_name, division, subject, room_no="Main Building"):
    """Add a new timetable slot with conflict checking and parallel elective support."""
    subject = subject.strip() if subject else ""
    room_no = room_no.strip() if room_no else "Main Building"

    # Check if teacher is already busy in this slot (teacher can never be double-booked)
    existing_t = database.fetch_one(
        "SELECT * FROM timetable WHERE teacher_id = %s AND day = %s AND period = %s",
        (teacher_id, day, period)
    )
    if existing_t:
        return False, f"Teacher {teacher_id} already has a class in Period {period} on {day}."

    # Check if class already has the exact same subject in this period
    existing_sub = database.fetch_one(
        "SELECT * FROM timetable WHERE class_name = %s AND division = %s AND day = %s AND period = %s AND LOWER(subject) = %s",
        (class_name, division, day, period, subject.lower())
    )
    if existing_sub:
        return False, f"Class {class_name}-{division} already has {subject} scheduled in Period {period} on {day}."

    # Room collision check (if not generic Main Building)
    if room_no.lower() != "main building":
        existing_room = database.fetch_one(
            "SELECT * FROM timetable WHERE day = %s AND period = %s AND LOWER(room_no) = %s",
            (day, period, room_no.lower())
        )
        if existing_room:
            return False, f"Room conflict: Room '{room_no}' is already occupied by {existing_room['subject']} (Class {existing_room['class_name']}-{existing_room['division']}) in Period {period} on {day}."

    sql = """
        INSERT INTO timetable (teacher_id, day, period, class_name, division, subject, room_no)
        VALUES (%s, %s, %s, %s, %s, %s, %s)
    """
    success, result = database.execute_query(sql, (teacher_id, day, period, class_name, division, subject, room_no))
    if success:
        return True, "Timetable entry added successfully."
    return False, f"Database error: {result}"

def update_timetable_entry(timetable_id, teacher_id, day, period, class_name, division, subject, room_no="Main Building"):
    """Update an existing timetable entry with conflict checking."""
    subject = subject.strip() if subject else ""
    room_no = room_no.strip() if room_no else "Main Building"

    # Teacher conflict check
    existing_t = database.fetch_one(
        "SELECT * FROM timetable WHERE teacher_id = %s AND day = %s AND period = %s AND timetable_id != %s",
        (teacher_id, day, period, timetable_id)
    )
    if existing_t:
        return False, f"Teacher {teacher_id} already has a class in Period {period} on {day}."

    # Duplicate subject check in same class-period
    existing_sub = database.fetch_one(
        "SELECT * FROM timetable WHERE class_name = %s AND division = %s AND day = %s AND period = %s AND LOWER(subject) = %s AND timetable_id != %s",
        (class_name, division, day, period, subject.lower(), timetable_id)
    )
    if existing_sub:
        return False, f"Class {class_name}-{division} already has {subject} scheduled in Period {period} on {day}."

    # Room conflict check
    if room_no.lower() != "main building":
        existing_room = database.fetch_one(
            "SELECT * FROM timetable WHERE day = %s AND period = %s AND LOWER(room_no) = %s AND timetable_id != %s",
            (day, period, room_no.lower(), timetable_id)
        )
        if existing_room:
            return False, f"Room conflict: Room '{room_no}' is already occupied by {existing_room['subject']} (Class {existing_room['class_name']}-{existing_room['division']}) in Period {period} on {day}."

    sql = """
        UPDATE timetable
        SET teacher_id = %s, day = %s, period = %s, class_name = %s, division = %s, subject = %s, room_no = %s
        WHERE timetable_id = %s
    """
    success, result = database.execute_query(sql, (teacher_id, day, period, class_name, division, subject, room_no, timetable_id))
    if success:
        return True, "Timetable entry updated successfully."
    return False, f"Database error: {result}"

def delete_timetable_entry(timetable_id):
    """Delete a timetable entry."""
    sql = "DELETE FROM timetable WHERE timetable_id = %s"
    success, result = database.execute_query(sql, (timetable_id,))
    if success:
        return True, "Timetable entry deleted successfully."
    return False, f"Database error: {result}"

def delete_all_timetable_entries(teacher_id=None, day=None):
    """
    Delete all timetable entries, or filter by teacher_id and/or day if provided.
    Returns (success, message, deleted_count).
    """
    conditions = []
    params = []
    if teacher_id and teacher_id != "All Teachers":
        conditions.append("teacher_id = %s")
        params.append(teacher_id)
    if day and day != "All Days":
        conditions.append("day = %s")
        params.append(day)

    where_clause = " WHERE " + " AND ".join(conditions) if conditions else ""

    count_sql = f"SELECT COUNT(*) as cnt FROM timetable{where_clause}"
    count_row = database.fetch_one(count_sql, tuple(params) if params else None)
    count = count_row["cnt"] if count_row else 0

    if count == 0:
        return True, "No timetable entries to delete.", 0

    delete_sql = f"DELETE FROM timetable{where_clause}"
    success, result = database.execute_query(delete_sql, tuple(params) if params else None)
    if success:
        return True, f"Successfully deleted {count} timetable slot(s).", count
    return False, f"Database error: {result}", 0

def get_teacher_timetable(teacher_id, day=None):
    """Get weekly or daily timetable for a specific teacher."""
    if day:
        sql = """
            SELECT t.*, tr.name as teacher_name
            FROM timetable t
            JOIN teachers tr ON t.teacher_id = tr.teacher_id
            WHERE t.teacher_id = %s AND t.day = %s
            ORDER BY t.period ASC
        """
        return database.fetch_all(sql, (teacher_id, day))
    else:
        sql = """
            SELECT t.*, tr.name as teacher_name
            FROM timetable t
            JOIN teachers tr ON t.teacher_id = tr.teacher_id
            WHERE t.teacher_id = %s
            ORDER BY FIELD(t.day, 'Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday'), t.period ASC
        """
        return database.fetch_all(sql, (teacher_id,))

def get_class_timetable(class_name, division, day=None):
    """Get weekly or daily timetable for a specific class."""
    if day:
        sql = """
            SELECT t.*, tr.name as teacher_name
            FROM timetable t
            JOIN teachers tr ON t.teacher_id = tr.teacher_id
            WHERE t.class_name = %s AND t.division = %s AND t.day = %s
            ORDER BY t.period ASC
        """
        return database.fetch_all(sql, (class_name, division, day))
    else:
        sql = """
            SELECT t.*, tr.name as teacher_name
            FROM timetable t
            JOIN teachers tr ON t.teacher_id = tr.teacher_id
            WHERE t.class_name = %s AND t.division = %s
            ORDER BY FIELD(t.day, 'Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday'), t.period ASC
        """
        return database.fetch_all(sql, (class_name, division))

def get_all_timetables():
    """Fetch master timetable list."""
    sql = """
        SELECT t.*, tr.name as teacher_name
        FROM timetable t
        JOIN teachers tr ON t.teacher_id = tr.teacher_id
        ORDER BY FIELD(t.day, 'Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday'), t.period ASC, t.class_name ASC
    """
    return database.fetch_all(sql)

def get_free_teachers(day, period):
    """Find all active teachers who do NOT have a regular class scheduled in period P on day D."""
    sql = """
        SELECT tr.*
        FROM teachers tr
        WHERE tr.status = 'ACTIVE'
        AND tr.teacher_id NOT IN (
            SELECT teacher_id
            FROM timetable
            WHERE day = %s AND period = %s
        )
        ORDER BY tr.name ASC
    """
    return database.fetch_all(sql, (day, period))

def get_teachers_for_class(class_name, division):
    """Find all teachers who normally teach any subject to a given class."""
    sql = """
        SELECT DISTINCT tr.teacher_id, tr.name, tr.subject as primary_subject, t.subject as taught_subject
        FROM timetable t
        JOIN teachers tr ON t.teacher_id = tr.teacher_id
        WHERE t.class_name = %s AND t.division = %s AND tr.status = 'ACTIVE'
    """
    return database.fetch_all(sql, (class_name, division))

def get_teachers_by_subject(subject):
    """Find all teachers who teach a specific subject (by primary subject or scheduled subject)."""
    sql = """
        SELECT DISTINCT tr.teacher_id, tr.name, tr.subject
        FROM teachers tr
        LEFT JOIN timetable t ON tr.teacher_id = t.teacher_id
        WHERE tr.status = 'ACTIVE' AND (LOWER(tr.subject) = LOWER(%s) OR LOWER(t.subject) = LOWER(%s))
    """
    return database.fetch_all(sql, (subject, subject))

import re

ROMAN_TO_NUM = {
    "XII": "12", "XI": "11", "X": "10", "IX": "9",
    "VIII": "8", "VII": "7", "VI": "6", "V": "5",
    "IV": "4", "III": "3", "II": "2", "I": "1"
}

def parse_class_division(text):
    """
    Parses class and division strings commonly found in school paper timetables (like aSc Timetables).
    Examples:
      'IIC'     -> ('2', 'C')
      'IVA'     -> ('4', 'A')
      'IA'      -> ('1', 'A')
      '2C'      -> ('2', 'C')
      '10-A'    -> ('10', 'A')
      'XII-SCI' -> ('12', 'SCI')
      '8 B'     -> ('8', 'B')
    Returns (class_name, division) or (None, None).
    """
    if not text:
        return None, None
    text = str(text).strip().upper().replace("CLASS", "").strip()
    if not text or text in ("-", "FREE", "NIL", "NONE", "BREAK", "LUNCH"):
        return None, None

    # Check Roman numerals (ordered longest first to prevent 'I' matching 'II')
    for roman, num in sorted(ROMAN_TO_NUM.items(), key=lambda x: -len(x[0])):
        if text.startswith(roman):
            div = text[len(roman):].strip(" -_./")
            return num, div or "A"

    # Check standard Arabic numerals (e.g. 1A, 2C, 10-B)
    match = re.match(r"^(\d+)\s*[-_ /]*\s*([A-Za-z]+)?$", text)
    if match:
        cname = match.group(1)
        div = (match.group(2) or "A").upper()
        return cname, div

    return None, None

def parse_class_and_room(raw_text, default_room="Room 101"):
    """
    Parses class, division, and optional room from a string.
    Examples:
      'IIC / Lab 1'    -> ('2', 'C', 'Lab 1')
      'IVA @ Room 104' -> ('4', 'A', 'Room 104')
      'IA (101)'       -> ('1', 'A', '101')
      'IVB:4b'         -> ('4', 'B', '4b')
      'IIC 2c'         -> ('2', 'C', '2c')
      'IIC\n2c'        -> ('2', 'C', '2c')
      '2C'             -> ('2', 'C', default_room)
    """
    raw_text = str(raw_text).strip()
    if not raw_text or raw_text in ("-", "FREE", "NIL", "NONE", "BREAK", "LUNCH"):
        return None, None, None

    room = default_room
    if "\n" in raw_text:
        parts = raw_text.split("\n", 1)
        raw_text, room_part = parts[0].strip(), parts[1].strip()
        room = room_part or default_room
    elif "/" in raw_text:
        parts = raw_text.split("/", 1)
        raw_text, room_part = parts[0].strip(), parts[1].strip()
        room = room_part or default_room
    elif "@" in raw_text:
        parts = raw_text.split("@", 1)
        raw_text, room_part = parts[0].strip(), parts[1].strip()
        room = room_part or default_room
    elif ":" in raw_text and not raw_text.startswith("P"):
        parts = raw_text.split(":", 1)
        raw_text, room_part = parts[0].strip(), parts[1].strip()
        room = room_part or default_room
    elif "(" in raw_text and ")" in raw_text:
        m = re.match(r"^(.*?)\((.*?)\)$", raw_text)
        if m:
            raw_text = m.group(1).strip()
            room = m.group(2).strip() or default_room
    elif "[" in raw_text and "]" in raw_text:
        m = re.match(r"^(.*?)\[(.*?)\]$", raw_text)
        if m:
            raw_text = m.group(1).strip()
            room = m.group(2).strip() or default_room
    else:
        # Check space separating class+div from room (e.g. 'IIC 2c' or 'IVA Lab 1')
        parts = raw_text.split(None, 1)
        if len(parts) == 2:
            m_attached = re.match(r"^(?:[0-9]{1,2}[-_]?[A-Za-z]|(?:X{0,2}(?:IX|IV|V?I{1,3}))[-_]?[A-Ea-e])$", parts[0], re.IGNORECASE)
            if m_attached:
                raw_text = parts[0].strip()
                room = parts[1].strip() or default_room

    cname, div = parse_class_division(raw_text)
    if not cname:
        return None, None, None
    return cname, div, room

def get_class_default_rooms():
    """
    Returns a dictionary mapping 'class-div' -> most common room_no from the database.
    e.g. {'1-A': '1a', '1-B': '1b', '2-C': '2c', '10-A': '10a'}
    """
    try:
        sql = """
            SELECT class_name, division, room_no, COUNT(*) as cnt
            FROM timetable
            WHERE room_no IS NOT NULL AND room_no != ''
            GROUP BY class_name, division, room_no
            ORDER BY class_name, division, cnt DESC
        """
        rows = database.fetch_all(sql)
        class_rooms = {}
        for r in rows:
            key = f"{r['class_name']}-{r['division']}".upper()
            if key not in class_rooms:
                class_rooms[key] = r["room_no"]
        return class_rooms
    except Exception:
        return {}

def get_teacher_weekly_grid(teacher_id):
    """
    Returns a dictionary mapping (day, period) -> slot info dict for a given teacher.
    e.g. {('Monday', 2): {'display': '2C', 'subject': 'IT', 'room_no': '2c', ...}}
    """
    slots = get_teacher_timetable(teacher_id)
    grid = {}
    for s in slots:
        grid[(s["day"], s["period"])] = {
            "timetable_id": s["timetable_id"],
            "class_name": s["class_name"],
            "division": s["division"],
            "display": f"{s['class_name']}{s['division']}",
            "subject": s["subject"],
            "room_no": s["room_no"]
        }
    return grid

def save_teacher_weekly_grid(teacher_id, grid_data, default_subject=None, default_room="Room 101", clear_existing=False):
    """
    Saves or updates a full weekly grid for a teacher with per-slot custom room support.
    grid_data: dict of (day, period) -> raw_string or dict {"class": ..., "room": ...}
    clear_existing: if True, removes all existing timetable entries for this teacher before saving.
    Returns (success, message, added_count, errors_list)
    """
    if clear_existing:
        delete_all_timetable_entries(teacher_id, None)

    teacher = database.fetch_one("SELECT * FROM teachers WHERE teacher_id = %s", (teacher_id,))
    if not teacher:
        return False, f"Teacher '{teacher_id}' not found.", 0, []

    subject = default_subject or teacher["subject"] or "General"
    class_room_map = get_class_default_rooms()
    added = 0
    errors = []

    for (day, period), val in grid_data.items():
        if not val:
            continue
        if isinstance(val, dict):
            raw_text = val.get("class", "")
            slot_subj = val.get("subject") or subject
            slot_room = val.get("room")
        else:
            raw_text = str(val).strip()
            slot_subj = subject
            slot_room = None

        cname, div, extracted_room = parse_class_and_room(raw_text, default_room=default_room)
        if not cname:
            continue

        # If a specific room was given in the dict or in the text, use it;
        # otherwise fallback to the class's standard homeroom or default_room
        if slot_room and slot_room.strip():
            final_room = slot_room.strip()
        elif extracted_room and extracted_room != default_room:
            final_room = extracted_room
        else:
            class_key = f"{cname}-{div}".upper()
            final_room = class_room_map.get(class_key) or default_room

        ok, msg = add_timetable_entry(teacher_id, day, period, cname, div, slot_subj, final_room)
        if ok:
            added += 1
        else:
            # If slot already exists for this teacher on this day/period, update it
            existing = database.fetch_one(
                "SELECT * FROM timetable WHERE teacher_id = %s AND day = %s AND period = %s",
                (teacher_id, day, period)
            )
            if existing:
                upd_ok, upd_msg = update_timetable_entry(existing["timetable_id"], teacher_id, day, period, cname, div, slot_subj, final_room)
                if upd_ok:
                    added += 1
                else:
                    errors.append(f"{day} P{period} ({cname}-{div} in {final_room}): {upd_msg}")
            else:
                errors.append(f"{day} P{period} ({cname}-{div} in {final_room}): {msg}")

    summary_msg = f"Saved {added} slot(s) for {teacher['name']}."
    if errors:
        summary_msg += f" ({len(errors)} conflict(s) encountered)."
    return True, summary_msg, added, errors
