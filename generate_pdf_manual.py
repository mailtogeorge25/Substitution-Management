#!/usr/bin/env python3
"""
Generates a publication-grade PDF User Manual for the School Substitution Management System.
Uses ReportLab with high-fidelity typography, colored callout boxes, formatted data tables,
and running headers/footers with dynamic page numbering.
"""

import os
import sys
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import inch
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak, KeepTogether, HRFlowable
)
from reportlab.pdfgen import canvas

# Color Palette (Modern SaaS Slate & Royal Blue)
PRIMARY_NAVY = colors.HexColor("#0F172A")
SECONDARY_BLUE = colors.HexColor("#2563EB")
ACCENT_AMBER = colors.HexColor("#D97706")
ACCENT_GREEN = colors.HexColor("#059669")
ACCENT_RED = colors.HexColor("#DC2626")
TEXT_DARK = colors.HexColor("#1E293B")
TEXT_MUTED = colors.HexColor("#64748B")
BG_LIGHT = colors.HexColor("#F8FAFC")
BORDER_LIGHT = colors.HexColor("#E2E8F0")
CALLOUT_BG = colors.HexColor("#EFF6FF")
CALLOUT_BORDER = colors.HexColor("#3B82F6")

class NumberedCanvas(canvas.Canvas):
    """Two-pass canvas to dynamically compute and render total page counts."""
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._saved_page_states = []

    def showPage(self):
        self._saved_page_states.append(dict(self.__dict__))
        self._startPage()

    def save(self):
        num_pages = len(self._saved_page_states)
        for state in self._saved_page_states:
            self.__dict__.update(state)
            self.draw_page_decorations(num_pages)
            super().showPage()
        super().save()

    def draw_page_decorations(self, page_count):
        self.saveState()
        page_w, page_h = A4

        # Header (Pages 2+)
        if self._pageNumber > 1:
            self.setFont("Helvetica-Bold", 8)
            self.setFillColor(SECONDARY_BLUE)
            self.drawString(40, page_h - 26, "SCHOOL SUBSTITUTION & TIMETABLE MANAGEMENT SYSTEM")
            self.setFont("Helvetica", 8)
            self.setFillColor(TEXT_MUTED)
            self.drawRightString(page_w - 40, page_h - 26, "Official User Manual & Operational Reference Guide")
            self.setStrokeColor(BORDER_LIGHT)
            self.setLineWidth(0.75)
            self.line(40, page_h - 30, page_w - 40, page_h - 30)

        # Footer (All Pages)
        self.setStrokeColor(BORDER_LIGHT)
        self.setLineWidth(0.75)
        self.line(40, 34, page_w - 40, 34)

        self.setFont("Helvetica", 8)
        self.setFillColor(TEXT_MUTED)
        self.drawString(40, 22, "CBSE & State Board Institutional Suite  •  Confidential & Proprietary")

        page_str = f"Page {self._pageNumber} of {page_count}"
        self.drawRightString(page_w - 40, 22, page_str)
        self.restoreState()


def create_user_manual_pdf(filename="USER_MANUAL.pdf"):
    doc = SimpleDocTemplate(
        filename,
        pagesize=A4,
        leftMargin=40,
        rightMargin=40,
        topMargin=38,
        bottomMargin=42
    )

    styles = getSampleStyleSheet()

    # Custom Typography Styles
    title_style = ParagraphStyle(
        'DocTitle',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=18,
        leading=22,
        textColor=colors.white,
        spaceAfter=3
    )
    subtitle_style = ParagraphStyle(
        'DocSubTitle',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=9.5,
        leading=13,
        textColor=colors.HexColor("#CBD5E1"),
        spaceAfter=0
    )
    h1_style = ParagraphStyle(
        'Heading1_Custom',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=12,
        leading=16,
        textColor=PRIMARY_NAVY,
        spaceBefore=11,
        spaceAfter=5,
        keepWithNext=True
    )
    h2_style = ParagraphStyle(
        'Heading2_Custom',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=10,
        leading=13.5,
        textColor=SECONDARY_BLUE,
        spaceBefore=8,
        spaceAfter=3,
        keepWithNext=True
    )
    body_style = ParagraphStyle(
        'Body_Custom',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=8.2,
        leading=11.5,
        textColor=TEXT_DARK,
        spaceAfter=4
    )
    body_bold = ParagraphStyle(
        'Body_Bold',
        parent=body_style,
        fontName='Helvetica-Bold'
    )
    callout_style = ParagraphStyle(
        'Callout_Text',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=8.2,
        leading=11.5,
        textColor=colors.HexColor("#1E3A8A")
    )
    table_cell = ParagraphStyle(
        'TableCell',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=7.8,
        leading=10.2,
        textColor=TEXT_DARK
    )
    table_cell_center = ParagraphStyle(
        'TableCellCenter',
        parent=table_cell,
        alignment=1
    )
    table_cell_bold = ParagraphStyle(
        'TableCellBold',
        parent=table_cell,
        fontName='Helvetica-Bold'
    )
    table_cell_header = ParagraphStyle(
        'TableCellHeader',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=8,
        leading=10.5,
        textColor=colors.white
    )
    table_cell_header_center = ParagraphStyle(
        'TableCellHeaderCenter',
        parent=table_cell_header,
        alignment=1
    )

    story = []
    content_width = A4[0] - 80  # 515.27 pt

    # =========================================================================
    # PAGE 1: TITLE BANNER, OVERVIEW, ROLES, HARD FILTERS
    # =========================================================================
    banner_data = [
        [Paragraph("SCHOOL TIMETABLE & AUTOMATED SUBSTITUTION SYSTEM", title_style)],
        [Paragraph("Official User Manual, Operational Reference Guide & Rule Specification • Release 2.4.0", subtitle_style)]
    ]
    banner_table = Table(banner_data, colWidths=[content_width])
    banner_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, -1), PRIMARY_NAVY),
        ('PADDING', (0, 0), (-1, -1), 10),
        ('BOTTOMPADDING', (0, 1), (-1, 1), 12),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ('LINEBELOW', (0, -1), (-1, -1), 3, SECONDARY_BLUE),
    ]))
    story.append(banner_table)
    story.append(Spacer(1, 8))

    # Executive Overview Callout Box
    overview_text = (
        "<b>Executive Summary:</b> This application is an institutional-grade school administration suite designed "
        "to completely digitize academic timetables, record faculty leaves, and automate daily substitution allocations in under 3 seconds. "
        "Built-in mathematical collision checks enforce <b>zero timetable overlaps</b>, <b>zero double-bookings</b>, and strict workload balancing."
    )
    callout_data = [[Paragraph(overview_text, callout_style)]]
    callout_table = Table(callout_data, colWidths=[content_width])
    callout_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, -1), CALLOUT_BG),
        ('BOX', (0, 0), (-1, -1), 0.75, colors.HexColor("#93C5FD")),
        ('LINELEFT', (0, 0), (0, -1), 3.5, SECONDARY_BLUE),
        ('PADDING', (0, 0), (-1, -1), 7),
    ]))
    story.append(callout_table)
    story.append(Spacer(1, 8))

    # Section 1: User Roles & Access Control
    story.append(Paragraph("1. User Roles & System Permissions", h1_style))
    story.append(Paragraph(
        "The system segregates responsibilities across three dedicated user profiles:",
        body_style
    ))

    roles_data = [
        [Paragraph("Feature / Capability", table_cell_header), Paragraph("Administrator", table_cell_header_center), Paragraph("HOD / Principal", table_cell_header_center), Paragraph("Teacher", table_cell_header_center)],
        [Paragraph("Mark Teacher Leave", table_cell_bold), Paragraph("Full Access", table_cell_center), Paragraph("View Only", table_cell_center), Paragraph("No", table_cell_center)],
        [Paragraph("1-Click Automated Substitution", table_cell_bold), Paragraph("Full Access", table_cell_center), Paragraph("No", table_cell_center), Paragraph("No", table_cell_center)],
        [Paragraph("Manual Substitution Overrides", table_cell_bold), Paragraph("Full Access", table_cell_center), Paragraph("No", table_cell_center), Paragraph("No", table_cell_center)],
        [Paragraph("Manage Timetables & Classes", table_cell_bold), Paragraph("Full Access", table_cell_center), Paragraph("View Only", table_cell_center), Paragraph("View Only", table_cell_center)],
        [Paragraph("Faculty Roster & Subjects", table_cell_bold), Paragraph("Full Access", table_cell_center), Paragraph("View Only", table_cell_center), Paragraph("No", table_cell_center)],
        [Paragraph("Select Priority Class Preference", table_cell_bold), Paragraph("Full Access", table_cell_center), Paragraph("No", table_cell_center), Paragraph("Own Class", table_cell_center)],
        [Paragraph("View Daily Substitution Circular", table_cell_bold), Paragraph("Full Access", table_cell_center), Paragraph("Full Access", table_cell_center), Paragraph("Assigned Duties", table_cell_center)],
        [Paragraph("Workload Equity Audit Logs", table_cell_bold), Paragraph("Full Access", table_cell_center), Paragraph("Full Access", table_cell_center), Paragraph("No", table_cell_center)],
    ]
    roles_table = Table(roles_data, colWidths=[155, 120, 120, 120])
    roles_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), PRIMARY_NAVY),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ('GRID', (0, 0), (-1, -1), 0.5, BORDER_LIGHT),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, BG_LIGHT]),
        ('PADDING', (0, 0), (-1, -1), 3.8),
    ]))
    story.append(roles_table)
    story.append(Spacer(1, 10))

    # Section 2.1 Hard Conflict Filters
    story.append(Paragraph("2. Substitution Rules & Conflict Prevention Engine", h1_style))
    story.append(Paragraph(
        "When an educator is marked absent, the engine resolves each affected period slot using a two-stage evaluation: "
        "<b>Stage 1: Mandatory Zero-Tolerance Filters</b> (which immediately disqualify ineligible staff) followed by "
        "<b>Stage 2: 5-Tier Algorithmic Point Scoring Matrix</b>.",
        body_style
    ))
    story.append(Paragraph("2.1 The 3 Hard Conflict Filters (Zero-Tolerance Rules)", h2_style))
    story.append(Paragraph("A candidate must satisfy 100% of these checks before point evaluation:", body_style))

    filters_data = [
        [Paragraph("Filter Name", table_cell_header), Paragraph("Enforcement Rule", table_cell_header), Paragraph("System Guarantee", table_cell_header)],
        [
            Paragraph("1. Absent / On-Leave Filter", table_cell_bold),
            Paragraph("Teachers with an approved leave record on the substitution date are <b>strictly excluded</b>.", table_cell),
            Paragraph("<b>Automatic Purge:</b> Any previous substitutions assigned to this teacher today are instantly revoked and re-queued.", table_cell)
        ],
        [
            Paragraph("2. Regular Class Collision Filter", table_cell_bold),
            Paragraph("Teachers scheduled to teach a regular class during that period are <b>strictly excluded</b>.", table_cell),
            Paragraph("Guarantees an active teacher is never pulled away from their scheduled classroom.", table_cell)
        ],
        [
            Paragraph("3. Active Substitution Collision Filter", table_cell_bold),
            Paragraph("Teachers already assigned to substitute another class in that period are <b>strictly excluded</b>.", table_cell),
            Paragraph("Mathematically prevents double-booking a single teacher across multiple rooms.", table_cell)
        ],
    ]
    filters_table = Table(filters_data, colWidths=[135, 195, 185])
    filters_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor("#7F1D1D")),
        ('VALIGN', (0, 0), (-1, -1), 'TOP'),
        ('GRID', (0, 0), (-1, -1), 0.5, BORDER_LIGHT),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, BG_LIGHT]),
        ('PADDING', (0, 0), (-1, -1), 4),
    ]))
    story.append(filters_table)

    # PAGE BREAK TO PAGE 2
    story.append(PageBreak())

    # =========================================================================
    # PAGE 2: 5-TIER SCORING MATRIX, POLICIES, ADMIN GUIDE
    # =========================================================================
    story.append(Paragraph("2.2 The 5-Tier Algorithmic Scoring Matrix", h2_style))
    story.append(Paragraph(
        "Candidate teachers who pass all 3 hard filters are evaluated using the following point formula:<br/>"
        "<b>Total Score = S<sub>Priority</sub> + S<sub>Class</sub> + S<sub>Subject</sub> + S<sub>BaseFree</sub> - (15 × Substitutions Assigned Today)</b>",
        body_style
    ))

    score_data = [
        [Paragraph("Tier & Rule", table_cell_header), Paragraph("Points", table_cell_header_center), Paragraph("Badge", table_cell_header_center), Paragraph("Pedagogical Rationale", table_cell_header)],
        [
            Paragraph("<b>Tier 0: Priority Class Request</b>", table_cell),
            Paragraph("<b>+300</b>", table_cell_bold),
            Paragraph("[Priority Choice]", table_cell_bold),
            Paragraph("Teacher designated this specific class as their primary preference (e.g. Class Teacher).", table_cell)
        ],
        [
            Paragraph("<b>Tier 1: Same Class Teacher</b>", table_cell),
            Paragraph("<b>+100</b>", table_cell_bold),
            Paragraph("High", table_cell_bold),
            Paragraph("Candidate already teaches another subject to this class. Familiar with students and seating.", table_cell)
        ],
        [
            Paragraph("<b>Tier 2: Same Subject Specialist</b>", table_cell),
            Paragraph("<b>+50</b>", table_cell_bold),
            Paragraph("Medium", table_cell_bold),
            Paragraph("Candidate teaches the same subject as the absent teacher, ensuring curriculum continuity.", table_cell)
        ],
        [
            Paragraph("<b>Tier 3: General Free Teacher</b>", table_cell),
            Paragraph("<b>+10</b>", table_cell_bold),
            Paragraph("Low", table_cell_bold),
            Paragraph("Free teacher with no prior class or subject association. Provides study supervision.", table_cell)
        ],
        [
            Paragraph("<b>Tier 4: Workload Balancing Penalty</b>", table_cell),
            Paragraph("<b>-15 / sub</b>", table_cell_bold),
            Paragraph("Balancing", table_cell_bold),
            Paragraph("Deducts 15 points per substitution already confirmed today to prevent faculty burnout.", table_cell)
        ],
    ]
    score_table = Table(score_data, colWidths=[130, 55, 95, 235])
    score_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), PRIMARY_NAVY),
        ('ALIGN', (1, 1), (2, -1), 'CENTER'),
        ('VALIGN', (0, 0), (-1, -1), 'TOP'),
        ('GRID', (0, 0), (-1, -1), 0.5, BORDER_LIGHT),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, BG_LIGHT]),
        ('PADDING', (0, 0), (-1, -1), 4),
    ]))
    story.append(score_table)
    story.append(Spacer(1, 4))

    story.append(Paragraph(
        "<b>Deterministic Tie-Breaker:</b> If two candidates tie on points, the engine selects the candidate with "
        "<b>fewer total duties today</b>, followed by <b>alphabetical name ordering</b> for 100% reproducible outcomes.",
        body_style
    ))
    story.append(Spacer(1, 6))

    # 2.3 Special Policies
    story.append(Paragraph("2.3 Senior Parallel Elective Slots & Daily Protection Policies", h2_style))
    story.append(Paragraph(
        "• <b>Protected Substitutions:</b> Confirmed substitutions are locked. Re-running the 1-Click engine will never overwrite an existing substitution unless cancelled.<br/>"
        "• <b>Senior Parallel Electives (Classes 11 & 12):</b> Concurrent elective groups (e.g. Physics vs. Computer Science in Period 8) are tracked independently. "
        "The parallel elective teacher is recognized as occupied teaching their group and is never cross-booked as a substitute for the other group.<br/>"
        "• <b>Daily Class Limit:</b> The system can enforce a maximum number of substitutions per class per day (configured via <code>MAX_SUBS_PER_CLASS_PER_DAY</code>) "
        "to prevent excessive classroom disruption.",
        body_style
    ))
    story.append(Spacer(1, 8))

    # Section 3: Administrator Guide
    story.append(Paragraph("3. Administrator Operations Guide", h1_style))
    story.append(Paragraph(
        "Administrators hold complete control over master timetables, leave records, and substitution allocations.",
        body_style
    ))

    story.append(Paragraph("3.1 Faculty Management & Primary Subject Defaults", h2_style))
    story.append(Paragraph(
        "Navigate to <b>Teachers Tab</b> $\\rightarrow$ <b>+ Add New Teacher</b>. Specify Teacher ID (e.g. <code>T047</code>), "
        "Full Name, Username, Password, and <b>Primary Subject</b>. The primary subject automatically pre-fills during timetable creation, "
        "while supporting secondary subjects where applicable.",
        body_style
    ))

    story.append(Paragraph("3.2 Class Grid Timetable Entry & Auto-Room Selection", h2_style))
    story.append(Paragraph(
        "1. Open <b>Timetable Tab</b> and select <b>Class Grid View</b>.<br/>"
        "2. Choose Class and Division (e.g. Class <code>8-A</code>). A full Monday to Saturday weekly matrix appears.<br/>"
        "3. Click any cell to assign a teacher. The system automatically suggests the designated classroom or laboratory based on history.<br/>"
        "4. Real-time validation alerts you instantly if a teacher or room is already booked in that period.",
        body_style
    ))

    story.append(Paragraph("3.3 Marking Leaves & 1-Click Substitution Engine", h2_style))
    story.append(Paragraph(
        "1. Click <b>Mark Leave</b>, select the teacher, date, and leave type (Casual, Medical, Duty).<br/>"
        "2. The system immediately displays all affected class periods for that teacher today.<br/>"
        "3. Click <b>1-Click Auto Assign</b>. The <b>Intelligent Allocation Engine</b> opens with a live progress bar, "
        "real-time KPI chips (Confirmed, Protected, Unassigned), and an activity terminal detailing every decision.<br/>"
        "4. Click <b>Close & View Results</b> to inspect the updated daily substitution board.",
        body_style
    ))

    # PAGE BREAK TO PAGE 3
    story.append(PageBreak())

    # =========================================================================
    # PAGE 3: TEACHER & HOD PORTALS, WORKFLOWS, ADMIN & TROUBLESHOOTING
    # =========================================================================
    story.append(Paragraph("4. Teacher & HOD / Principal Portals", h1_style))

    story.append(Paragraph("4.1 Teacher Portal & Priority Class Preference", h2_style))
    story.append(Paragraph(
        "• <b>Today's Substitution Duties:</b> Top dashboard card displays assigned duties with Class, Period, Room, and Absent Teacher.<br/>"
        "• <b>Personal Timetable:</b> Clean weekly schedule view with free periods highlighted.<br/>"
        "• <b>Setting Priority Class:</b> Class teachers select their designated class (e.g. <code>8-A</code>) and click <b>Save Priority Class</b>. "
        "This grants +300 bonus points whenever a substitution opening occurs in their class.",
        body_style
    ))

    story.append(Paragraph("4.2 HOD / Principal Oversight Portal", h2_style))
    story.append(Paragraph(
        "• <b>Real-Time Inspection:</b> Live overview of faculty on leave vs. on duty.<br/>"
        "• <b>Workload Fairness Audits:</b> Tracks weekly and monthly substitution duty distributions across staff to prevent bias.<br/>"
        "• <b>Export Daily Reports:</b> Generates signed administrative circulars for CBSE inspection records.",
        body_style
    ))
    story.append(Spacer(1, 6))

    # Section 5: Daily Workflows
    story.append(Paragraph("5. Step-by-Step Daily Workflows", h1_style))

    wf_data = [
        [Paragraph("Workflow", table_cell_header), Paragraph("Target Time", table_cell_header_center), Paragraph("Action Steps & Outcome", table_cell_header)],
        [
            Paragraph("<b>Morning 30-Second Routine</b>", table_cell_bold),
            Paragraph("07:30 AM", table_cell_center),
            Paragraph("1. Log in as <code>admin</code>.<br/>2. Click <b>Mark Leave</b> for absent teachers.<br/>3. Click <b>1-Click Auto Assign</b> (completes in 3s).<br/>4. Click <b>Export Circular</b> and print for staff room.", table_cell)
        ],
        [
            Paragraph("<b>Mid-Day Emergency Leave</b>", table_cell_bold),
            Paragraph("11:30 AM", table_cell_center),
            Paragraph("Teacher leaves unwell at lunch. Mark leave; engine automatically protects morning periods (1–4) and exclusively allocates remaining afternoon periods.", table_cell)
        ],
        [
            Paragraph("<b>Senior Parallel Elective Setup</b>", table_cell_bold),
            Paragraph("Term Setup", table_cell_center),
            Paragraph("In Class Grid, add Teacher A (Physics, Room 201) and Teacher B (Computer, CS-Lab) to the same period. Engine tracks both streams concurrently.", table_cell)
        ],
    ]
    wf_table = Table(wf_data, colWidths=[120, 65, 330])
    wf_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), PRIMARY_NAVY),
        ('VALIGN', (0, 0), (-1, -1), 'TOP'),
        ('GRID', (0, 0), (-1, -1), 0.5, BORDER_LIGHT),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, BG_LIGHT]),
        ('PADDING', (0, 0), (-1, -1), 3.8),
    ]))
    story.append(wf_table)
    story.append(Spacer(1, 8))

    # Section 6: System Administration & Troubleshooting
    story.append(Paragraph("6. System Administration & Troubleshooting", h1_style))

    faq_data = [
        [Paragraph("Question / Symptom", table_cell_header), Paragraph("Root Cause & Resolution", table_cell_header)],
        [
            Paragraph("<b>Why wasn't Teacher X chosen when free?</b>", table_cell_bold),
            Paragraph("Check: 1) Are they marked on leave? 2) Do they have a timetable class in that period? 3) Were they already assigned another sub in that period? If free from all 3, check candidate points vs winner.", table_cell)
        ],
        [
            Paragraph("<b>Unread result found MySQL error</b>", table_cell_bold),
            Paragraph("Fully resolved in v2.4.0 by utilizing <b>buffered cursors</b> (<code>buffered=True</code>) and protected <code>finally:</code> blocks across all database helpers.", table_cell)
        ],
        [
            Paragraph("<b>How to back up database?</b>", table_cell_bold),
            Paragraph("Run <code>python export_db.py</code> in the terminal. Generates a complete timestamped SQL backup in <code>schema.sql</code>.", table_cell)
        ],
        [
            Paragraph("<b>Can the app run on multiple PCs?</b>", table_cell_bold),
            Paragraph("Yes! Point <code>db_config.json</code> to a central MySQL server on the school LAN or cloud host (e.g. PythonAnywhere). Also includes web app: <code>python web_app.py</code>.", table_cell)
        ],
    ]
    faq_table = Table(faq_data, colWidths=[160, 355])
    faq_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), PRIMARY_NAVY),
        ('VALIGN', (0, 0), (-1, -1), 'TOP'),
        ('GRID', (0, 0), (-1, -1), 0.5, BORDER_LIGHT),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, BG_LIGHT]),
        ('PADDING', (0, 0), (-1, -1), 3.8),
    ]))
    story.append(faq_table)
    story.append(Spacer(1, 10))

    # Final sign-off
    story.append(Paragraph(
        "<i>School Staff Timetable & Substitution Management System • CBSE & State Board Edition • Documentation Verified</i>",
        ParagraphStyle('SignOff', parent=body_style, fontName='Helvetica-Oblique', textColor=TEXT_MUTED, alignment=1)
    ))

    # Build PDF
    doc.build(story, canvasmaker=NumberedCanvas)
    print(f"✔ Successfully generated {filename}")

if __name__ == "__main__":
    out_file = sys.argv[1] if len(sys.argv) > 1 else "USER_MANUAL.pdf"
    create_user_manual_pdf(out_file)
