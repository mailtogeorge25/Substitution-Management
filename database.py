import mysql.connector
from mysql.connector import Error
import config

def get_connection(include_db=True):
    """Establish and return a MySQL connection using configured parameters."""
    cfg = config.get_db_config()
    conn_params = {
        "host": cfg["host"],
        "user": cfg["user"],
        "password": cfg["password"],
        "port": cfg["port"]
    }
    if include_db:
        conn_params["database"] = cfg["database"]
    
    return mysql.connector.connect(**conn_params)

def execute_query(query, params=None):
    """Execute an INSERT, UPDATE, or DELETE query."""
    conn = None
    cursor = None
    try:
        conn = get_connection()
        cursor = conn.cursor(buffered=True)
        cursor.execute(query, params or ())
        conn.commit()
        last_id = cursor.lastrowid
        return True, last_id
    except Error as e:
        print(f"Database Query Error: {e}")
        if conn:
            try:
                conn.rollback()
            except Exception:
                pass
        return False, str(e)
    finally:
        if cursor:
            try:
                cursor.close()
            except Exception:
                pass
        if conn and conn.is_connected():
            try:
                conn.close()
            except Exception:
                pass

def fetch_all(query, params=None):
    """Fetch all rows for a SELECT query."""
    conn = None
    cursor = None
    try:
        conn = get_connection()
        cursor = conn.cursor(dictionary=True, buffered=True)
        cursor.execute(query, params or ())
        results = cursor.fetchall()
        return results
    except Error as e:
        print(f"Database Fetch Error: {e}")
        return []
    finally:
        if cursor:
            try:
                cursor.close()
            except Exception:
                pass
        if conn and conn.is_connected():
            try:
                conn.close()
            except Exception:
                pass

def fetch_one(query, params=None):
    """Fetch a single row for a SELECT query."""
    conn = None
    cursor = None
    try:
        conn = get_connection()
        cursor = conn.cursor(dictionary=True, buffered=True)
        cursor.execute(query, params or ())
        result = cursor.fetchone()
        return result
    except Error as e:
        print(f"Database Fetch One Error: {e}")
        return None
    finally:
        if cursor:
            try:
                cursor.close()
            except Exception:
                pass
        if conn and conn.is_connected():
            try:
                conn.close()
            except Exception:
                pass

def init_database():
    """Create database and required tables if they do not exist."""
    cfg = config.get_db_config()
    db_name = cfg["database"]

    try:
        # Step 1: Connect without database specified to create database if missing (local dev)
        try:
            conn = get_connection(include_db=False)
            cursor = conn.cursor(buffered=True)
            cursor.execute(f"CREATE DATABASE IF NOT EXISTS `{db_name}` DEFAULT CHARACTER SET utf8mb4;")
            cursor.close()
            conn.close()
        except Exception:
            pass  # On managed cloud hosts (like PythonAnywhere), database is pre-created in web console

        # Step 2: Connect to database and create tables
        conn = get_connection(include_db=True)
        cursor = conn.cursor(buffered=True)

        # Table: teachers
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS teachers (
                teacher_id VARCHAR(20) PRIMARY KEY,
                name VARCHAR(100) NOT NULL,
                username VARCHAR(50) UNIQUE NOT NULL,
                password VARCHAR(100) NOT NULL,
                subject VARCHAR(50) NOT NULL,
                department VARCHAR(50) DEFAULT NULL,
                phone VARCHAR(15) DEFAULT NULL,
                status VARCHAR(20) DEFAULT 'ACTIVE'
            ) ENGINE=InnoDB;
        """)

        # Table: users
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS users (
                user_id INT AUTO_INCREMENT PRIMARY KEY,
                username VARCHAR(50) UNIQUE NOT NULL,
                password VARCHAR(100) NOT NULL,
                role VARCHAR(20) NOT NULL,
                teacher_id VARCHAR(20),
                FOREIGN KEY (teacher_id) REFERENCES teachers(teacher_id) ON DELETE SET NULL ON UPDATE CASCADE
            ) ENGINE=InnoDB;
        """)

        # Table: timetable
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS timetable (
                timetable_id INT AUTO_INCREMENT PRIMARY KEY,
                teacher_id VARCHAR(20) NOT NULL,
                day VARCHAR(15) NOT NULL,
                period INT NOT NULL,
                class_name VARCHAR(10) NOT NULL,
                division VARCHAR(5) NOT NULL,
                subject VARCHAR(50) NOT NULL,
                room_no VARCHAR(20) DEFAULT 'Main Building',
                FOREIGN KEY (teacher_id) REFERENCES teachers(teacher_id) ON DELETE CASCADE ON UPDATE CASCADE,
                UNIQUE KEY unique_teacher_slot (teacher_id, day, period),
                UNIQUE KEY unique_class_subject_slot (class_name, division, day, period, subject)
            ) ENGINE=InnoDB;
        """)

        # Table: leave_records
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS leave_records (
                leave_id INT AUTO_INCREMENT PRIMARY KEY,
                teacher_id VARCHAR(20) NOT NULL,
                leave_date DATE NOT NULL,
                leave_type VARCHAR(50) NOT NULL,
                reason TEXT,
                status VARCHAR(20) DEFAULT 'APPROVED',
                FOREIGN KEY (teacher_id) REFERENCES teachers(teacher_id) ON DELETE CASCADE ON UPDATE CASCADE,
                UNIQUE KEY unique_teacher_leave (teacher_id, leave_date)
            ) ENGINE=InnoDB;
        """)

        # Table: substitutions
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS substitutions (
                sub_id INT AUTO_INCREMENT PRIMARY KEY,
                sub_date DATE NOT NULL,
                period INT NOT NULL,
                class_name VARCHAR(10) NOT NULL,
                division VARCHAR(5) NOT NULL,
                subject VARCHAR(50) NOT NULL,
                absent_teacher_id VARCHAR(20) NOT NULL,
                substitute_teacher_id VARCHAR(20) NOT NULL,
                status VARCHAR(20) DEFAULT 'CONFIRMED',
                assigned_by VARCHAR(50) DEFAULT 'ADMIN',
                reason_assigned VARCHAR(255),
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (absent_teacher_id) REFERENCES teachers(teacher_id) ON DELETE CASCADE,
                FOREIGN KEY (substitute_teacher_id) REFERENCES teachers(teacher_id) ON DELETE CASCADE,
                UNIQUE KEY unique_sub_subject_slot (class_name, division, sub_date, period, absent_teacher_id)
            ) ENGINE=InnoDB;
        """)

        # Table: teacher_priority_class (Stores the single priority class chosen by each teacher)
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS teacher_priority_class (
                teacher_id VARCHAR(20) PRIMARY KEY,
                class_name VARCHAR(10) NOT NULL,
                division VARCHAR(5) NOT NULL,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
                FOREIGN KEY (teacher_id) REFERENCES teachers(teacher_id) ON DELETE CASCADE
            ) ENGINE=InnoDB;
        """)

        # Migration: Update unique constraints to support parallel elective slots
        try:
            cursor.execute("""
                SELECT COUNT(*) FROM information_schema.statistics 
                WHERE table_schema = %s AND table_name = 'timetable' AND index_name = 'unique_class_slot'
            """, (db_name,))
            row = cursor.fetchone()
            if row and row[0] > 0:
                cursor.execute("ALTER TABLE timetable DROP INDEX unique_class_slot;")

            cursor.execute("""
                SELECT COUNT(*) FROM information_schema.statistics 
                WHERE table_schema = %s AND table_name = 'timetable' AND index_name = 'unique_class_subject_slot'
            """, (db_name,))
            row = cursor.fetchone()
            if not row or row[0] == 0:
                cursor.execute("ALTER TABLE timetable ADD UNIQUE KEY unique_class_subject_slot (class_name, division, day, period, subject);")
        except Exception as e:
            print(f"Notice during timetable index migration: {e}")

        try:
            cursor.execute("""
                SELECT COUNT(*) FROM information_schema.statistics 
                WHERE table_schema = %s AND table_name = 'substitutions' AND index_name = 'unique_sub_slot'
            """, (db_name,))
            row = cursor.fetchone()
            if row and row[0] > 0:
                cursor.execute("ALTER TABLE substitutions DROP INDEX unique_sub_slot;")

            cursor.execute("""
                SELECT COUNT(*) FROM information_schema.statistics 
                WHERE table_schema = %s AND table_name = 'substitutions' AND index_name = 'unique_sub_subject_slot'
            """, (db_name,))
            row = cursor.fetchone()
            if not row or row[0] == 0:
                cursor.execute("ALTER TABLE substitutions ADD UNIQUE KEY unique_sub_subject_slot (class_name, division, sub_date, period, absent_teacher_id);")
        except Exception as e:
            print(f"Notice during substitutions index migration: {e}")

        # Ensure teachers department and phone columns allow NULL
        try:
            cursor.execute("ALTER TABLE teachers MODIFY COLUMN department VARCHAR(50) DEFAULT NULL;")
        except Exception:
            pass
        try:
            cursor.execute("ALTER TABLE teachers MODIFY COLUMN phone VARCHAR(15) DEFAULT NULL;")
        except Exception:
            pass

        # Migration: Ensure teacher_confirmed and teacher_confirmed_at exist in substitutions
        try:
            cursor.execute("""
                SELECT COUNT(*) FROM information_schema.columns 
                WHERE table_schema = %s AND table_name = 'substitutions' AND column_name = 'teacher_confirmed'
            """, (db_name,))
            row = cursor.fetchone()
            if not row or row[0] == 0:
                cursor.execute("ALTER TABLE substitutions ADD COLUMN teacher_confirmed TINYINT(1) DEFAULT 0, ADD COLUMN teacher_confirmed_at TIMESTAMP NULL DEFAULT NULL;")
        except Exception as e:
            print(f"Notice during substitutions confirmation columns migration: {e}")

        conn.commit()
        cursor.close()
        conn.close()

        # Seed sample data if database is empty
        seed_sample_data()
        return True, "Database initialized successfully."

    except Error as e:
        print(f"Database Initialization Error: {e}")
        return False, str(e)

def seed_sample_data(force_timetable=False):
    """Populate default users, 15 teachers, and complete sample timetables."""
    # Check if teachers already populated
    existing_teachers = fetch_all("SELECT COUNT(*) as cnt FROM teachers;")
    if not existing_teachers or existing_teachers[0]["cnt"] == 0:
        # Seed Admin User
        execute_query(
            "INSERT IGNORE INTO users (username, password, role, teacher_id) VALUES (%s, %s, %s, %s)",
            ("admin", "admin123", "ADMIN", None)
        )

        # Seed HOD / Principal User
        execute_query(
            "INSERT IGNORE INTO users (username, password, role, teacher_id) VALUES (%s, %s, %s, %s)",
            ("hod", "hod123", "HOD", None)
        )

        # 46 Teachers
        sample_teachers = [
            ("T001", "Ms. Aagi", "Aagi", "Aagi@123", "Social Science"),
            ("T002", "Ms. Aiswarya", "Aiswarya", "Aiswarya@123", "Social Science"),
            ("T003", "Ms. Aleena Paul", "Aleena Paul", "Aleena@123", "Maths"),
            ("T004", "Ms. Aneena Rose", "Aneena Rose", "Aneena@123", "English"),
            ("T005", "Ms. Anjana", "Anjana", "Anjana@123", "Malayalam"),
            ("T006", "Sr. Anu", "Anu", "Anu@123", "English"),
            ("T007", "Ms. Deepa", "Deepa", "Deepa@123", "Physics"),
            ("T008", "Ms. Fousiya", "Fousiya", "Fousiya@123", "English"),
            ("T009", "Ms. Frincy", "Frincy", "Frincy@123", "Computer"),
            ("T010", "Ms. Geetha", "Geetha", "Geetha@123", "Accountancy"),
            ("T011", "Ms. Gigy", "Gigy", "Gigy@123", "Computer"),
            ("T012", "Fr. Gladrin", "Gladrin", "Gladrin@123", "Science"),
            ("T013", "Mr. Jain Jose K", "Jain Jose K", "Jain@123", "Biology"),
            ("T014", "Ms. Jainy", "Jainy", "Jainy@123", "Social Science"),
            ("T015", "Ms. Jaisy", "Jaisy", "Jaisy@123", "Hindi"),
            ("T016", "Ms. Jayanthy", "Jayanthy", "Jayanthy@123", "Hindi"),
            ("T017", "Ms. Jegy", "Jegy", "Jegy@123", "Malayalam"),
            ("T018", "Ms. Jemcy", "Jemcy", "Jemcy@123", "Biology"),
            ("T019", "Ms. Jenny", "Jenny", "Jenny@123", "Malayalam"),
            ("T020", "Ms. Jilna", "Jilna", "Jilna@123", "Science"),
            ("T021", "Ms. Jisha", "Jisha", "Jisha@123", "Social Science"),
            ("T022", "Ms. Jishy", "Jishy", "Jishy@123", "Chemistry"),
            ("T023", "Ms. Jolly", "Jolly", "Jolly@123", "Hindi"),
            ("T024", "Ms. Jomol", "Jomol", "Jomol@123", "Maths"),
            ("T025", "Ms. Lisha", "Lisha", "Lisha@123", "Malayalam"),
            ("T026", "Ms. Meriline", "Meriline", "Meriline@123", "IT"),
            ("T027", "Ms. Nima P", "Nima P", "Nima@123", "English"),
            ("T028", "Ms. Nisha", "Nisha", "Nisha@123", "Maths"),
            ("T029", "Ms. Nishitha", "Nishitha", "Nishitha@123", "English"),
            ("T030", "Mr. Poius", "Poius", "Poius@123", "Physical Education"),
            ("T031", "Mr. Polner", "Polner", "Polner@123", "Physics"),
            ("T032", "Mr. Prajith VP", "Prajith VP", "Prajith@123", "Art"),
            ("T033", "Ms. Reena", "Reena", "Reena@123", "Social Science"),
            ("T034", "Ms. Remya", "Remya", "Remya@123", "Malayalam"),
            ("T035", "Ms. Rinky", "Rinky", "Rinky@123", "English"),
            ("T036", "Mr. Sajish", "Sajish", "Sajish@123", "Maths"),
            ("T037", "Ms. Sandhya", "Sandhya", "Sandhya@123", "Hindi"),
            ("T038", "Ms. Seena", "Seena", "Seena@123", "Maths"),
            ("T039", "Ms. Shalu", "Shalu", "Shalu@123", "IT"),
            ("T040", "Ms. Sheeja", "Sheeja", "Sheeja@123", "Hindi"),
            ("T041", "Ms. Sheetal", "Sheetal", "Sheetal@123", "Physical Education"),
            ("T042", "Ms. Sona", "Sona", "Sona@123", "Accountancy"),
            ("T043", "Ms. Subha", "Subha", "Subha@123", "Music"),
            ("T044", "Ms. Subini", "Subini", "Subini@123", "English"),
            ("T045", "Ms. Tintu", "Tintu", "Tintu@123", "Malayalam"),
            ("T046", "Ms. Vandhana", "Vandhana", "Vandhana@123", "Library"),
        ]

        for tid, name, uname, pwd, subj in sample_teachers:
            # Add to teachers table
            execute_query(
                "INSERT INTO teachers (teacher_id, name, username, password, subject, status) VALUES (%s, %s, %s, %s, %s, 'ACTIVE')",
                (tid, name, uname, pwd, subj)
            )
            # Add corresponding teacher user
            execute_query(
                "INSERT INTO users (username, password, role, teacher_id) VALUES (%s, %s, 'TEACHER', %s)",
                (uname, pwd, tid)
            )

    # Check if timetable already populated
    existing_tt = fetch_all("SELECT COUNT(*) as cnt FROM timetable;")
    if not force_timetable and existing_tt and existing_tt[0]["cnt"] > 0:
        return  # Timetable data already exists

    # Seed Comprehensive Timetable entries across Monday to Saturday
    # Structuring clear regular teaching slots for Mrs. Anu (T001), Mr. Rahul (T002), Ms. Priya (T003), etc.
    # Note: Mrs. Anu teaches 8A (P1 Math), 7B (P2 Math), 9A (P4 Math), 8C (P5 Math), 10A (P7 Math) on Monday.
    # Mr. Rahul teaches 8A (P2 Physics), 9B (P3 Physics), 7A (P5 Physics), 10A (P6 Physics) on Monday.
    # Ms. Priya teaches 8A (P4 English), 7B (P1 English), 9A (P3 English), 8B (P6 English) on Monday.
    
    sample_timetable = [
        # --- MONDAY ---
        # T001 Mrs. Anu (Math)
        ("T001", "Monday", 1, "8", "A", "Maths", "Room 101"),
        ("T001", "Monday", 2, "7", "B", "Maths", "Room 102"),
        ("T001", "Monday", 4, "9", "A", "Maths", "Room 201"),
        ("T001", "Monday", 5, "8", "C", "Maths", "Room 103"),
        ("T001", "Monday", 7, "10", "A", "Maths", "Room 301"),

        # T002 Mr. Rahul (Physics - also teaches 8A!)
        ("T002", "Monday", 2, "8", "A", "Physics", "Room 101"),
        ("T002", "Monday", 3, "8", "A", "Physics", "Room 101"), # Free P1, P4, P5, P7
        ("T002", "Monday", 5, "7", "A", "Physics", "Room 102"),
        ("T002", "Monday", 6, "10", "A", "Physics", "Lab 1"),

        # T003 Ms. Priya (English - also teaches 8A!)
        ("T003", "Monday", 1, "7", "B", "English", "Room 102"),
        ("T003", "Monday", 3, "9", "A", "English", "Room 201"),
        ("T003", "Monday", 4, "8", "A", "English", "Room 101"),
        ("T003", "Monday", 6, "8", "B", "English", "Room 104"),

        # T004 Mr. Suresh (Maths - Same Subject!)
        ("T004", "Monday", 2, "9", "B", "Maths", "Room 202"),
        ("T004", "Monday", 3, "7", "A", "Maths", "Room 105"),
        ("T004", "Monday", 6, "6", "A", "Maths", "Room 001"),

        # T005 Ms. Maria (Chemistry)
        ("T005", "Monday", 1, "9", "A", "Chemistry", "Lab 2"),
        ("T005", "Monday", 4, "10", "A", "Chemistry", "Lab 2"),
        ("T005", "Monday", 5, "9", "B", "Chemistry", "Lab 2"),

        # T006 Mr. John (Computer Science)
        ("T006", "Monday", 2, "10", "A", "Computer Science", "CS Lab"),
        ("T006", "Monday", 3, "10", "B", "Computer Science", "CS Lab"),
        ("T006", "Monday", 7, "8", "A", "Computer Science", "CS Lab"),

        # T007 Mrs. Deepa (Biology)
        ("T007", "Monday", 1, "10", "A", "Biology", "Bio Lab"),
        ("T007", "Monday", 5, "10", "B", "Biology", "Bio Lab"),

        # T008 Mr. Rajesh (Social Science)
        ("T008", "Monday", 2, "8", "C", "Social Science", "Room 103"),
        ("T008", "Monday", 4, "7", "B", "Social Science", "Room 102"),

        # T009 Ms. Sunita (Hindi)
        ("T009", "Monday", 1, "6", "A", "Hindi", "Room 001"),
        ("T009", "Monday", 3, "7", "B", "Hindi", "Room 102"),

        # T010 Mr. Vikram (PE)
        ("T010", "Monday", 4, "6", "A", "Physical Education", "Ground"),
        ("T010", "Monday", 5, "8", "A", "Physical Education", "Ground"),

        # --- TUESDAY TO SATURDAY ENTRIES ---
        # T001 Mrs. Anu
        ("T001", "Tuesday", 1, "8", "A", "Maths", "Room 101"),
        ("T001", "Tuesday", 3, "7", "B", "Maths", "Room 102"),
        ("T001", "Tuesday", 5, "9", "A", "Maths", "Room 201"),
        ("T001", "Wednesday", 2, "8", "A", "Maths", "Room 101"),
        ("T001", "Wednesday", 4, "7", "B", "Maths", "Room 102"),
        ("T001", "Thursday", 1, "8", "A", "Maths", "Room 101"),
        ("T001", "Thursday", 6, "9", "A", "Maths", "Room 201"),
        ("T001", "Friday", 1, "8", "A", "Maths", "Room 101"),
        ("T001", "Friday", 2, "7", "B", "Maths", "Room 102"),
        ("T001", "Friday", 4, "9", "A", "Maths", "Room 201"),
        ("T001", "Friday", 5, "8", "C", "Maths", "Room 103"),
        ("T001", "Saturday", 2, "8", "A", "Maths", "Room 101"),

        # T002 Mr. Rahul
        ("T002", "Tuesday", 2, "8", "A", "Physics", "Room 101"),
        ("T002", "Wednesday", 1, "8", "A", "Physics", "Room 101"),
        ("T002", "Friday", 2, "8", "A", "Physics", "Room 101"),

        # T003 Ms. Priya
        ("T003", "Tuesday", 4, "8", "A", "English", "Room 101"),
        ("T003", "Wednesday", 3, "8", "A", "English", "Room 101"),
        ("T003", "Friday", 4, "8", "A", "English", "Room 101"),

        # T004 Mr. Suresh
        ("T004", "Friday", 3, "9", "B", "Maths", "Room 202"),
        ("T004", "Friday", 6, "7", "A", "Maths", "Room 105"),

        # T006 Mr. John
        ("T006", "Friday", 2, "10", "B", "Computer Science", "CS Lab"),
        ("T006", "Friday", 7, "8", "A", "Computer Science", "CS Lab"),
    ]

    for tid, day, period, cname, div, subj, room in sample_timetable:
        execute_query(
            "INSERT IGNORE INTO timetable (teacher_id, day, period, class_name, division, subject, room_no) VALUES (%s, %s, %s, %s, %s, %s, %s)",
            (tid, day, period, cname, div, subj, room)
        )
