"""
Utility script to export the current live MySQL database (teachers, users, timetable, priority classes)
into schema.sql so that anyone cloning the repository from Git gets the exact complete data.
"""
import database

def escape_sql(val):
    if val is None:
        return "NULL"
    return "'" + str(val).replace("\\", "\\\\").replace("'", "''") + "'"

def export_database_to_sql(output_file="schema.sql"):
    teachers = database.fetch_all("SELECT * FROM teachers ORDER BY teacher_id")
    users = database.fetch_all("SELECT * FROM users ORDER BY user_id")
    timetable_entries = database.fetch_all("SELECT * FROM timetable ORDER BY timetable_id")
    priority_classes = database.fetch_all("SELECT * FROM teacher_priority_class ORDER BY teacher_id")

    lines = []
    lines.append("-- ============================================================================")
    lines.append("-- CBSE CLASS 12 COMPUTER SCIENCE PROJECT")
    lines.append("-- SCHOOL STAFF MANAGEMENT, TIMETABLE & SUBSTITUTION SYSTEM")
    lines.append(f"-- MYSQL DATABASE SCHEMA & FULL LIVE DATA SCRIPT ({len(timetable_entries)} TIMETABLE SLOTS)")
    lines.append("-- ============================================================================\n")
    lines.append("CREATE DATABASE IF NOT EXISTS `school_management_db` DEFAULT CHARACTER SET utf8mb4;")
    lines.append("USE `school_management_db`;\n")
    lines.append("-- Drop existing tables in reverse foreign key order if recreating")
    lines.append("DROP TABLE IF EXISTS `teacher_priority_class`;")
    lines.append("DROP TABLE IF EXISTS `substitutions`;")
    lines.append("DROP TABLE IF EXISTS `leave_records`;")
    lines.append("DROP TABLE IF EXISTS `timetable`;")
    lines.append("DROP TABLE IF EXISTS `users`;")
    lines.append("DROP TABLE IF EXISTS `teachers`;\n")

    lines.append("-- ----------------------------------------------------------------------------")
    lines.append("-- 1. TEACHERS TABLE")
    lines.append("-- Stores full teacher profiles, subject expertise, and department info")
    lines.append("-- ----------------------------------------------------------------------------")
    lines.append("CREATE TABLE `teachers` (")
    lines.append("  `teacher_id` VARCHAR(20) NOT NULL,")
    lines.append("  `name` VARCHAR(100) NOT NULL,")
    lines.append("  `username` VARCHAR(50) NOT NULL,")
    lines.append("  `password` VARCHAR(100) NOT NULL,")
    lines.append("  `subject` VARCHAR(50) NOT NULL,")
    lines.append("  `department` VARCHAR(50) DEFAULT NULL,")
    lines.append("  `phone` VARCHAR(15) DEFAULT NULL,")
    lines.append("  `status` VARCHAR(20) DEFAULT 'ACTIVE',")
    lines.append("  PRIMARY KEY (`teacher_id`),")
    lines.append("  UNIQUE KEY `unique_username` (`username`)")
    lines.append(") ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;\n")

    lines.append("-- ----------------------------------------------------------------------------")
    lines.append("-- 2. USERS TABLE")
    lines.append("-- Handles authentication for Admin, Teachers, and HOD/Principal roles")
    lines.append("-- ----------------------------------------------------------------------------")
    lines.append("CREATE TABLE `users` (")
    lines.append("  `user_id` INT AUTO_INCREMENT NOT NULL,")
    lines.append("  `username` VARCHAR(50) NOT NULL,")
    lines.append("  `password` VARCHAR(100) NOT NULL,")
    lines.append("  `role` VARCHAR(20) NOT NULL,")
    lines.append("  `teacher_id` VARCHAR(20) DEFAULT NULL,")
    lines.append("  PRIMARY KEY (`user_id`),")
    lines.append("  UNIQUE KEY `unique_user_auth` (`username`),")
    lines.append("  KEY `fk_users_teachers` (`teacher_id`),")
    lines.append("  CONSTRAINT `fk_users_teachers` FOREIGN KEY (`teacher_id`) REFERENCES `teachers` (`teacher_id`) ON DELETE SET NULL ON UPDATE CASCADE")
    lines.append(") ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;\n")

    lines.append("-- ----------------------------------------------------------------------------")
    lines.append("-- 3. TIMETABLE TABLE")
    lines.append("-- Master timetable records with parallel elective support (Option 2)")
    lines.append("-- ----------------------------------------------------------------------------")
    lines.append("CREATE TABLE `timetable` (")
    lines.append("  `timetable_id` INT AUTO_INCREMENT NOT NULL,")
    lines.append("  `teacher_id` VARCHAR(20) NOT NULL,")
    lines.append("  `day` VARCHAR(15) NOT NULL,")
    lines.append("  `period` INT NOT NULL,")
    lines.append("  `class_name` VARCHAR(10) NOT NULL,")
    lines.append("  `division` VARCHAR(5) NOT NULL,")
    lines.append("  `subject` VARCHAR(50) NOT NULL,")
    lines.append("  `room_no` VARCHAR(20) DEFAULT 'Main Building',")
    lines.append("  PRIMARY KEY (`timetable_id`),")
    lines.append("  UNIQUE KEY `unique_class_subject_slot` (`class_name`, `division`, `day`, `period`, `subject`),")
    lines.append("  UNIQUE KEY `unique_teacher_class_subject_slot` (`teacher_id`, `day`, `period`, `class_name`, `division`, `subject`),")
    lines.append("  KEY `idx_timetable_teacher` (`teacher_id`),")
    lines.append("  CONSTRAINT `fk_timetable_teachers` FOREIGN KEY (`teacher_id`) REFERENCES `teachers` (`teacher_id`) ON DELETE CASCADE ON UPDATE CASCADE")
    lines.append(") ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;\n")

    lines.append("-- ----------------------------------------------------------------------------")
    lines.append("-- 4. LEAVE RECORDS TABLE")
    lines.append("-- Stores marked teacher leaves and absence records")
    lines.append("-- ----------------------------------------------------------------------------")
    lines.append("CREATE TABLE `leave_records` (")
    lines.append("  `leave_id` INT AUTO_INCREMENT NOT NULL,")
    lines.append("  `teacher_id` VARCHAR(20) NOT NULL,")
    lines.append("  `leave_date` DATE NOT NULL,")
    lines.append("  `leave_type` VARCHAR(50) NOT NULL,")
    lines.append("  `reason` TEXT DEFAULT NULL,")
    lines.append("  `status` VARCHAR(20) DEFAULT 'APPROVED',")
    lines.append("  PRIMARY KEY (`leave_id`),")
    lines.append("  UNIQUE KEY `unique_teacher_leave` (`teacher_id`, `leave_date`),")
    lines.append("  CONSTRAINT `fk_leave_teachers` FOREIGN KEY (`teacher_id`) REFERENCES `teachers` (`teacher_id`) ON DELETE CASCADE ON UPDATE CASCADE")
    lines.append(") ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;\n")

    lines.append("-- ----------------------------------------------------------------------------")
    lines.append("-- 5. SUBSTITUTIONS TABLE")
    lines.append("-- Stores confirmed automatic substitution arrangements per elective group")
    lines.append("-- ----------------------------------------------------------------------------")
    lines.append("CREATE TABLE `substitutions` (")
    lines.append("  `sub_id` INT AUTO_INCREMENT NOT NULL,")
    lines.append("  `sub_date` DATE NOT NULL,")
    lines.append("  `period` INT NOT NULL,")
    lines.append("  `class_name` VARCHAR(10) NOT NULL,")
    lines.append("  `division` VARCHAR(5) NOT NULL,")
    lines.append("  `subject` VARCHAR(50) NOT NULL,")
    lines.append("  `absent_teacher_id` VARCHAR(20) NOT NULL,")
    lines.append("  `substitute_teacher_id` VARCHAR(20) NOT NULL,")
    lines.append("  `status` VARCHAR(20) DEFAULT 'CONFIRMED',")
    lines.append("  `assigned_by` VARCHAR(50) DEFAULT 'ADMIN',")
    lines.append("  `reason_assigned` VARCHAR(255) DEFAULT NULL,")
    lines.append("  `teacher_confirmed` TINYINT(1) DEFAULT 0,")
    lines.append("  `teacher_confirmed_at` VARCHAR(30) DEFAULT NULL,")
    lines.append("  `created_at` TIMESTAMP DEFAULT CURRENT_TIMESTAMP,")
    lines.append("  PRIMARY KEY (`sub_id`),")
    lines.append("  UNIQUE KEY `unique_sub_subject_slot` (`class_name`, `division`, `sub_date`, `period`, `absent_teacher_id`),")
    lines.append("  CONSTRAINT `fk_sub_absent_teacher` FOREIGN KEY (`absent_teacher_id`) REFERENCES `teachers` (`teacher_id`) ON DELETE CASCADE,")
    lines.append("  CONSTRAINT `fk_sub_substitute_teacher` FOREIGN KEY (`substitute_teacher_id`) REFERENCES `teachers` (`teacher_id`) ON DELETE CASCADE")
    lines.append(") ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;\n")

    lines.append("-- ----------------------------------------------------------------------------")
    lines.append("-- 6. TEACHER PRIORITY CLASS TABLE")
    lines.append("-- Stores the single priority class chosen by each teacher for substitution")
    lines.append("-- ----------------------------------------------------------------------------")
    lines.append("CREATE TABLE `teacher_priority_class` (")
    lines.append("  `teacher_id` VARCHAR(20) NOT NULL,")
    lines.append("  `class_name` VARCHAR(10) NOT NULL,")
    lines.append("  `division` VARCHAR(5) NOT NULL,")
    lines.append("  `updated_at` TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,")
    lines.append("  PRIMARY KEY (`teacher_id`),")
    lines.append("  CONSTRAINT `fk_priority_teachers` FOREIGN KEY (`teacher_id`) REFERENCES `teachers` (`teacher_id`) ON DELETE CASCADE")
    lines.append(") ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;\n")

    lines.append("-- ============================================================================")
    lines.append("-- FULL DATA INSERTS")
    lines.append("-- ============================================================================\n")

    # Teachers
    lines.append(f"-- Insert Teachers ({len(teachers)} Teachers)")
    lines.append("INSERT INTO `teachers` (`teacher_id`, `name`, `username`, `password`, `subject`, `department`, `phone`, `status`) VALUES")
    teacher_rows = []
    for t in teachers:
        row = f"({escape_sql(t['teacher_id'])}, {escape_sql(t['name'])}, {escape_sql(t['username'])}, {escape_sql(t['password'])}, {escape_sql(t['subject'])}, {escape_sql(t['department'])}, {escape_sql(t['phone'])}, {escape_sql(t['status'])})"
        teacher_rows.append(row)
    lines.append(",\n".join(teacher_rows) + ";\n")

    # Users
    lines.append(f"-- Insert Users ({len(users)} Accounts)")
    lines.append("INSERT INTO `users` (`user_id`, `username`, `password`, `role`, `teacher_id`) VALUES")
    user_rows = []
    for u in users:
        row = f"({u['user_id']}, {escape_sql(u['username'])}, {escape_sql(u['password'])}, {escape_sql(u['role'])}, {escape_sql(u['teacher_id'])})"
        user_rows.append(row)
    lines.append(",\n".join(user_rows) + ";\n")

    # Timetable
    lines.append(f"-- Insert Timetable Slots ({len(timetable_entries)} Slots)")
    lines.append("INSERT INTO `timetable` (`timetable_id`, `teacher_id`, `day`, `period`, `class_name`, `division`, `subject`, `room_no`) VALUES")
    tt_rows = []
    for tt in timetable_entries:
        row = f"({tt['timetable_id']}, {escape_sql(tt['teacher_id'])}, {escape_sql(tt['day'])}, {tt['period']}, {escape_sql(tt['class_name'])}, {escape_sql(tt['division'])}, {escape_sql(tt['subject'])}, {escape_sql(tt['room_no'])})"
        tt_rows.append(row)
    lines.append(",\n".join(tt_rows) + ";\n")

    if priority_classes:
        lines.append(f"-- Insert Teacher Priority Classes ({len(priority_classes)} Entries)")
        lines.append("INSERT INTO `teacher_priority_class` (`teacher_id`, `class_name`, `division`) VALUES")
        pc_rows = []
        for pc in priority_classes:
            row = f"({escape_sql(pc['teacher_id'])}, {escape_sql(pc['class_name'])}, {escape_sql(pc['division'])})"
            pc_rows.append(row)
        lines.append(",\n".join(pc_rows) + ";\n")

    lines.append("COMMIT;\n")

    content = "\n".join(lines)
    with open(output_file, "w", encoding="utf-8") as f:
        f.write(content)

    print(f"✔ Exported {len(teachers)} teachers, {len(users)} users, and {len(timetable_entries)} timetable slots to '{output_file}'.")

if __name__ == "__main__":
    export_database_to_sql("schema.sql")
