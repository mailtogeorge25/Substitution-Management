"""
aSc Timetable Importer & Digitization Tool
Allows importing paper timetable sheets, weekly grids, and aSc Timetables exports into the database.
"""

import sys
import os
import re
import argparse
import database
import timetable
from timetable import parse_class_division, save_teacher_weekly_grid

DAY_MAP = {
    'MO': 'Monday', 'MON': 'Monday', 'MONDAY': 'Monday',
    'TU': 'Tuesday', 'TUE': 'Tuesday', 'TUESDAY': 'Tuesday',
    'WE': 'Wednesday', 'WED': 'Wednesday', 'WEDNESDAY': 'Wednesday',
    'TH': 'Thursday', 'THU': 'Thursday', 'THURSDAY': 'Thursday',
    'FR': 'Friday', 'FRI': 'Friday', 'FRIDAY': 'Friday',
    'SA': 'Saturday', 'SAT': 'Saturday', 'SATURDAY': 'Saturday',
}

# Pre-defined data transcribed directly from user's printed aSc Timetables sheet for Ms. Merline
MERLINE_TIMETABLE_GRID = {
    # Monday
    ('Monday', 2): 'IIC',
    ('Monday', 3): 'IIC',
    ('Monday', 4): 'IA',
    ('Monday', 5): 'IA',
    ('Monday', 6): 'IB',
    ('Monday', 7): 'IB',
    ('Monday', 8): 'IVB',
    ('Monday', 9): 'IVB',

    # Tuesday
    ('Tuesday', 2): 'IVA',
    ('Tuesday', 3): 'IVA',
    ('Tuesday', 4): 'IC',
    ('Tuesday', 5): 'IC',
    ('Tuesday', 6): 'IIA',
    ('Tuesday', 7): 'IIA',

    # Wednesday
    ('Wednesday', 2): 'IIB',
    ('Wednesday', 3): 'IIB',
    ('Wednesday', 4): 'IVB',
    ('Wednesday', 5): 'IVB',
    ('Wednesday', 8): 'IC',
    ('Wednesday', 9): 'IC',

    # Thursday
    ('Thursday', 2): 'IIB',
    ('Thursday', 3): 'IIB',
    ('Thursday', 4): 'IA',
    ('Thursday', 5): 'IA',
    ('Thursday', 8): 'IVA',
    ('Thursday', 9): 'IVA',

    # Friday
    ('Friday', 3): 'IB',
    ('Friday', 4): 'IB',
    ('Friday', 6): 'IIA',
    ('Friday', 7): 'IIA',
    ('Friday', 8): 'IIC',
    ('Friday', 9): 'IIC',
}

def parse_text_timetable(raw_text):
    """
    Parses pasted text or TSV/CSV format into a grid dictionary:
      {(day, period): 'class_code'}
    Supports:
      - Line syntax: 'Mo: 2=IIC, 3=IIC, 4=IA...'
      - Excel tab/comma separated rows: 'Mo \\t \\t IIC \\t IIC \\t IA...'
    """
    grid = {}
    lines = raw_text.strip().split('\n')
    for line in lines:
        line = line.strip()
        if not line:
            continue

        # Check TSV / CSV row
        sep = '\t' if '\t' in line else (',' if ',' in line and ':' not in line else None)
        if sep:
            tokens = [t.strip().replace('"', '') for t in line.split(sep)]
            if tokens:
                day_token = tokens[0].upper()
                matched_day = DAY_MAP.get(day_token)
                if matched_day:
                    for idx, cell in enumerate(tokens[1:], start=1):
                        cell = cell.strip()
                        if cell and idx <= 9:
                            grid[(matched_day, idx)] = cell
                    continue

        # Check colon syntax (e.g. Mo: 2=IIC / 2c, 3=IIC, 4=IA / 1a...)
        if ':' in line:
            day_part, slots_part = line.split(':', 1)
            day_clean = day_part.strip().upper()
            matched_day = DAY_MAP.get(day_clean)
            if not matched_day:
                continue

            if ',' in slots_part or ';' in slots_part:
                items = [i.strip() for i in re.split(r'[,;]+', slots_part.strip()) if i.strip()]
                for item in items:
                    m = re.match(r'^(?:P)?(\d+)\s*[=:]\s*(.+)$', item)
                    if m:
                        p_num = int(m.group(1))
                        c_val = m.group(2).strip()
                        grid[(matched_day, p_num)] = c_val
            else:
                matches = re.finditer(r'(?:P)?(\d+)\s*[=:]\s*(.+?)(?=\s+(?:P)?\d+\s*[=:]|$)', slots_part.strip())
                for m in matches:
                    p_num = int(m.group(1))
                    c_val = m.group(2).strip()
                    grid[(matched_day, p_num)] = c_val
    return grid

def import_merline_timetable():
    """Imports the exact printed timetable sheet for Ms. Merline (T026)."""
    database.init_database()
    # Find teacher record
    t = database.fetch_one("SELECT * FROM teachers WHERE teacher_id = 'T026' OR name LIKE '%Merline%' OR name LIKE '%Meriline%'")
    if not t:
        print("❌ Error: Teacher Ms. Merline / T026 not found in teachers table.")
        return False

    tid = t["teacher_id"]
    tname = t["name"]
    subject = t.get("subject") or "IT"
    room = "Computer Lab"

    print(f"📋 Importing printed aSc timetable for {tname} ({tid}) - Subject: {subject}...")
    success, msg, added, errors = timetable.save_teacher_weekly_grid(
        teacher_id=tid,
        grid_data=MERLINE_TIMETABLE_GRID,
        default_subject=subject,
        default_room=room,
        clear_existing=True
    )

    if success:
        print(f"✅ SUCCESS: {msg}")
        print(f"📊 Added {added} timetable slots across Monday through Friday.")
        if errors:
            print("⚠️ Conflicts encountered:")
            for err in errors:
                print("  •", err)
        return True
    else:
        print(f"❌ Failed: {msg}")
        return False

def import_from_csv(csv_path, teacher_id, default_subject=None, default_room="Room 101"):
    """Reads a CSV file and imports it for a specific teacher."""
    if not os.path.exists(csv_path):
        print(f"❌ File not found: {csv_path}")
        return False

    with open(csv_path, "r", encoding="utf-8") as f:
        content = f.read()

    grid = parse_text_timetable(content)
    if not grid:
        print("❌ Could not parse any timetable rows from the provided CSV file.")
        return False

    database.init_database()
    success, msg, added, errors = timetable.save_teacher_weekly_grid(
        teacher_id=teacher_id,
        grid_data=grid,
        default_subject=default_subject,
        default_room=default_room,
        clear_existing=False
    )
    print(msg)
    return success

def main():
    parser = argparse.ArgumentParser(description="aSc Timetable Importer")
    parser.add_argument("--merline", action="store_true", help="Directly import Ms. Merline's printed timetable sheet (from photo)")
    parser.add_argument("--file", type=str, help="Path to CSV / TSV file to import")
    parser.add_argument("--teacher", type=str, help="Teacher ID for the import")
    parser.add_argument("--subject", type=str, help="Default subject")
    parser.add_argument("--room", type=str, default="Lab 1", help="Default room number")

    args = parser.parse_args()

    if args.merline:
        import_merline_timetable()
    elif args.file and args.teacher:
        import_from_csv(args.file, args.teacher, args.subject, args.room)
    else:
        print("Usage:")
        print("  python import_asc_timetable.py --merline")
        print("  python import_asc_timetable.py --file <file.csv> --teacher <T026>")

if __name__ == "__main__":
    main()
