# 📘 School Substitution & Timetable Management System
## Complete Official User Manual & Operational Reference Guide

---

## 📑 Table of Contents
1. [Introduction & System Overview](#1-introduction--system-overview)
2. [User Roles & Permissions](#2-user-roles--permissions)
3. [Exhaustive Substitution Rules & Priority Engine](#3-exhaustive-substitution-rules--priority-engine)
   - [3.1 The 3 Hard Conflict Filters (Zero-Tolerance Rules)](#31-the-3-hard-conflict-filters-zero-tolerance-rules)
   - [3.2 The 5-Tier Algorithmic Scoring Engine](#32-the-5-tier-algorithmic-scoring-engine)
   - [3.3 Priority Rating Badges](#33-priority-rating-badges)
   - [3.4 Daily Class Limits & Protection Policies](#34-daily-class-limits--protection-policies)
   - [3.5 Parallel Elective Slots (Classes 11 & 12)](#35-parallel-elective-slots-classes-11--12)
4. [User Interface & Visual Navigation](#4-user-interface--visual-navigation)
5. [Administrator Guide](#5-administrator-guide)
   - [5.1 Dashboard Overview](#51-dashboard-overview)
   - [5.2 Teacher & Staff Management](#52-teacher--staff-management)
   - [5.3 Timetable Setup & Class Grid View](#53-timetable-setup--class-grid-view)
   - [5.4 Marking Teacher Leaves](#54-marking-teacher-leaves)
   - [5.5 1-Click Automated Substitution Engine & Live Dialog](#55-1-click-automated-substitution-engine--live-dialog)
   - [5.6 Manual Substitution Overrides](#56-manual-substitution-overrides)
   - [5.7 Substitution Board & Exporting Circulars](#57-substitution-board--exporting-circulars)
6. [Teacher Portal Guide](#6-teacher-portal-guide)
   - [6.1 Viewing Today's Duties & Timetable](#61-viewing-todays-duties--timetable)
   - [6.2 Setting Priority Class Preference](#62-setting-priority-class-preference)
   - [6.3 Checking Weekly Schedule](#63-checking-weekly-schedule)
7. [HOD & Principal Oversight Portal](#7-hod--principal-oversight-portal)
   - [7.1 Daily Oversight & Analytics](#71-daily-oversight--analytics)
   - [7.2 Workload Fairness & Teacher Audits](#72-workload-fairness--teacher-audits)
   - [7.3 Exporting Official Daily Reports](#73-exporting-official-daily-reports)
8. [Step-by-Step Daily Workflows](#8-step-by-step-daily-workflows)
   - [Workflow A: Morning 30-Second Substitution Routine](#workflow-a-morning-30-second-substitution-routine)
   - [Workflow B: Emergency Mid-Day Leave & Override](#workflow-b-emergency-mid-day-leave--override)
   - [Workflow C: Setting Up Senior Elective Streams](#workflow-c-setting-up-senior-elective-streams)
9. [Database Administration, Backup & Setup](#9-database-administration-backup--setup)
10. [Frequently Asked Questions & Troubleshooting](#10-frequently-asked-questions--troubleshooting)

---

## 1. Introduction & System Overview

The **School Timetable & Automatic Substitution Management System** is an enterprise-grade desktop application engineered specifically for CBSE and state-board schools. It automates one of the most time-consuming morning administrative challenges in educational institutions: **managing teacher absences and generating fair, non-conflicting, syllabus-continuous substitutions in seconds.**

### Key Highlights:
- **Instant 1-Click Auto-Allocation**: Resolves an entire day's affected timetable (20+ slots) in under 3 seconds.
- **Strict Collision Protection**: Mathematically guarantees zero timetable overlaps, zero double-substitutions, and complete exclusion of absent teachers.
- **Syllabus Continuity**: Prioritizes class teachers and same-subject educators to keep classroom learning productive.
- **Teacher Class Priority Preference**: Allows class teachers to designate their primary class to automatically receive preference when substitutions arise.
- **Parallel Elective Streams**: Full support for concurrent subject blocks (e.g. Science vs. Computer vs. Malayalam) in Classes 11 & 12.
- **Real-Time Live Engine Console**: Transparent visual modal tracking every algorithmic decision with live KPI chips.
- **Modern SaaS Theme**: Clean dark-slate navigation, crisp data cards, color-coded status badges, and adaptive high-DPI scaling.

---

## 2. User Roles & Permissions

The system enforces strict Role-Based Access Control (RBAC):

| Feature / Action | 🛠️ Administrator | 👔 HOD / Principal | 👩‍🏫 Teacher |
|:---|:---:|:---:|:---:|
| **Mark Teacher Leave** | ✅ Full Access | 👁️ View Only | ❌ No |
| **Run 1-Click Auto Substitution** | ✅ Full Access | ❌ No | ❌ No |
| **Manual Substitution Overrides** | ✅ Full Access | ❌ No | ❌ No |
| **Cancel / Delete Substitution** | ✅ Full Access | ❌ No | ❌ No |
| **Manage Timetable & Grid Entries** | ✅ Full Access | 👁️ View Only | 👁️ View Only |
| **Add / Edit / Remove Teachers** | ✅ Full Access | 👁️ View Only | ❌ No |
| **Designate Priority Class** | ✅ Full Access | ❌ No | ✅ Own Preference |
| **View Daily Substitution Circular** | ✅ Full Access | ✅ Full Access | ✅ Assigned Duties |
| **Workload Fairness Audit Logs** | ✅ Full Access | ✅ Full Access | ❌ No |
| **Database Backup & Reset** | ✅ Full Access | ❌ No | ❌ No |

---

## 3. Exhaustive Substitution Rules & Priority Engine

The substitution engine uses a multi-tier decision algorithm comprising **3 Mandatory Hard Filters** (which immediately eliminate ineligible teachers) followed by a **5-Tier Point Scoring Matrix** to select the single best candidate.

```
                     [ Affected Class Period (e.g., Class 8-A, Period 3, Maths) ]
                                                  │
                                                  ▼
                 ┌─────────────────────────────────────────────────────────────────┐
                 │                3 MANDATORY ZERO-TOLERANCE FILTERS               │
                 │ 1. Is teacher absent or on leave today? ───────► EXCLUDE (100%) │
                 │ 2. Does teacher have regular class in Period 3? ► EXCLUDE (100%) │
                 │ 3. Is teacher already substituting in Period 3? ► EXCLUDE (100%) │
                 └────────────────────────────────┬────────────────────────────────┘
                                                  │ (Passes all 3 filters: Teacher is 100% Free)
                                                  ▼
                 ┌─────────────────────────────────────────────────────────────────┐
                 │                 5-TIER SCORING & RANKING ENGINE                 │
                 │ • Priority Class Request (Designated Class):        +300 Points │
                 │ • Same Class Teacher (Teaches another subject):     +100 Points │
                 │ • Same Subject Specialist:                           +50 Points │
                 │ • General Free Teacher:                              +10 Points │
                 │ • Workload Balancing Penalty:            -15 Pts per Sub Today  │
                 └────────────────────────────────┬────────────────────────────────┘
                                                  │
                                                  ▼
                               [ Sorted by Score DESC, then Workload ASC ]
                                                  │
                                                  ▼
                                    🏆 Winner Assigned to Slot
```

---

### 3.1 The 3 Hard Conflict Filters (Zero-Tolerance Rules)

Before any teacher is evaluated for scoring, they must pass three non-negotiable checks:

1. **Absent / On-Leave Filter**:
   - If a teacher has an approved leave record on the substitution date, they are **immediately excluded**.
   - *Purge Guarantee*: If a teacher is marked absent *after* having been previously assigned a substitution for that day, the system automatically revokes that duty and places the slot back into the pending queue.
2. **Regular Timetable Overlap Filter**:
   - If the teacher has a scheduled timetable class in that exact period (e.g., Period 3 on Monday), they are **strictly excluded**.
3. **Active Substitution Collision Filter**:
   - If the teacher has already been confirmed to cover another class during that exact period on that date, they are **strictly excluded**. A teacher can **never** be double-booked across two classrooms.

---

### 3.2 The 5-Tier Algorithmic Scoring Engine

Every eligible teacher who is 100% free in that period is evaluated using the following point formula:

$$\text{Total Score} = S_{\text{Priority}} + S_{\text{Class}} + S_{\text{Subject}} + S_{\text{BaseFree}} - (15 \times \text{Substitutions Today})$$

#### Tier Breakdown:

1. **Rule 0: Priority Class Request (+300 Points)**
   - *Rationale*: Class teachers know their own students best. When a teacher designates a class (e.g., Class 10-A) as their **Priority Class**, any substitution opening in 10-A awards this teacher +300 points.
   - *Label*: `⭐ Priority Choice`
2. **Rule 1: Same Class Teacher (+100 Points)**
   - *Rationale*: If Teacher A teaches Social Science to Class 8-A, and the Maths teacher for 8-A is absent, Teacher A is already familiar with 8-A's students, discipline, and seating.
   - *Label*: `High`
3. **Rule 2: Same Subject Teacher (+50 Points)**
   - *Rationale*: If an absent teacher teaches Physics to Class 9-A, another free Physics teacher can continue curriculum delivery rather than having a passive study period.
   - *Label*: `Medium`
4. **Rule 3: General Free Teacher (+10 Points)**
   - *Rationale*: Any active teacher free in that period without class or subject connections receives a base eligibility score of 10 points.
   - *Label*: `Low`
5. **Rule 4: Workload Balancing Penalty (-15 Points per Duty Today)**
   - *Rationale*: Prevents administrator bias or algorithmic overburdening of the same popular free teachers.
   - If Teacher X already has 1 substitution assigned today: $-15$ points.
   - If Teacher X has 2 substitutions assigned today: $-30$ points.

#### Deterministic Tie-Breaker:
If two or more candidate teachers have identical point scores:
1. **Fewer substitutions today** wins.
2. If still tied, **Alphabetical Name order** wins to ensure 100% deterministic, reproducible output.

---

### 3.3 Priority Rating Badges

| Badge | Point Range | Meaning | Typical Recommendation |
|:---|:---:|:---|:---|
| `⭐ Priority Choice` | 285 – 350+ | Teacher specifically requested this class as their priority. | **Best choice for class teacher continuity.** |
| `High` | 85 – 150 | Teacher already teaches another subject to this class. | Excellent for classroom discipline & engagement. |
| `Medium` | 35 – 50 | Teacher specializes in the missing period's subject. | Ideal for academic syllabus continuation. |
| `Low` | $\le$ 10 | Free teacher with no prior class or subject association. | General study/supervision period. |

---

### 3.4 Daily Class Limits & Protection Policies

1. **Protected Substitution Rule**:
   - Once a period slot in a class is confirmed as substituted, it is tagged as **PROTECTED**.
   - Running the 1-Click Engine again will **never overwrite** or reassign an already substituted period unless you explicitly cancel it first.
2. **Daily Class Substitution Limit (`MAX_SUBS_PER_CLASS_PER_DAY`)**:
   - Schools can configure an upper limit of substitutions allowed for a single class on any given day (e.g., maximum 2 substitutions per class).
   - If a class already has 2 substitute teachers that day, subsequent vacant slots can be skipped or converted to library/self-study to protect class schedule integrity.

---

### 3.5 Parallel Elective Slots (Classes 11 & 12)

In senior secondary grades, multiple elective subjects take place in the same period for the same class division:
- *Example*: Class 11-SCI, Period 4: Group A takes **Computer Science** (Room CS-Lab), while Group B takes **Malayalam** (Room 204).

#### System Guarantees:
- **Independent Tracking**: If the Computer Science teacher is absent, only the Computer Science elective is placed into substitution. The Malayalam teacher continues teaching their group unaffected.
- **No In-Group Cross Booking**: The system recognizes that the parallel elective teacher is already occupied teaching their stream and will **never** assign them as a substitute for the other group.
- **Concurrent Substitutions**: If both elective teachers are absent, two distinct substitutes are allocated independently to their respective rooms.

---

## 4. User Interface & Visual Navigation

The interface features an executive SaaS design system:
- **Header**: Deep Navy Slate (`#0F172A`) with high-contrast badge status.
- **Cards**: Clean White rounded containers (`#FFFFFF`) with subtle slate borders (`#E2E8F0`).
- **Interactive Buttons**: Rounded primary actions (`#2563EB` royal blue, `#10B981` emerald green, `#EF4444` crimson danger).
- **KPI Badges**: Modern rounded metric chips with light-tint backgrounds and bold contrast typography.
- **Quick Demo Bar**: Located at the bottom of the Login screen for 1-click credential loading.

---

## 5. Administrator Guide

### 5.1 Dashboard Overview
Upon logging in as `admin`, the **Admin Dashboard** displays:
- **Header KPIs**:
  - Total Active Teachers.
  - Leaves Marked Today.
  - Pending Slots Requiring Substitution.
  - Confirmed Substitutions Today.
- **Primary Action Bar**:
  - ⚡ **1-Click Auto Assign** (triggers the live progress engine).
  - 📝 **Mark Teacher Leave**.
  - 📅 **Manage Timetable**.
  - 🖨️ **Print Daily Circular**.

---

### 5.2 Teacher & Staff Management
Navigate to the **Teachers Tab** to manage your school's faculty roster:
1. **Adding a New Teacher**:
   - Click **`+ Add New Teacher`**.
   - Enter `Teacher ID` (e.g., `T047`), `Full Name`, `Username`, `Password`, `Primary Subject`, and optional `Department`/`Phone`.
   - Click **`Save Teacher`**.
2. **Primary Subject Default**:
   - The teacher's designated subject automatically defaults into class timetables when assigning this teacher, reducing repetitive typing while allowing easy manual changes for teachers taking multiple subjects (e.g., Maths & Statistics).
3. **Editing or Deactivating**:
   - Select any teacher in the table and click **`Edit Selected`**.
   - Set status to `INACTIVE` if a teacher has resigned or taken an extended sabbatical. Inactive teachers are completely hidden from substitution pools.

---

### 5.3 Timetable Setup & Class Grid View

#### Method A: Interactive Class Grid View
1. Select the **Timetable** tab and switch to **Class Grid View**.
2. Select the target **Class** (e.g. `8`) and **Division** (e.g. `A`).
3. The screen renders a full **Monday to Saturday × Periods 1 to 9** timetable matrix.
4. Double-click or click on any period cell to edit:
   - **Teacher Selection**: Choose teacher from dropdown.
   - **Subject**: Auto-populates with the teacher's primary subject, with an instant override box if they teach a secondary subject.
   - **Room Auto-Selection**: The system automatically suggests the designated room for that class (e.g., `Room 101`) or the teacher's laboratory room (e.g., `Bio Lab`).
5. Click **Save Slot**. Real-time collision detection ensures you cannot double-book a teacher or room in the same period.

#### Method B: Bulk Timetable Import
- If you have an existing timetable file, run the ASC/CSV import tool (`python import_asc_timetable.py` or CSV importer) to ingest hundreds of period entries in a single step.

---

### 5.4 Marking Teacher Leaves
1. Navigate to **Leave Management** or click **`📝 Mark Leave`**.
2. Select the **Teacher Name** from the searchable combobox.
3. Select the **Leave Date** (defaults to today; supports advance leave booking for tomorrow or next week).
4. Select **Leave Type** (`Casual Leave`, `Medical Leave`, `Duty Leave`, `Half Day`).
5. Enter the **Reason** (e.g., "Attending CBSE Workshop").
6. Click **`Confirm Leave`**.

> [!IMPORTANT]
> The moment leave is saved, the system immediately inspects the timetable and displays a breakdown dialog listing **all affected class periods** for that teacher on that day, complete with class names, periods, subjects, and room numbers.

---

### 5.5 1-Click Automated Substitution Engine & Live Dialog

To allocate an entire day's substitutions with zero manual calculations:

1. Click the large blue **`⚡ 1-Click Auto Assign`** button on the dashboard.
2. Choose **All Absent Teachers Today** (or pick a single absent teacher).
3. The **Intelligent Substitution Allocation Engine** modal opens:

```
┌────────────────────────────────────────────────────────────────────────┐
│ ⚡ Intelligent Substitution Allocation Engine             ● ALLOCATING │
│ Target Date: 2026-09-30  •  CBSE Non-Overlapping & Balancing Rules     │
├────────────────────────────────────────────────────────────────────────┤
│ Evaluating Period 4 • Class 5-A (IT)...                                │
│ [██████████████████████████████████░░░░░░░░] 60% (12/20 slots)         │
├──────────────────┬──────────────────────┬──────────────────────────────┤
│  CONFIRMED (12)  │    PROTECTED (2)     │       UNASSIGNED (0)         │
├──────────────────┴──────────────────────┴──────────────────────────────┤
│ ENGINE ACTIVITY STREAM                                                 │
│ [07:30:12] ✔ Period 1 (Class 10-A English): Assigned Ms. Jisha [High]   │
│ [07:30:13] ⏭ Period 2 (Class 3-A IT): Already substituted (Protected)  │
│ [07:30:14] ✔ Period 3 (Class 5-A Science): Assigned Ms. Anjana [High]  │
│ [07:30:15] ✔ Period 4 (Class 6-A IT): Assigned Ms. Rinky [Medium]      │
└────────────────────────────────────────────────────────────────────────┘
```

#### What You See During Execution:
- **Live Progress Bar**: Fills smoothly from 0% to 100% as each period is resolved.
- **KPI Badges**: Real-time counter cards showing Confirmed, Protected, and Unassigned counts.
- **Real-Time Activity Stream**: Shows every slot evaluated, candidate points, and assignment rationale.
- **Completion**: Once 100% is reached, the status badge turns green (`✔ COMPLETE`) and displays a final summary. Click **`Close & View Results`** to refresh your dashboard.

---

### 5.6 Manual Substitution Overrides
If school management prefers to choose a specific teacher for a sensitive class:
1. In the **Pending Substitutions** table, select the affected slot.
2. Click **`Manual Assign`**.
3. A modal opens listing **all free teachers for that period**, sorted by their exact algorithmic score.
4. Each candidate displays their **Rank, Name, Subject, Score, Badges, and Detailed Reason**.
5. Select your preferred candidate and click **`Confirm Override`**.
6. The substitution is saved with an audit note indicating manual assignment by Administrator.

---

### 5.7 Substitution Board & Exporting Circulars
- View all confirmed duties under the **Substitutions** tab.
- Click **`📄 Export Circular`** to generate a clean, formatted daily notice for the school staff room notice board.
- Supported export formats: **Formatted TXT Notice**, **CSV Spreadsheet**, or **Print View**.

---

## 6. Teacher Portal Guide

Teachers log in using their assigned username and password (e.g. `Aagi` / `Aagi@123`).

### 6.1 Viewing Today's Duties & Timetable
- **Top Card: Today's Substitution Duties**:
  - Highlights any substitution duties assigned to the teacher today in bold amber/emerald cards.
  - Details include: **Class & Division**, **Period Number**, **Subject to Supervise**, **Room Location**, and **Teacher Being Replaced**.
- **Regular Timetable Schedule**:
  - Displays the teacher's normal timetable for the current day of the week, with free periods clearly highlighted in soft gray.

### 6.2 Setting Priority Class Preference
Teachers often have a designated **Class Teacher** role (e.g. Class Teacher of 8-B). To ensure they cover their own class whenever an opening occurs:
1. In the Teacher Portal, navigate to the **⭐ Priority Class** card.
2. Select your designated **Class** (e.g. `8`) and **Division** (e.g. `B`) from the dropdown.
3. Click **`Save Priority Class`**.
4. The system updates your profile. Moving forward, whenever a teacher taking 8-B is absent, you will receive **+300 bonus points**, virtually guaranteeing you are selected first if free.
5. To change or clear this preference, click **`Clear Preference`**.

---

## 7. HOD & Principal Oversight Portal

Principals and Heads of Department log in with username `hod` / `hod123`.

### 7.1 Daily Oversight & Analytics
- Complete non-destructive oversight over all school divisions.
- Real-time tally of faculty on leave vs. faculty on duty.
- Instant inspection of any classroom's current teacher (regular or substitute).

### 7.2 Workload Fairness & Teacher Audits
- **Substitution Duty Distribution Table**:
  - Displays every teacher in the school alongside the number of substitutions they have performed this week, this month, and this term.
  - Helps HODs ensure that free periods are distributed equitably across junior and senior staff.

### 7.3 Exporting Official Daily Reports
- Generates official daily administration logs signed off by the Principal for CBSE inspection records.

---

## 8. Step-by-Step Daily Workflows

### Workflow A: Morning 30-Second Substitution Routine
1. **07:30 AM**: Administrator opens application, logs in as `admin`.
2. **07:31 AM**: Teachers call in sick; Admin clicks **`📝 Mark Leave`**, selects teacher names, and confirms leave.
3. **07:32 AM**: Admin clicks **`⚡ 1-Click Auto Assign`** $\to$ **All Absent Teachers**.
4. **07:33 AM**: System computes and allocates all 20+ periods in 3 seconds.
5. **07:34 AM**: Admin clicks **`📄 Export Circular`**, prints the notice for the staff room, and displays duties on the lobby screen.
6. **Done!** Zero manual chart lookups, zero double-bookings.

---

### Workflow B: Emergency Mid-Day Leave & Override
1. A teacher falls ill at 11:30 AM (after Period 4).
2. Admin opens **Leave Management**, marks the teacher absent for today.
3. System alerts: *3 periods remaining today (Periods 5, 6, 8).*
4. Admin clicks **`1-Click Auto Assign`**.
5. The engine automatically protects morning periods (1 to 4) and exclusively allocates periods 5, 6, and 8.

---

### Workflow C: Setting Up Senior Elective Streams
1. Admin opens **Timetable** $\to$ **Class Grid**.
2. Select **Class 11, Division SCI, Monday, Period 4**.
3. Add **Teacher T022 (Chemistry)** in Room `11sci`.
4. Add **Teacher T009 (Computer)** in Room `CS-Lab` for the **same period**.
5. System verifies different subjects and different rooms, and confirms the concurrent elective slot.

---

## 9. Database Administration, Backup & Setup

### Configuration (`db_config.json`)
The application connects to MySQL via `db_config.json`:
```json
{
  "host": "localhost",
  "user": "root",
  "password": "",
  "database": "school_management_db",
  "port": 3306
}
```

### 1-Click Database Backup
To take a complete SQL backup of all 46 teachers, timetables, and historical substitution logs:
```bash
python export_db.py
```
This updates `schema.sql` with a timestamped snapshot.

### Initializing on a New School PC
1. Install Python 3.10+ and MySQL (or XAMPP).
2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
3. Initialize the database and load school data:
   ```bash
   python setup_db.py
   ```
4. Launch the application:
   ```bash
   python main.py
   ```

---

## 10. Frequently Asked Questions & Troubleshooting

#### Q1: Why did Teacher X not get selected for Period 3 when they were free?
Check the 3 Hard Conflict Filters:
1. *Is Teacher X marked on leave today?*
2. *Does Teacher X have a regular class scheduled in Period 3?*
3. *Was Teacher X already assigned to substitute another class in Period 3?*
If they are free from all three, check their score vs. the winning teacher: a candidate who teaches that class regularly (+100 pts) or chose it as priority (+300 pts) will outrank a general free teacher (+10 pts).

#### Q2: What causes the MySQL error "Unread result found"?
This error occurs in unbuffered database clients when a query fetches only partial rows before the cursor closes. In this system, all database queries in `database.py` use **buffered cursors** (`buffered=True`) and safe exception handlers, completely eliminating socket residue.

#### Q3: How do we change a teacher's room or subject on the fly?
In the **Class Grid Timetable**, simply click on any cell. The room auto-selects based on previous history, but you can type any custom room name (e.g. `AV Room`, `Language Lab`) and save.

#### Q4: Can a teacher choose more than one Priority Class?
No. To maintain fairness across the entire school, each teacher can designate exactly **one** priority class (normally the class where they serve as the official Class Teacher).

#### Q5: Can the application run on school networks or online?
Yes! The system includes a lightweight web interface (`python web_app.py`) and is fully compatible with cloud-hosted MySQL servers (such as PythonAnywhere, AWS RDS, or local school intranet LANs).

---

*Document Version: 2.4.0 • Updated: September 2026 • CBSE School IT Administration Suite*
