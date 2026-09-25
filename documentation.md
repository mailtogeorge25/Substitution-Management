# CBSE CLASS 12 COMPUTER SCIENCE PROJECT REPORT

---

## 1. TITLE OF THE PROJECT
**SCHOOL STAFF MANAGEMENT, TIMETABLE & AUTOMATIC SUBSTITUTION SYSTEM**

---

## 2. AIM
To develop a computer-based management software using **Python, MySQL, and Tkinter GUI** to digitize paper timetables, manage teacher leave records, and automatically compute intelligent, conflict-free teacher substitutions based on a multi-tier priority algorithm in a school environment.

---

## 3. PROBLEM STATEMENT
In traditional school administration:
1. Timetables are maintained in paper or physical chart form, making rapid searching, updates, and conflict checking difficult.
2. When a teacher goes on leave unexpectedly, school administrators manually inspect paper timetables to find free teachers, which is time-consuming, prone to human error, and often results in double-booking or unfair distribution of substitution duties.
3. Teachers lack a real-time digitized view of their daily schedules, free periods, and assigned substitution duties.

---

## 4. OBJECTIVES
- **Digitization**: Enable administrators to enter existing physical paper timetables into a structured MySQL database.
- **Role-Based Authentication**: Secure access for Administrators, Teachers, and HOD/Principal roles.
- **Leave Management**: Mark teacher absences and automatically identify all affected class periods for that day.
- **Algorithmic Substitution Engine**: Automatically rank candidate substitute teachers based on 4 priority rules:
  1. *Same Class Teacher* (Teachers already familiar with the affected class).
  2. *Same Subject Teacher* (Subject area experts).
  3. *Other Free Teachers*.
  4. *Workload Balancing* (Fair distribution based on substitutions assigned today).
- **Conflict Checking**: Enforce strict validation to ensure no teacher is assigned if they are on leave, have a regular class, or are already assigned another substitution.
- **Teacher Dashboard**: Provide a clean dashboard displaying daily schedules, free periods, and substitution duties.
- **Reporting**: Generate daily substitution reports exportable as formatted text or CSV files.

---

## 5. HARDWARE & SOFTWARE REQUIREMENTS

### Hardware Requirements
- **Processor**: Intel Core i3 / AMD Ryzen 3 or higher.
- **RAM**: Minimum 4 GB RAM.
- **Hard Disk**: 250 MB free disk space.
- **Display**: 1280 x 720 display resolution or higher.

### Software Requirements
- **Operating System**: Windows 10 / 11, Linux, or macOS.
- **Programming Language**: Python 3.8 or higher.
- **Database Server**: MySQL Server 5.7 / 8.0+.
- **Python Libraries**: `mysql-connector-python`, `tkinter` (Standard Python Library).

---

## 6. DATABASE DESIGN & SCHEMA

The database `school_management_db` consists of 5 normalized relational tables:

```
+------------------+         +------------------+
|     TEACHERS     |         |      USERS       |
+------------------+         +------------------+
| PK teacher_id    | <------ | PK user_id       |
|    name          |         |    username      |
|    username      |         |    password      |
|    password      |         |    role          |
|    subject       |         | FK teacher_id    |
|    department    |         +------------------+
|    phone         |
|    status        |
+------------------+
    |         |
    |         +-----------------------+
    v                                 v
+------------------+         +------------------+
|    TIMETABLE     |         |  LEAVE_RECORDS   |
+------------------+         +------------------+
| PK timetable_id  |         | PK leave_id      |
| FK teacher_id    |         | FK teacher_id    |
|    day           |         |    leave_date    |
|    period        |         |    leave_type    |
|    class_name    |         |    reason        |
|    division      |         |    status        |
|    subject       |         +------------------+
|    room_no       |
+------------------+
```

### Table 1: `teachers`
- `teacher_id` (VARCHAR(20), PRIMARY KEY): Unique identifier (e.g., T001).
- `name` (VARCHAR(100)): Teacher's full name.
- `username` (VARCHAR(50), UNIQUE): User credential username.
- `password` (VARCHAR(100)): User password.
- `subject` (VARCHAR(50)): Primary subject expertise.
- `department` (VARCHAR(50)): Department division.
- `phone` (VARCHAR(15)): Contact number.
- `status` (VARCHAR(20)): 'ACTIVE' or 'INACTIVE'.

### Table 2: `users`
- `user_id` (INT, PRIMARY KEY, AUTO_INCREMENT).
- `username` (VARCHAR(50), UNIQUE).
- `password` (VARCHAR(100)).
- `role` (VARCHAR(20)): 'ADMIN', 'TEACHER', 'HOD'.
- `teacher_id` (VARCHAR(20), FOREIGN KEY -> `teachers.teacher_id`).

### Table 3: `timetable`
- `timetable_id` (INT, PRIMARY KEY, AUTO_INCREMENT).
- `teacher_id` (VARCHAR(20), FOREIGN KEY -> `teachers.teacher_id`).
- `day` (VARCHAR(15)): Monday to Saturday.
- `period` (INT): Period number (1–8).
- `class_name` (VARCHAR(10)): Class (e.g., 8, 9, 10).
- `division` (VARCHAR(5)): Division (A, B, C).
- `subject` (VARCHAR(50)): Subject taught during slot.
- `room_no` (VARCHAR(20)): Classroom number.

### Table 4: `leave_records`
- `leave_id` (INT, PRIMARY KEY, AUTO_INCREMENT).
- `teacher_id` (VARCHAR(20), FOREIGN KEY -> `teachers.teacher_id`).
- `leave_date` (DATE): Date of absence.
- `leave_type` (VARCHAR(50)): Casual, Sick, etc.
- `reason` (TEXT): Description.
- `status` (VARCHAR(20)): Approved/Pending.

### Table 5: `substitutions`
- `sub_id` (INT, PRIMARY KEY, AUTO_INCREMENT).
- `sub_date` (DATE): Date of substitution.
- `period` (INT): Period number.
- `class_name` (VARCHAR(10)): Affected class.
- `division` (VARCHAR(5)): Division.
- `subject` (VARCHAR(50)): Subject.
- `absent_teacher_id` (VARCHAR(20), FOREIGN KEY -> `teachers.teacher_id`).
- `substitute_teacher_id` (VARCHAR(20), FOREIGN KEY -> `teachers.teacher_id`).
- `status` (VARCHAR(20)): Confirmed/Cancelled.
- `assigned_by` (VARCHAR(50)): Administrator username.
- `reason_assigned` (VARCHAR(255)): Algorithm priority justification.

---

## 7. MODULES & SYSTEM ARCHITECTURE

1. **`main.py`**: Application entry point. Initializes database connection and handles view navigation between login and dashboards.
2. **`config.py`**: Central repository for application constants, color themes, font settings, and database JSON connection configuration.
3. **`database.py`**: Database abstraction layer utilizing `mysql.connector`. Manages schema creation, table initialization, parameterized query execution, and seed data population.
4. **`login.py`**: Modern Tkinter login interface supporting role selection (Admin, Teacher, HOD) and interactive database settings configuration.
5. **`admin.py`**: Master Administrator GUI containing tabbed interfaces for Teacher Management, Timetable Entry, Leave Marking, Automatic Substitution Generator, Daily Reports, and Search.
6. **`teacher.py`**: Mobile-responsive style GUI dashboard for teachers to view daily schedules, free periods, and assigned substitution duties.
7. **`hod.py`**: Read-only monitoring dashboard for Principals and HODs to view staff directories, timetables, and reports without write permissions.
8. **`timetable.py`**: Query engine for master timetable operations, class schedules, and free teacher identification.
9. **`leave.py`**: Leave management module that calculates affected timetable periods when a teacher is marked absent.
10. **`substitution.py`**: Core priority algorithm module that ranks substitute candidates and verifies conflict constraints.
11. **`reports.py`**: Formatted text and CSV report generation engine.

---

## 8. AUTOMATIC SUBSTITUTION ALGORITHM

```
               [ Mark Teacher Absent on Date D ]
                              │
                              ▼
            [ Query Affected Timetable Slots for Day ]
                              │
                              ▼
        [ For Each Affected Slot (Period P, Class C-Div) ]
                              │
                              ▼
            [ Fetch All Active School Teachers ]
                              │
                              ▼
              [ Apply Strict Conflict Filters ]
              - Filter out Absent Teacher
              - Filter out Teachers on Leave on Date D
              - Filter out Teachers with Regular Class in Period P
              - Filter out Teachers with Existing Sub in Period P
                              │
                              ▼
               [ Calculate Candidate Score S ]
       ┌──────────────────────┴──────────────────────┐
       │                                             │
Rule 1: Teaches Class C-Div?                 Rule 2: Same Subject?
       (+100 Points)                                (+50 Points)
       │                                             │
       └──────────────────────┬──────────────────────┘
                              │
                     Rule 3: Other Free Teacher?
                            (+10 Points)
                              │
                     Rule 4: Workload Penalty
                       (-15 Points per Sub Today)
                              │
                              ▼
             [ Sort Candidates Descending by Score ]
                              │
                              ▼
               [ Display Candidate Priority List ]
                              │
                              ▼
            [ Admin Review & Confirm Substitution ]
                              │
                              ▼
             [ Store Confirmed Sub in MySQL DB ]
                              │
                              ▼
            [ Update Teacher Dashboard Instantly ]
```

---

## 9. RESULT & VERIFICATION
- Successfully digitized paper timetables for 15+ teachers across Classes 1–10.
- Demonstrated automatic detection of affected periods upon marking leave for Mrs. Anu.
- Verified priority scoring: Teachers of Class 8A (e.g., Mr. Rahul and Ms. Priya) received top priority score for Class 8A substitution over non-class teachers.
- Verified strict conflict handling: Attempts to assign a busy or on-leave teacher are blocked with clear diagnostic dialogs.
- Generated and exported clean daily substitution reports to text and CSV format.

---

## 10. CONCLUSION
The **School Staff Management, Timetable & Substitution System** successfully automates a vital administrative task in school management. Built using standard **Python, MySQL, and Tkinter**, the project meets all CBSE Class 12 CS guidelines while solving real-world operational challenges.

---

## 11. FUTURE SCOPE
- **Mobile Application**: Connect the existing MySQL database to a Flutter or React Native mobile app for push notifications.
- **SMS / WhatsApp Alerts**: Integrate SMS/WhatsApp API (such as Twilio) to send instant alerts to substitute teachers when assigned duties.
- **AI-Based Analytics**: Incorporate historical leave patterns to predict substitution bottlenecks ahead of time.
