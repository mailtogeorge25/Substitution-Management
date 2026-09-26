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

-- Insert 46 Teachers
INSERT INTO `teachers` (`teacher_id`, `name`, `username`, `password`, `subject`, `status`) VALUES
('T001', 'Ms. Aagi', 'Aagi', 'Aagi@123', 'Social Science', 'ACTIVE'),
('T002', 'Ms. Aiswarya', 'Aiswarya', 'Aiswarya@123', 'Social Science', 'ACTIVE'),
('T003', 'Ms. Aleena Paul', 'Aleena Paul', 'Aleena@123', 'Mathematics', 'ACTIVE'),
('T004', 'Ms. Aneena Rose', 'Aneena Rose', 'Aneena@123', 'English', 'ACTIVE'),
('T005', 'Ms. Anjana', 'Anjana', 'Anjana@123', 'Malayalam', 'ACTIVE'),
('T006', 'Sr. Anu', 'Anu', 'Anu@123', 'English', 'ACTIVE'),
('T007', 'Ms. Deepa', 'Deepa', 'Deepa@123', 'Physics', 'ACTIVE'),
('T008', 'Ms. Fousiya', 'Fousiya', 'Fousiya@123', 'English', 'ACTIVE'),
('T009', 'Ms. Frincy', 'Frincy', 'Frincy@123', 'Computer', 'ACTIVE'),
('T010', 'Ms. Geetha', 'Geetha', 'Geetha@123', 'Accountancy', 'ACTIVE'),
('T011', 'Ms. Gigy', 'Gigy', 'Gigy@123', 'Computer', 'ACTIVE'),
('T012', 'Fr. Gladrin', 'Gladrin', 'Gladrin@123', 'Science', 'ACTIVE'),
('T013', 'Mr. Jain Jose K', 'Jain Jose K', 'Jain@123', 'Biology', 'ACTIVE'),
('T014', 'Ms. Jainy', 'Jainy', 'Jainy@123', 'Social Science', 'ACTIVE'),
('T015', 'Ms. Jaisy', 'Jaisy', 'Jaisy@123', 'Hindi', 'ACTIVE'),
('T016', 'Ms. Jayanthy', 'Jayanthy', 'Jayanthy@123', 'Hindi', 'ACTIVE'),
('T017', 'Ms. Jegy', 'Jegy', 'Jegy@123', 'Malayalam', 'ACTIVE'),
('T018', 'Ms. Jemcy', 'Jemcy', 'Jemcy@123', 'Biology', 'ACTIVE'),
('T019', 'Ms. Jenny', 'Jenny', 'Jenny@123', 'Malayalam', 'ACTIVE'),
('T020', 'Ms. Jilna', 'Jilna', 'Jilna@123', 'Science', 'ACTIVE'),
('T021', 'Ms. Jisha', 'Jisha', 'Jisha@123', 'Social Science', 'ACTIVE'),
('T022', 'Ms. Jishy', 'Jishy', 'Jishy@123', 'Chemistry', 'ACTIVE'),
('T023', 'Ms. Jolly', 'Jolly', 'Jolly@123', 'Hindi', 'ACTIVE'),
('T024', 'Ms. Jomol', 'Jomol', 'Jomol@123', 'Mathematics', 'ACTIVE'),
('T025', 'Ms. Lisha', 'Lisha', 'Lisha@123', 'Malayalam', 'ACTIVE'),
('T026', 'Ms. Meriline', 'Meriline', 'Meriline@123', 'IT', 'ACTIVE'),
('T027', 'Ms. Nima P', 'Nima P', 'Nima@123', 'English', 'ACTIVE'),
('T028', 'Ms. Nisha', 'Nisha', 'Nisha@123', 'Mathematics', 'ACTIVE'),
('T029', 'Ms. Nishitha', 'Nishitha', 'Nishitha@123', 'English', 'ACTIVE'),
('T030', 'Mr. Poius', 'Poius', 'Poius@123', 'Physical Education', 'ACTIVE'),
('T031', 'Mr. Polner', 'Polner', 'Polner@123', 'Physics', 'ACTIVE'),
('T032', 'Mr. Prajith VP', 'Prajith VP', 'Prajith@123', 'Art', 'ACTIVE'),
('T033', 'Ms. Reena', 'Reena', 'Reena@123', 'Social Science', 'ACTIVE'),
('T034', 'Ms. Remya', 'Remya', 'Remya@123', 'Malayalam', 'ACTIVE'),
('T035', 'Ms. Rinky', 'Rinky', 'Rinky@123', 'English', 'ACTIVE'),
('T036', 'Mr. Sajish', 'Sajish', 'Sajish@123', 'Mathematics', 'ACTIVE'),
('T037', 'Ms. Sandhya', 'Sandhya', 'Sandhya@123', 'Hindi', 'ACTIVE'),
('T038', 'Ms. Seena', 'Seena', 'Seena@123', 'Mathematics', 'ACTIVE'),
('T039', 'Ms. Shalu', 'Shalu', 'Shalu@123', 'IT', 'ACTIVE'),
('T040', 'Ms. Sheeja', 'Sheeja', 'Sheeja@123', 'Hindi', 'ACTIVE'),
('T041', 'Ms. Sheetal', 'Sheetal', 'Sheetal@123', 'Physical Education', 'ACTIVE'),
('T042', 'Ms. Sona', 'Sona', 'Sona@123', 'Accountancy', 'ACTIVE'),
('T043', 'Ms. Subha', 'Subha', 'Subha@123', 'Music', 'ACTIVE'),
('T044', 'Ms. Subini', 'Subini', 'Subini@123', 'English', 'ACTIVE'),
('T045', 'Ms. Tintu', 'Tintu', 'Tintu@123', 'Malayalam', 'ACTIVE'),
('T046', 'Ms. Vandhana', 'Vandhana', 'Vandhana@123', 'Library', 'ACTIVE');

-- Insert Corresponding Teacher Accounts into Users Table
INSERT INTO `users` (`username`, `password`, `role`, `teacher_id`) VALUES
('Aagi', 'Aagi@123', 'TEACHER', 'T001'),
('Aiswarya', 'Aiswarya@123', 'TEACHER', 'T002'),
('Aleena Paul', 'Aleena@123', 'TEACHER', 'T003'),
('Aneena Rose', 'Aneena@123', 'TEACHER', 'T004'),
('Anjana', 'Anjana@123', 'TEACHER', 'T005'),
('Anu', 'Anu@123', 'TEACHER', 'T006'),
('Deepa', 'Deepa@123', 'TEACHER', 'T007'),
('Fousiya', 'Fousiya@123', 'TEACHER', 'T008'),
('Frincy', 'Frincy@123', 'TEACHER', 'T009'),
('Geetha', 'Geetha@123', 'TEACHER', 'T010'),
('Gigy', 'Gigy@123', 'TEACHER', 'T011'),
('Gladrin', 'Gladrin@123', 'TEACHER', 'T012'),
('Jain Jose K', 'Jain@123', 'TEACHER', 'T013'),
('Jainy', 'Jainy@123', 'TEACHER', 'T014'),
('Jaisy', 'Jaisy@123', 'TEACHER', 'T015'),
('Jayanthy', 'Jayanthy@123', 'TEACHER', 'T016'),
('Jegy', 'Jegy@123', 'TEACHER', 'T017'),
('Jemcy', 'Jemcy@123', 'TEACHER', 'T018'),
('Jenny', 'Jenny@123', 'TEACHER', 'T019'),
('Jilna', 'Jilna@123', 'TEACHER', 'T020'),
('Jisha', 'Jisha@123', 'TEACHER', 'T021'),
('Jishy', 'Jishy@123', 'TEACHER', 'T022'),
('Jolly', 'Jolly@123', 'TEACHER', 'T023'),
('Jomol', 'Jomol@123', 'TEACHER', 'T024'),
('Lisha', 'Lisha@123', 'TEACHER', 'T025'),
('Meriline', 'Meriline@123', 'TEACHER', 'T026'),
('Nima P', 'Nima@123', 'TEACHER', 'T027'),
('Nisha', 'Nisha@123', 'TEACHER', 'T028'),
('Nishitha', 'Nishitha@123', 'TEACHER', 'T029'),
('Poius', 'Poius@123', 'TEACHER', 'T030'),
('Polner', 'Polner@123', 'TEACHER', 'T031'),
('Prajith VP', 'Prajith@123', 'TEACHER', 'T032'),
('Reena', 'Reena@123', 'TEACHER', 'T033'),
('Remya', 'Remya@123', 'TEACHER', 'T034'),
('Rinky', 'Rinky@123', 'TEACHER', 'T035'),
('Sajish', 'Sajish@123', 'TEACHER', 'T036'),
('Sandhya', 'Sandhya@123', 'TEACHER', 'T037'),
('Seena', 'Seena@123', 'TEACHER', 'T038'),
('Shalu', 'Shalu@123', 'TEACHER', 'T039'),
('Sheeja', 'Sheeja@123', 'TEACHER', 'T040'),
('Sheetal', 'Sheetal@123', 'TEACHER', 'T041'),
('Sona', 'Sona@123', 'TEACHER', 'T042'),
('Subha', 'Subha@123', 'TEACHER', 'T043'),
('Subini', 'Subini@123', 'TEACHER', 'T044'),
('Tintu', 'Tintu@123', 'TEACHER', 'T045'),
('Vandhana', 'Vandhana@123', 'TEACHER', 'T046');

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
