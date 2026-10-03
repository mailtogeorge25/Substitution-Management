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
    sql = "SELECT teacher_id, name, subject, status FROM teachers ORDER BY teacher_id ASC"
    return database.fetch_all(sql)

def generate_range_report_text(start_date_str, end_date_str, label="Report"):
    """
    Generate a full-text substitution + leave summary report for any date range.
    Works for daily (start==end), weekly (7 days), or monthly ranges.
    """
    subs  = substitution.get_substitutions_by_date_range(start_date_str, end_date_str)
    leaves = substitution.get_leave_summary_by_range(start_date_str, end_date_str)

    W = 100
    hdr  = "=" * W + "\n"
    hdr += f"   {config.SCHOOL_NAME}\n"
    hdr += f"   {label}\n"
    hdr += f"   Period : {start_date_str}  →  {end_date_str}\n"
    hdr += f"   Generated : {datetime.datetime.now().strftime('%d %b %Y  %H:%M:%S')}\n"
    hdr += "=" * W + "\n\n"

    # ── LEAVE SUMMARY ───────────────────────────────────────────────────────
    hdr += "LEAVE / ABSENCE SUMMARY\n"
    hdr += "-" * W + "\n"
    if not leaves:
        hdr += "  No leave records found for this period.\n"
    else:
        hdr += f"  {'Date':<12} {'Teacher ID':<12} {'Teacher Name':<22} {'Type':<18} {'Reason'}\n"
        hdr += "  " + "-" * (W - 2) + "\n"
        for l in leaves:
            reason = (l.get("reason") or "").replace("\n", " ")[:38]
            hdr += f"  {str(l['leave_date']):<12} {l['teacher_id']:<12} {l['teacher_name']:<22} {l['leave_type']:<18} {reason}\n"
    hdr += f"\n  Total Absences Recorded : {len(leaves)}\n\n"

    # ── SUBSTITUTION LOG ────────────────────────────────────────────────────
    hdr += "SUBSTITUTION LOG\n"
    hdr += "-" * W + "\n"
    if not subs:
        hdr += "  No substitutions recorded for this period.\n"
    else:
        hdr += f"  {'Date':<12} {'Per':<4} {'Class':<8} {'Subject':<16} {'Absent Teacher':<22} {'Substitute Teacher':<22} Note\n"
        hdr += "  " + "-" * (W - 2) + "\n"
        current_date = None
        for s in subs:
            row_date = str(s["sub_date"])
            if row_date != current_date:
                current_date = row_date
                hdr += f"\n  ── {row_date} ──\n"
            class_str   = f"{s['class_name']}-{s['division']}"
            subject_str = (s["subject"] or "")[:15]
            absent_str  = (s["absent_teacher_name"] or "")[:21]
            sub_str     = (s["substitute_teacher_name"] or "")[:21]
            note_str    = (s.get("reason_assigned") or "")[:28]
            hdr += f"  {'':<12} {s['period']:<4} {class_str:<8} {subject_str:<16} {absent_str:<22} {sub_str:<22} {note_str}\n"

    days_with_subs = len(set(str(s["sub_date"]) for s in subs))
    teachers_involved = len(set(s["substitute_teacher_id"] for s in subs))
    hdr += f"\n  Total Substitutions   : {len(subs)}\n"
    hdr += f"  Days with Activity    : {days_with_subs}\n"
    hdr += f"  Teachers Involved     : {teachers_involved}\n\n"
    hdr += "=" * W + "\n"
    return hdr

def export_range_report_csv(start_date_str, end_date_str, filepath):
    """Export the date-range substitution + leave data to a combined CSV."""
    import csv as csv_mod
    subs   = substitution.get_substitutions_by_date_range(start_date_str, end_date_str)
    leaves = substitution.get_leave_summary_by_range(start_date_str, end_date_str)
    try:
        with open(filepath, "w", newline="", encoding="utf-8") as f:
            writer = csv_mod.writer(f)
            writer.writerow(["SECTION", "Date", "Teacher ID", "Teacher Name", "Type / Subject",
                             "Class", "Period", "Absent Teacher", "Substitute Teacher", "Reason / Note"])
            for l in leaves:
                writer.writerow(["LEAVE", str(l["leave_date"]), l["teacher_id"], l["teacher_name"],
                                 l["leave_type"], "", "", "", "", l.get("reason", "")])
            for s in subs:
                writer.writerow(["SUBSTITUTION", str(s["sub_date"]), s["substitute_teacher_id"],
                                 s["substitute_teacher_name"], s["subject"],
                                 f"{s['class_name']}-{s['division']}", s["period"],
                                 s["absent_teacher_name"], s["substitute_teacher_name"],
                                 s.get("reason_assigned", "")])
        return True, f"CSV report saved successfully to {filepath}"
    except Exception as e:
        return False, f"Failed to save CSV: {e}"
