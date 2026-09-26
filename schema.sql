-- ============================================================================
-- CBSE CLASS 12 COMPUTER SCIENCE PROJECT
-- SCHOOL STAFF MANAGEMENT, TIMETABLE & SUBSTITUTION SYSTEM
-- MYSQL DATABASE SCHEMA & SAMPLE DATA SCRIPT
-- ============================================================================

CREATE DATABASE IF NOT EXISTS `school_management_db` DEFAULT CHARACTER SET utf8mb4;
USE `school_management_db`;

-- Drop existing tables in reverse foreign key order if recreating
DROP TABLE IF EXISTS `substitutions`;
DROP TABLE IF EXISTS `leave_records`;
DROP TABLE IF EXISTS `timetable`;
DROP TABLE IF EXISTS `users`;
DROP TABLE IF EXISTS `teachers`;

-- ----------------------------------------------------------------------------
-- 1. TEACHERS TABLE
-- Stores full teacher profiles, subject expertise, and department info
-- ----------------------------------------------------------------------------
CREATE TABLE `teachers` (
  `teacher_id` VARCHAR(20) NOT NULL,
  `name` VARCHAR(100) NOT NULL,
  `username` VARCHAR(50) NOT NULL,
  `password` VARCHAR(100) NOT NULL,
  `subject` VARCHAR(50) NOT NULL,
  `department` VARCHAR(50) DEFAULT NULL,
  `phone` VARCHAR(15) DEFAULT NULL,
  `status` VARCHAR(20) DEFAULT 'ACTIVE',
  PRIMARY KEY (`teacher_id`),
  UNIQUE KEY `unique_username` (`username`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- ----------------------------------------------------------------------------
-- 2. USERS TABLE
-- Handles authentication for Admin, Teachers, and HOD/Principal roles
-- ----------------------------------------------------------------------------
CREATE TABLE `users` (
  `user_id` INT AUTO_INCREMENT NOT NULL,
  `username` VARCHAR(50) NOT NULL,
  `password` VARCHAR(100) NOT NULL,
  `role` VARCHAR(20) NOT NULL,
  `teacher_id` VARCHAR(20) DEFAULT NULL,
  PRIMARY KEY (`user_id`),
  UNIQUE KEY `unique_user_auth` (`username`),
  KEY `fk_users_teachers` (`teacher_id`),
  CONSTRAINT `fk_users_teachers` FOREIGN KEY (`teacher_id`) REFERENCES `teachers` (`teacher_id`) ON DELETE SET NULL ON UPDATE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- ----------------------------------------------------------------------------
-- 3. TIMETABLE TABLE
-- Master physical paper timetable converted into MySQL records
-- ----------------------------------------------------------------------------
CREATE TABLE `timetable` (
  `timetable_id` INT AUTO_INCREMENT NOT NULL,
  `teacher_id` VARCHAR(20) NOT NULL,
  `day` VARCHAR(15) NOT NULL,
  `period` INT NOT NULL,
  `class_name` VARCHAR(10) NOT NULL,
  `division` VARCHAR(5) NOT NULL,
  `subject` VARCHAR(50) NOT NULL,
  `room_no` VARCHAR(20) DEFAULT 'Main Building',
  PRIMARY KEY (`timetable_id`),
  UNIQUE KEY `unique_teacher_slot` (`teacher_id`, `day`, `period`),
  UNIQUE KEY `unique_class_slot` (`class_name`, `division`, `day`, `period`),
  CONSTRAINT `fk_timetable_teachers` FOREIGN KEY (`teacher_id`) REFERENCES `teachers` (`teacher_id`) ON DELETE CASCADE ON UPDATE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- ----------------------------------------------------------------------------
-- 4. LEAVE RECORDS TABLE
-- Stores marked teacher leaves and absence records
-- ----------------------------------------------------------------------------
CREATE TABLE `leave_records` (
  `leave_id` INT AUTO_INCREMENT NOT NULL,
  `teacher_id` VARCHAR(20) NOT NULL,
  `leave_date` DATE NOT NULL,
  `leave_type` VARCHAR(50) NOT NULL,
  `reason` TEXT DEFAULT NULL,
  `status` VARCHAR(20) DEFAULT 'APPROVED',
  PRIMARY KEY (`leave_id`),
  UNIQUE KEY `unique_teacher_leave` (`teacher_id`, `leave_date`),
  CONSTRAINT `fk_leave_teachers` FOREIGN KEY (`teacher_id`) REFERENCES `teachers` (`teacher_id`) ON DELETE CASCADE ON UPDATE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- ----------------------------------------------------------------------------
-- 5. SUBSTITUTIONS TABLE
-- Stores confirmed automatic substitution arrangements
-- ----------------------------------------------------------------------------
CREATE TABLE `substitutions` (
  `sub_id` INT AUTO_INCREMENT NOT NULL,
  `sub_date` DATE NOT NULL,
  `period` INT NOT NULL,
  `class_name` VARCHAR(10) NOT NULL,
  `division` VARCHAR(5) NOT NULL,
  `subject` VARCHAR(50) NOT NULL,
  `absent_teacher_id` VARCHAR(20) NOT NULL,
  `substitute_teacher_id` VARCHAR(20) NOT NULL,
  `status` VARCHAR(20) DEFAULT 'CONFIRMED',
  `assigned_by` VARCHAR(50) DEFAULT 'ADMIN',
  `reason_assigned` VARCHAR(255) DEFAULT NULL,
  `created_at` TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (`sub_id`),
  UNIQUE KEY `unique_sub_slot` (`class_name`, `division`, `sub_date`, `period`),
  CONSTRAINT `fk_sub_absent_teacher` FOREIGN KEY (`absent_teacher_id`) REFERENCES `teachers` (`teacher_id`) ON DELETE CASCADE,
  CONSTRAINT `fk_sub_substitute_teacher` FOREIGN KEY (`substitute_teacher_id`) REFERENCES `teachers` (`teacher_id`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- ============================================================================
-- SAMPLE DATA INSERTION STATEMENTS
-- ============================================================================

-- Insert Admin & HOD System Users
INSERT INTO `users` (`username`, `password`, `role`, `teacher_id`) VALUES
('admin', 'admin123', 'ADMIN', NULL),
('hod', 'hod123', 'HOD', NULL);

-- Insert 15 Teachers
INSERT INTO `teachers` (`teacher_id`, `name`, `username`, `password`, `subject`, `department`, `phone`, `status`) VALUES
('T001', 'Mrs. Anu', 'anu', 'pass123', 'Mathematics', 'Science & Math', '9876543210', 'ACTIVE'),
('T002', 'Mr. Rahul', 'rahul', 'pass123', 'Physics', 'Science & Math', '9876543211', 'ACTIVE'),
('T003', 'Ms. Priya', 'priya', 'pass123', 'English', 'Languages', '9876543212', 'ACTIVE'),
('T004', 'Mr. Suresh', 'suresh', 'pass123', 'Mathematics', 'Science & Math', '9876543213', 'ACTIVE'),
('T005', 'Ms. Maria', 'maria', 'pass123', 'Chemistry', 'Science & Math', '9876543214', 'ACTIVE'),
('T006', 'Mr. John', 'john', 'pass123', 'Computer Science', 'Computer Dept', '9876543215', 'ACTIVE'),
('T007', 'Mrs. Deepa', 'deepa', 'pass123', 'Biology', 'Science & Math', '9876543216', 'ACTIVE'),
('T008', 'Mr. Rajesh', 'rajesh', 'pass123', 'Social Science', 'Social Studies', '9876543217', 'ACTIVE'),
('T009', 'Ms. Sunita', 'sunita', 'pass123', 'Hindi', 'Languages', '9876543218', 'ACTIVE'),
('T010', 'Mr. Vikram', 'vikram', 'pass123', 'Physical Education', 'Sports', '9876543219', 'ACTIVE'),
('T011', 'Mrs. Kavita', 'kavita', 'pass123', 'Mathematics', 'Science & Math', '9876543220', 'ACTIVE'),
('T012', 'Mr. Amit', 'amit', 'pass123', 'Physics', 'Science & Math', '9876543221', 'ACTIVE'),
('T013', 'Ms. Neha', 'neha', 'pass123', 'English', 'Languages', '9876543222', 'ACTIVE'),
('T014', 'Mr. Ramesh', 'ramesh', 'pass123', 'Science', 'Science & Math', '9876543223', 'ACTIVE'),
('T015', 'Mrs. Geeta', 'geeta', 'pass123', 'Environmental Studies', 'Social Studies', '9876543224', 'ACTIVE');

-- Insert Corresponding Teacher Accounts into Users Table
INSERT INTO `users` (`username`, `password`, `role`, `teacher_id`) VALUES
('anu', 'pass123', 'TEACHER', 'T001'),
('rahul', 'pass123', 'TEACHER', 'T002'),
('priya', 'pass123', 'TEACHER', 'T003'),
('suresh', 'pass123', 'TEACHER', 'T004'),
('maria', 'pass123', 'TEACHER', 'T005'),
('john', 'pass123', 'TEACHER', 'T006'),
('deepa', 'pass123', 'TEACHER', 'T007'),
('rajesh', 'pass123', 'TEACHER', 'T008'),
('sunita', 'pass123', 'TEACHER', 'T009'),
('vikram', 'pass123', 'TEACHER', 'T010'),
('kavita', 'pass123', 'TEACHER', 'T011'),
('amit', 'pass123', 'TEACHER', 'T012'),
('neha', 'pass123', 'TEACHER', 'T013'),
('ramesh', 'pass123', 'TEACHER', 'T014'),
('geeta', 'pass123', 'TEACHER', 'T015');

-- Insert Sample Timetable Records
INSERT INTO `timetable` (`teacher_id`, `day`, `period`, `class_name`, `division`, `subject`, `room_no`) VALUES
-- Mrs. Anu (T001 - Math)
('T001', 'Monday', 1, '8', 'A', 'Mathematics', 'Room 101'),
('T001', 'Monday', 2, '7', 'B', 'Mathematics', 'Room 102'),
('T001', 'Monday', 4, '9', 'A', 'Mathematics', 'Room 201'),
('T001', 'Monday', 5, '8', 'C', 'Mathematics', 'Room 103'),
('T001', 'Monday', 7, '10', 'A', 'Mathematics', 'Room 301'),

-- Mr. Rahul (T002 - Physics, also teaches Class 8A!)
('T002', 'Monday', 2, '8', 'A', 'Physics', 'Room 101'),
('T002', 'Monday', 3, '8', 'A', 'Physics', 'Room 101'),
('T002', 'Monday', 5, '7', 'A', 'Physics', 'Room 102'),
('T002', 'Monday', 6, '10', 'A', 'Physics', 'Lab 1'),

-- Ms. Priya (T003 - English, also teaches Class 8A!)
('T003', 'Monday', 1, '7', 'B', 'English', 'Room 102'),
('T003', 'Monday', 3, '9', 'A', 'English', 'Room 201'),
('T003', 'Monday', 4, '8', 'A', 'English', 'Room 101'),
('T003', 'Monday', 6, '8', 'B', 'English', 'Room 104'),

-- Mr. Suresh (T004 - Math)
('T004', 'Monday', 2, '9', 'B', 'Mathematics', 'Room 202'),
('T004', 'Monday', 3, '7', 'A', 'Mathematics', 'Room 105'),
('T004', 'Monday', 6, '6', 'A', 'Mathematics', 'Room 001'),

-- Ms. Maria (T005 - Chemistry)
('T005', 'Monday', 1, '9', 'A', 'Chemistry', 'Lab 2'),
('T005', 'Monday', 4, '10', 'A', 'Chemistry', 'Lab 2'),
('T005', 'Monday', 5, '9', 'B', 'Chemistry', 'Lab 2'),

-- Mr. John (T006 - CS)
('T006', 'Monday', 2, '10', 'A', 'Computer Science', 'CS Lab'),
('T006', 'Monday', 3, '10', 'B', 'Computer Science', 'CS Lab'),
('T006', 'Monday', 7, '8', 'A', 'Computer Science', 'CS Lab'),

-- Mr. Rajesh (T008 - Social Science)
('T008', 'Monday', 2, '8', 'C', 'Social Science', 'Room 103'),
('T008', 'Monday', 4, '7', 'B', 'Social Science', 'Room 102');

-- Commit Transaction
COMMIT;
