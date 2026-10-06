import database
import config

SHARED_FACILITIES = {
    "main building", "ground", "playground", "sports ground", "open ground",
    "campus", "field", "hall", "auditorium", "activity room", "shared",
    "music room", "music hall", "music studio", "music lab"
}

def is_shared_facility(room_name):
    """Check if location represents an outdoor or shared multi-batch facility."""
    if not room_name:
        return True
    rn = room_name.strip().lower()
    return any(sf in rn for sf in SHARED_FACILITIES)

def is_music_subject(subject):
    """Check if subject represents Music / Vocal / Instrumental."""
    if not subject:
        return False
    s = str(subject).strip().lower()
    return any(k in s for k in ["music", "vocal", "instrumental", "choir", "band"])

def is_senior_combined_subject(class_name, division, subject):
    """
    Identifies senior secondary subjects that are taken as combined/joint sessions across Science & Commerce:
    - English: Class 11/12 Science & Commerce attend completely together.
    - Physical Education: Class 11/12 Science & Commerce attend completely together (on Ground).
    - Computer Science / IT: 11-SCI Computer + 11-COM in Lab, with 11-SCI Bio split.
    """
    if str(class_name) in ["11", "12"]:
        sub_norm = (subject or "").strip().lower()
        if "english" in sub_norm:
            return True
        if any(k in sub_norm for k in ["physical education", "pe", "sports", "games", "pt"]):
            return True
        if any(k in sub_norm for k in ["computer", "it", "informatics", "ip"]):
            return True
    return False

def is_senior_computer_elective(class_name, division, subject):
    """Compatibility alias for senior combined subjects."""
    return is_senior_combined_subject(class_name, division, subject)

def get_split_class_notes(class_name, division, subject, day=None, period=None):
    """
    Returns student movement and batch combining notes for senior classes and music classes:
    - Music: Multi-class combined music session in a single room.
    - English: Science & Commerce attend completely together.
    - Physical Education: Science & Commerce attend completely together on Ground.
    - Computer / Biology: Computer students combine with Commerce; Bio students move to Bio Lab.
    """
    sub_norm = (subject or "").strip().lower()
    if is_music_subject(sub_norm):
        return "🎵 Combined Music Session: Multi-class music session conducted together in a single room."

    c_str = str(class_name).strip()
    d_str = str(division).strip().upper()

    if c_str in ["11", "12"]:
        # 1. English joint attendance
        if "english" in sub_norm:
            return f"⚡ Combined Class: Class {c_str} Science & Class {c_str} Commerce attend English completely together."

        # 2. Physical Education joint attendance
        if any(k in sub_norm for k in ["physical education", "pe", "sports", "games", "pt"]):
            return f"⚡ Combined PE Class: Class {c_str} Science & Class {c_str} Commerce attend Physical Education completely together on Ground."

        # 3. Computer Science / Biology Elective Split in Class 11
        if c_str == "11" and d_str == "SCI":
            if any(k in sub_norm for k in ["computer", "it", "ip"]):
                return "⚡ Combined Elective: 11-SCI Computer students combine with whole 11-COM in Lab. (11-SCI Biology students move to Bio Lab)."
            if "bio" in sub_norm:
                return "⚡ Split Elective: Biology students move to Bio Lab. (Computer students combine with 11-COM in Lab)."
        elif c_str == "11" and d_str == "COM":
            if any(k in sub_norm for k in ["computer", "it", "ip"]) or "comp" in sub_norm:
                return "⚡ Combined Elective: Whole 11-COM combines with 11-SCI Computer students in Computer Lab."
        elif c_str == "12" and d_str == "SCI":
            if any(k in sub_norm for k in ["computer", "it", "ip"]):
                return "⚡ Senior Computer Lab Session (Combined Senior Lab with +1 Computer students in Lab)."

    return None

def is_valid_combined_session(teacher_id, day, period, class_name, division, subject, room_no="Main Building", exclude_timetable_id=None):
    """
    Determines if an existing class for this teacher in (day, period) is an allowable combined class session.
    Allows:
    - Music: Teacher taking multiple classes simultaneously in a single room.
    - English: 11-SCI + 11-COM or 12-SCI + 12-COM attending completely together.
    - Physical Education: 11-SCI + 11-COM or 12-SCI + 12-COM attending completely together on Ground.
    - Senior Computer Electives: 11-SCI (Computer) + 11-COM (Computer) and/or 12-SCI (Computer) in Lab.
    """
    sql = "SELECT * FROM timetable WHERE teacher_id = %s AND day = %s AND period = %s"
    params = [teacher_id, day, period]
    if exclude_timetable_id:
        sql += " AND timetable_id != %s"
        params.append(exclude_timetable_id)

    existing_slots = database.fetch_all(sql, tuple(params))
    if not existing_slots:
        return True, "No conflict"

    is_new_combined = is_senior_combined_subject(class_name, division, subject)
    is_new_music = is_music_subject(subject)

    for s in existing_slots:
        # If identical class and division already has this subject, it's a duplicate
        if s["class_name"] == class_name and s["division"] == division and s["subject"].strip().lower() == subject.strip().lower():
            return False, f"Class {class_name}-{division} already has {subject} in Period {period} on {day}."

        # Allow teacher to take multiple classes simultaneously for Music in a single room/session
        if is_new_music and is_music_subject(s["subject"]):
            continue

        is_existing_combined = is_senior_combined_subject(s["class_name"], s["division"], s["subject"])

        # Allow senior combined subjects across Science & Commerce in the same grade
        if is_new_combined and is_existing_combined and str(s["class_name"]) == str(class_name):
            s_norm = s["subject"].strip().lower()
            new_norm = subject.strip().lower()
            # 1. Both English
            if "english" in s_norm and "english" in new_norm:
                continue
            # 2. Both Physical Education
            if any(k in s_norm for k in ["physical", "pe", "sports", "pt"]) and any(k in new_norm for k in ["physical", "pe", "sports", "pt"]):
                continue
            # 3. Both Computer Elective
            if any(k in s_norm for k in ["computer", "it", "ip"]) and any(k in new_norm for k in ["computer", "it", "ip"]):
                continue

        # Allow senior lab sharing between 11 and 12 for Computer Science
        if is_new_combined and is_existing_combined:
            s_norm = s["subject"].strip().lower()
            new_norm = subject.strip().lower()
            if any(k in s_norm for k in ["computer", "it", "ip"]) and any(k in new_norm for k in ["computer", "it", "ip"]):
                continue

        # Otherwise it is a real double-booking conflict
        t_info = database.fetch_one("SELECT name FROM teachers WHERE teacher_id = %s", (teacher_id,))
        tname = t_info["name"] if t_info else teacher_id
        return False, f"Teacher conflict: {tname} is already assigned to {s['subject']} ({s['class_name']}-{s['division']}) in Period {period} on {day}."

    return True, "Valid combined session"

def add_timetable_entry(teacher_id, day, period, class_name, division, subject, room_no="Main Building"):
    """Add a new timetable slot with conflict checking, parallel elective and combined batch support."""
    subject = subject.strip() if subject else ""
    room_no = room_no.strip() if room_no else "Main Building"

    # Teacher collision check with allowable combined session exemption
    is_valid_t, t_msg = is_valid_combined_session(teacher_id, day, period, class_name, division, subject, room_no)
    if not is_valid_t:
        return False, t_msg

    # Check if class already has the exact same subject in this period
    existing_sub = database.fetch_one(
        "SELECT * FROM timetable WHERE class_name = %s AND division = %s AND day = %s AND period = %s AND LOWER(subject) = %s",
        (class_name, division, day, period, subject.lower())
    )
    if existing_sub:
        return False, f"Class {class_name}-{division} already has {subject} scheduled in Period {period} on {day}."

    # Room collision check (exempt outdoor/shared facilities and combined sessions sharing room)
    if not is_shared_facility(room_no):
        existing_rooms = database.fetch_all(
            "SELECT * FROM timetable WHERE day = %s AND period = %s AND LOWER(room_no) = %s",
            (day, period, room_no.lower())
        )
        for existing_room in existing_rooms:
            # Allow sharing room if this is the same teacher taking the combined senior computer batch
            if existing_room["teacher_id"] == teacher_id and is_senior_computer_elective(class_name, division, subject) and is_senior_computer_elective(existing_room["class_name"], existing_room["division"], existing_room["subject"]):
                continue

            # Allow sharing room if this is the same teacher taking multiple classes for Music in a single room
            if existing_room["teacher_id"] == teacher_id and is_music_subject(subject) and is_music_subject(existing_room["subject"]):
                continue

            # If room collision is with the same class section (parallel elective), guide teacher to assign separate room
            if existing_room['class_name'] == class_name and existing_room['division'] == division:
                return False, f"Room notice: Room '{room_no}' is already assigned to {existing_room['subject']} for Class {class_name}-{division}. For parallel electives, please assign a distinct room (e.g. Computer Lab, Ground, Room {class_name}02)."

            return False, f"Room conflict: Room '{room_no}' is already occupied by {existing_room['subject']} (Class {existing_room['class_name']}-{existing_room['division']}) in Period {period} on {day}."

    sql = """
        INSERT INTO timetable (teacher_id, day, period, class_name, division, subject, room_no)
        VALUES (%s, %s, %s, %s, %s, %s, %s)
    """
    success, result = database.execute_query(sql, (teacher_id, day, period, class_name, division, subject, room_no))
    if success:
        note = get_split_class_notes(class_name, division, subject)
        msg_suffix = f"\n\n{note}" if note else ""
        return True, f"Timetable entry added successfully.{msg_suffix}"
    return False, f"Database error: {result}"

def update_timetable_entry(timetable_id, teacher_id, day, period, class_name, division, subject, room_no="Main Building"):
    """Update an existing timetable entry with conflict checking and combined batch support."""
    subject = subject.strip() if subject else ""
    room_no = room_no.strip() if room_no else "Main Building"

    # Teacher conflict check with allowable combined session exemption
    is_valid_t, t_msg = is_valid_combined_session(teacher_id, day, period, class_name, division, subject, room_no, exclude_timetable_id=timetable_id)
    if not is_valid_t:
        return False, t_msg

    # Duplicate subject check in same class-period
    existing_sub = database.fetch_one(
        "SELECT * FROM timetable WHERE class_name = %s AND division = %s AND day = %s AND period = %s AND LOWER(subject) = %s AND timetable_id != %s",
        (class_name, division, day, period, subject.lower(), timetable_id)
    )
    if existing_sub:
        return False, f"Class {class_name}-{division} already has {subject} scheduled in Period {period} on {day}."

    # Room collision check (exempt outdoor/shared facilities and combined sessions sharing room)
    if not is_shared_facility(room_no):
        existing_rooms = database.fetch_all(
            "SELECT * FROM timetable WHERE day = %s AND period = %s AND LOWER(room_no) = %s AND timetable_id != %s",
            (day, period, room_no.lower(), timetable_id)
        )
        for existing_room in existing_rooms:
            if existing_room["teacher_id"] == teacher_id and is_senior_computer_elective(class_name, division, subject) and is_senior_computer_elective(existing_room["class_name"], existing_room["division"], existing_room["subject"]):
                continue

            if existing_room["teacher_id"] == teacher_id and is_music_subject(subject) and is_music_subject(existing_room["subject"]):
                continue

            if existing_room['class_name'] == class_name and existing_room['division'] == division:
                return False, f"Room notice: Room '{room_no}' is already assigned to {existing_room['subject']} for Class {class_name}-{division}. For parallel electives, please assign a distinct room (e.g. Computer Lab, Ground, Room {class_name}02)."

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

SUBJECT_ALIASES = {
    'MATHS': 'Maths', 'MATH': 'Maths', 'MATHEMATICS': 'Maths',
    'PHYSICS': 'Physics', 'PHY': 'Physics',
    'CHEMISTRY': 'Chemistry', 'CHEM': 'Chemistry',
    'BIOLOGY': 'Biology', 'BIO': 'Biology',
    'COMPUTER SCIENCE': 'Computer Science', 'CS': 'Computer Science',
    'COMPUTER': 'Computer', 'COMP': 'Computer',
    'IT': 'IT',
    'ENGLISH': 'English', 'ENG': 'English',
    'HINDI': 'Hindi', 'HIN': 'Hindi',
    'MALAYALAM': 'Malayalam', 'MAL': 'Malayalam',
    'SOCIAL SCIENCE': 'Social Science', 'SOC': 'Social Science', 'SST': 'Social Science', 'SOCIAL': 'Social Science',
    'SCIENCE': 'Science', 'SCI': 'Science',
    'ENVIRONMENTAL STUDIES': 'Environmental Studies', 'EVS': 'Environmental Studies',
    'ACCOUNTANCY': 'Accountancy', 'ACC': 'Accountancy', 'ACCOUNTS': 'Accountancy',
    'BUSINESS': 'Business Studies', 'BST': 'Business Studies', 'BUSINESS STUDIES': 'Business Studies',
    'ECONOMICS': 'Economics', 'ECO': 'Economics',
    'MUSIC': 'Music', 'ART': 'Art',
    'PHYSICAL EDUCATION': 'Physical Education', 'PE': 'Physical Education', 'P.E.': 'Physical Education',
    'GK': 'GK', 'G.K.': 'GK', 'GENERAL KNOWLEDGE': 'GK',
    'VE': 'VE', 'V.E.': 'VE', 'MORAL SCIENCE': 'VE', 'VALUE EDUCATION': 'VE',
    'LIBRARY': 'Library'
}

def is_subject_token(token):
    if not token:
        return False
    clean = str(token).strip().upper().replace('.', '')
    return clean in SUBJECT_ALIASES or clean in [s.upper() for s in getattr(config, 'SUBJECTS', [])]

def normalize_subject(token, default_subject=None):
    if not token:
        return default_subject
    clean = str(token).strip().upper().replace('.', '')
    if clean in SUBJECT_ALIASES:
        return SUBJECT_ALIASES[clean]
    for s in getattr(config, 'SUBJECTS', []):
        if clean == s.upper():
            return s
    return str(token).strip()

def get_canonical_homeroom(class_name, division):
    """
    Returns the standard, accurate canonical homeroom for any class division.
    e.g.:
      ('1', 'A') -> '1a'
      ('2', 'C') -> '2c'
      ('8', 'A') -> '8a'
      ('10', 'B') -> '10b'
      ('11', 'COM') -> '11com'
      ('12', 'SCI') -> '12sci'
    """
    c_str = str(class_name).strip().upper()
    d_str = str(division).strip().lower()
    c_num, d_norm = parse_class_division(f"{c_str}{d_str}")
    if c_num and d_norm:
        return f"{c_num}{d_norm.lower()}"
    return f"{c_str}{d_str}"

def get_class_default_rooms():
    """
    Returns a dictionary mapping 'CLASS-DIV' -> accurate room_no.
    Guarantees canonical classroom (e.g. '1-A' -> '1a', '2-C' -> '2c', '8-A' -> '8a', '12-SCI' -> '12sci')
    while filtering out generic or shared facility names like 'Library', 'Computer Lab', 'Class Room'.
    """
    EXCLUDED_FACILITIES = {
        'library', 'computer lab', 'class room', 'ground', 'playground',
        'lab', 'lab 1', 'lab 2', 'physics lab', 'chemistry lab', 'biology lab',
        'auditorium', 'hall'
    }

    class_rooms = {}
    try:
        all_classes = database.fetch_all(
            "SELECT DISTINCT class_name, division FROM timetable WHERE class_name IS NOT NULL AND division IS NOT NULL"
        )
        for c in all_classes:
            key = f"{c['class_name']}-{c['division']}".upper()
            class_rooms[key] = get_canonical_homeroom(c['class_name'], c['division'])

        sql = """
            SELECT class_name, division, room_no, COUNT(*) as cnt
            FROM timetable
            WHERE room_no IS NOT NULL AND TRIM(room_no) != ''
            GROUP BY class_name, division, room_no
            ORDER BY class_name, division, cnt DESC
        """
        rows = database.fetch_all(sql)
        for r in rows:
            key = f"{r['class_name']}-{r['division']}".upper()
            rm = str(r["room_no"]).strip()
            if rm.lower() not in EXCLUDED_FACILITIES:
                if key not in class_rooms or not class_rooms[key]:
                    class_rooms[key] = rm
    except Exception:
        pass

    return class_rooms

def parse_class_subject_room(raw_text, default_subject=None, default_room=None):
    """
    Parses class, division, optional subject, and optional room from a raw string.
    Supports:
      '2C'                    -> ('2', 'C', default_subject, '2c')
      '2C/GK'                 -> ('2', 'C', 'GK', '2c')
      '2C/GK/2c'              -> ('2', 'C', 'GK', '2c')
      '2C/Lab 1'              -> ('2', 'C', default_subject, 'Lab 1')
      '2C/2c'                 -> ('2', 'C', default_subject, '2c')
      'IVA @ 4a'              -> ('4', 'A', default_subject, '4a')
      'IVA [Science]'         -> ('4', 'A', 'Science', '4a')
      'IVA (4a)'              -> ('4', 'A', default_subject, '4a')
      '2C GK 2c'              -> ('2', 'C', 'GK', '2c')
      '2C GK'                 -> ('2', 'C', 'GK', '2c')
      'IIC / IT / Lab 1'      -> ('2', 'C', 'IT', 'Lab 1')
    """
    raw_text = str(raw_text).strip()
    if not raw_text or raw_text in ("-", "FREE", "NIL", "NONE", "BREAK", "LUNCH"):
        return None, None, None, None

    subj = default_subject
    room = default_room

    if "[" in raw_text and "]" in raw_text:
        m = re.match(r"^(.*?)\[(.*?)\](.*)$", raw_text)
        if m:
            b_val = m.group(2).strip()
            raw_text = (m.group(1) + " " + m.group(3)).strip()
            if is_subject_token(b_val):
                subj = normalize_subject(b_val, default_subject)
            else:
                room = b_val

    if "(" in raw_text and ")" in raw_text:
        m = re.match(r"^(.*?)\((.*?)\)(.*)$", raw_text)
        if m:
            p_val = m.group(2).strip()
            raw_text = (m.group(1) + " " + m.group(3)).strip()
            if is_subject_token(p_val):
                subj = normalize_subject(p_val, default_subject)
            else:
                room = p_val

    if "/" in raw_text:
        parts = [p.strip() for p in raw_text.split("/") if p.strip()]
        if len(parts) >= 3:
            raw_text = parts[0]
            if is_subject_token(parts[1]):
                subj = normalize_subject(parts[1], default_subject)
                room = parts[2]
            else:
                room = parts[1]
                subj = normalize_subject(parts[2], default_subject)
        elif len(parts) == 2:
            raw_text = parts[0]
            if is_subject_token(parts[1]):
                subj = normalize_subject(parts[1], default_subject)
            else:
                room = parts[1]
    elif "@" in raw_text:
        parts = raw_text.split("@", 1)
        raw_text, room = parts[0].strip(), parts[1].strip()
    elif ":" in raw_text and not raw_text.startswith("P"):
        parts = raw_text.split(":", 1)
        raw_text = parts[0].strip()
        second = parts[1].strip()
        if is_subject_token(second):
            subj = normalize_subject(second, default_subject)
        else:
            room = second
    else:
        parts = raw_text.split()
        if len(parts) >= 2:
            c_test, d_test = parse_class_division(parts[0])
            if c_test and d_test:
                raw_text = parts[0]
                remainder = parts[1:]
                if len(remainder) >= 2:
                    if is_subject_token(remainder[0]):
                        subj = normalize_subject(remainder[0], default_subject)
                        room = " ".join(remainder[1:])
                    else:
                        room = remainder[0]
                        subj = normalize_subject(" ".join(remainder[1:]), default_subject)
                elif len(remainder) == 1:
                    if is_subject_token(remainder[0]):
                        subj = normalize_subject(remainder[0], default_subject)
                    else:
                        room = remainder[0]

    cname, div = parse_class_division(raw_text)
    if not cname:
        return None, None, None, None

    if not room:
        room = get_canonical_homeroom(cname, div) or default_room

    return cname, div, subj, room

def parse_class_and_room(raw_text, default_room="Room 101"):
    cname, div, subj, room = parse_class_subject_room(raw_text, default_room=default_room)
    return cname, div, room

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
    Saves or updates a full weekly grid for a teacher with per-slot subject and custom room support.
    grid_data: dict of (day, period) -> raw_string or dict {"class": ..., "subject": ..., "room": ...}
    clear_existing: if True, removes all existing timetable entries for this teacher before saving.
    Returns (success, message, added_count, errors_list)
    """
    if clear_existing:
        delete_all_timetable_entries(teacher_id, None)

    teacher = database.fetch_one("SELECT * FROM teachers WHERE teacher_id = %s", (teacher_id,))
    if not teacher:
        return False, f"Teacher '{teacher_id}' not found.", 0, []

    primary_subject = default_subject or teacher.get("subject") or "General"
    class_room_map = get_class_default_rooms()
    added = 0
    errors = []

    for (day, period), val in grid_data.items():
        if not val:
            continue
        if isinstance(val, dict):
            raw_text = val.get("class", "")
            slot_subj = val.get("subject") or primary_subject
            slot_room = val.get("room")
        else:
            raw_text = str(val).strip()
            slot_subj = primary_subject
            slot_room = None

        cname, div, parsed_subj, parsed_room = parse_class_subject_room(
            raw_text, default_subject=slot_subj, default_room=slot_room
        )
        if not cname:
            continue

        final_subj = slot_subj or parsed_subj or primary_subject

        if slot_room and str(slot_room).strip():
            final_room = str(slot_room).strip()
        elif parsed_room and parsed_room != default_room:
            final_room = parsed_room
        else:
            class_key = f"{cname}-{div}".upper()
            final_room = class_room_map.get(class_key) or get_canonical_homeroom(cname, div) or default_room

        ok, msg = add_timetable_entry(teacher_id, day, period, cname, div, final_subj, final_room)
        if ok:
            added += 1
        else:
            existing = database.fetch_one(
                "SELECT * FROM timetable WHERE teacher_id = %s AND day = %s AND period = %s",
                (teacher_id, day, period)
            )
            if existing:
                upd_ok, upd_msg = update_timetable_entry(existing["timetable_id"], teacher_id, day, period, cname, div, final_subj, final_room)
                if upd_ok:
                    added += 1
                else:
                    errors.append(f"{day} P{period} ({cname}-{div} [{final_subj}] in {final_room}): {upd_msg}")
            else:
                errors.append(f"{day} P{period} ({cname}-{div} [{final_subj}] in {final_room}): {msg}")

    summary_msg = f"Saved {added} slot(s) for {teacher['name']}."
    if errors:
        summary_msg += f" ({len(errors)} conflict(s) encountered)."
    return True, summary_msg, added, errors
