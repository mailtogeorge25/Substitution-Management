import os
import csv
import datetime
import config
import substitution
import database

def generate_daily_substitution_report_text(sub_date_str):
    """Generates a cleanly formatted text report of daily substitutions."""
    subs = substitution.get_substitutions_by_date(sub_date_str)
    
    header = "=" * 80 + "\n"
    header += f"              {config.SCHOOL_NAME} - DAILY SUBSTITUTION REPORT\n"
    header += f"                               DATE: {sub_date_str}\n"
    header += "=" * 80 + "\n\n"

    if not subs:
        header += "No substitution arrangements recorded for this date.\n\n"
        header += "=" * 80 + "\n"
        return header

    header += f"{'Period':<7} | {'Class':<7} | {'Subject':<16} | {'Absent Teacher':<18} | {'Substitute Teacher':<18} | {'Assignment Note'}\n"
    header += "-" * 100 + "\n"

    body = ""
    for s in subs:
        period_str = str(s["period"])
        class_str = f"{s['class_name']}-{s['division']}"
        subject_str = s["subject"][:16]
        absent_str = s["absent_teacher_name"][:18]
        sub_str = s["substitute_teacher_name"][:18]
        note_str = (s.get("reason_assigned") or "")[:35]

        body += f"{period_str:<7} | {class_str:<7} | {subject_str:<16} | {absent_str:<18} | {sub_str:<18} | {note_str}\n"

    footer = "-" * 100 + "\n"
    footer += f"Total Substitutions Arranged: {len(subs)}\n"
    footer += f"Report Generated On: {datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n"
    footer += "=" * 100 + "\n"

    return header + body + footer

def export_substitution_report_txt(sub_date_str, filepath):
    """Exports the text report to a file."""
    try:
        report_text = generate_daily_substitution_report_text(sub_date_str)
        with open(filepath, "w", encoding="utf-8") as f:
            f.write(report_text)
        return True, f"Report successfully saved to {filepath}"
    except Exception as e:
        return False, f"Failed to save report: {e}"

def export_substitution_report_csv(sub_date_str, filepath):
    """Exports the substitution data to a CSV file."""
    subs = substitution.get_substitutions_by_date(sub_date_str)
    try:
        with open(filepath, "w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow(["Date", "Period", "Class", "Division", "Subject", "Absent Teacher ID", "Absent Teacher Name", "Substitute Teacher ID", "Substitute Teacher Name", "Reason / Priority"])
            for s in subs:
                writer.writerow([
                    s["sub_date"],
                    s["period"],
                    s["class_name"],
                    s["division"],
                    s["subject"],
                    s["absent_teacher_id"],
                    s["absent_teacher_name"],
                    s["substitute_teacher_id"],
                    s["substitute_teacher_name"],
                    s["reason_assigned"]
                ])
        return True, f"CSV report saved successfully to {filepath}"
    except Exception as e:
        return False, f"Failed to save CSV: {e}"

def generate_staff_directory_report():
    """Fetches full teacher directory for reporting."""
    sql = "SELECT teacher_id, name, subject, department, phone, status FROM teachers ORDER BY teacher_id ASC"
    return database.fetch_all(sql)
