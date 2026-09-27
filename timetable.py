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
