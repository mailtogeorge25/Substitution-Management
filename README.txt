==============================================================================
CBSE CLASS 12 COMPUTER SCIENCE PROJECT
SCHOOL STAFF MANAGEMENT, TIMETABLE & SUBSTITUTION SYSTEM
==============================================================================

PROJECT TITLE:
School Staff Management, Timetable & Substitution System

DEVELOPED FOR:
CBSE Class 12 Computer Science Board Project

TECHNOLOGY STACK:
- Programming Language : Python 3.8+
- Graphical User Interface: Tkinter (Built-in standard Python library)
- Database System     : MySQL Server 5.7 / 8.0+
- Database Connector   : mysql-connector-python

==============================================================================
1. INSTALLATION & PREREQUISITES
==============================================================================
1. Python 3:
   Ensure Python 3.8 or higher is installed on your computer.

2. Install Dependencies:
   Open Command Prompt / Terminal and run:
   
   pip install -r requirements.txt
   
   (Installs mysql-connector-python, and tkmacosx if on macOS for native color rendering)

3. MySQL Server Setup:
   - Install MySQL Server (or XAMPP / WAMP with MySQL enabled).
   - Ensure MySQL service is running on your host (default port 3306).

==============================================================================
2. DATABASE CONFIGURATION & AUTOMATIC INITIALIZATION
==============================================================================
The application automatically creates the database ('school_management_db'),
creates all 5 required tables, and seeds 15 sample teachers and timetables!

Pre-Configured Connection Settings:
- Host     : localhost
- User     : root
- Password : mysql
- Database : school_management_db
- Port     : 3306

If your MySQL configuration differs:
1. You can launch the application and click "⚙ Database Settings" on the login screen.
2. Enter your MySQL host, username, and password, then click "Save & Test Connection".
OR
3. Manually edit 'db_config.json' in the project directory:
   {
       "host": "localhost",
       "user": "root",
       "password": "mysql",
       "database": "school_management_db",
       "port": 3306
   }

Alternatively, you can import 'schema.sql' directly using MySQL Workbench or phpMyAdmin.

==============================================================================
3. HOW TO RUN THE PROJECT
==============================================================================
Open Command Prompt / Terminal in the project directory and run:

python main.py

==============================================================================
4. DEFAULT LOGIN CREDENTIALS
==============================================================================
1. ADMINISTRATOR PORTAL:
   - Username: admin
   - Password: admin123
   - Role    : ADMIN
   (Full administrative access: Teacher CRUD, Timetable entry, Leave marking, Substitution confirmation, Reports)

2. TEACHER DASHBOARD:
   - Username: anu      (Mrs. Anu - Math Teacher)
   - Username: rahul    (Mr. Rahul - Physics Teacher)
   - Username: priya    (Ms. Priya - English Teacher)
   - Password: pass123
   - Role    : TEACHER
   (Personalized schedule, free periods, assigned substitution duties)

3. HOD / PRINCIPAL PORTAL:
   - Username: hod
   - Password: hod123
   - Role    : HOD / PRINCIPAL
   (View-only access to staff directory, master timetables, leave logs, and daily reports)

==============================================================================
5. MODULE EXPLANATION
==============================================================================
- main.py        : Launcher entry point. Initializes DB tables and coordinates GUI switching.
- config.py      : Holds database connection settings, design palette, fonts, and constants.
- database.py    : Executes MySQL queries using mysql-connector-python, creates tables, and seeds sample data.
- login.py       : GUI window for multi-role login authentication and DB setup popup.
- admin.py       : Complete Admin Portal with sidebar tabs for Teachers, Timetable Digitization, Leave, Substitution, and Reports.
- teacher.py     : Mobile-responsive style GUI showing daily timetable, free periods, and substitution assignments.
- hod.py         : Read-only Principal dashboard for staff and schedule monitoring.
- timetable.py   : SQL query handlers for master timetable grid, teacher slots, and free teacher lookups.
- leave.py       : Manages teacher leave records and automatically calculates affected class periods.
- substitution.py: Contains the core 4-Tier Automatic Substitution Priority Algorithm and conflict validator.
- reports.py     : Generates formatted daily substitution text reports and exports CSV files.
- schema.sql     : Standalone SQL script with DDL and sample data insertion statements.

==============================================================================
6. SUBSTITUTION ALGORITHM (PRIORITY RULES)
==============================================================================
When a teacher is marked absent on a date:
1. The system queries all class periods taught by the absent teacher on that day of week.
2. For each affected period, it identifies available candidate teachers and filters out:
   - Teachers on leave on that date.
   - Teachers who have a regular class scheduled in that period.
   - Teachers already assigned to another substitution in that period.
3. It evaluates and scores each free candidate using 4 Priority Rules:
   - Rule 1 (+100 pts) : Teaches another subject to the SAME class (e.g. Rahul teaches Physics to 8A).
   - Rule 2 (+50 pts)  : Teaches the SAME subject as the absent teacher (e.g. Suresh teaches Math).
   - Rule 3 (+10 pts)  : Other available free teacher.
   - Rule 4 (-15 pts/sub): Workload balancing penalty based on substitutions already assigned today.
4. Candidates are sorted by priority score. The administrator can review candidate alignment and confirm the assignment.
5. The confirmed substitution is stored in MySQL and immediately updated on the substitute teacher's dashboard.

==============================================================================
7. DEMONSTRATION WORKFLOW
==============================================================================
1. Log in as ADMIN ('admin' / 'admin123').
2. Click "📅 Enter Timetable" to view digitised paper timetables or add new slots.
3. Click "📝 Mark Leave", select 'Mrs. Anu' for today's date, and click "Mark Leave".
   -> System displays affected class periods (Period 1 8A, Period 2 7B, etc.).
4. Click "⚡ Auto Substitution", select the date and 'Mrs. Anu', click "Find Affected Periods".
5. Select Period 1 (Class 8A Math).
   -> System ranks candidate teachers (e.g. Mr. Rahul & Ms. Priya ranked highest as they teach 8A!).
6. Click "✔ CONFIRM SUBSTITUTE".
7. Log out and log in as TEACHER ('rahul' / 'pass123').
   -> Under "SUBSTITUTION DUTIES ASSIGNED TO ME", Period 1 Class 8A substitution is now displayed!
8. Log in as HOD ('hod' / 'hod123') to view daily overview and substitution reports.

==============================================================================
END OF README
==============================================================================
