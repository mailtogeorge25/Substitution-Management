import unittest
import os
import datetime
import tkinter as tk
import config
import database
import timetable
import leave
import substitution
import reports

class TestSubstitutionSystem(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        # Ensure database is initialized
        success, msg = database.init_database()
        assert success, f"DB init failed: {msg}"
        database.seed_sample_data(force_timetable=False)

    def setUp(self):
        # We will use a dedicated test date far in future
        self.test_date = "2029-10-15" # Monday
        # Clean any existing test records on this date
        database.execute_query("DELETE FROM substitutions WHERE sub_date = %s", (self.test_date,))
        database.execute_query("DELETE FROM leave_records WHERE leave_date = %s", (self.test_date,))
        database.execute_query("DELETE FROM teacher_priority_class WHERE teacher_id IN ('T001', 'T002')")

    def tearDown(self):
        # Clean test records
        database.execute_query("DELETE FROM substitutions WHERE sub_date = %s", (self.test_date,))
        database.execute_query("DELETE FROM leave_records WHERE leave_date = %s", (self.test_date,))
        database.execute_query("DELETE FROM teacher_priority_class WHERE teacher_id IN ('T001', 'T002')")

    def test_database_connection(self):
        conn = database.get_connection()
        self.assertIsNotNone(conn)
        self.assertTrue(conn.is_connected())
        conn.close()

    def test_teachers_and_timetable_loaded(self):
        teachers = database.fetch_all("SELECT * FROM teachers;")
        self.assertGreaterEqual(len(teachers), 15)

        tt = timetable.get_all_timetables()
        self.assertGreater(len(tt), 0)

    def test_free_teachers_query(self):
        # Monday Period 1
        free = timetable.get_free_teachers("Monday", 1)
        self.assertIsInstance(free, list)
        self.assertGreater(len(free), 0)
        # Check that none of the free teachers has a class in Monday Period 1
        for t in free:
            busy = database.fetch_one(
                "SELECT * FROM timetable WHERE teacher_id = %s AND day = 'Monday' AND period = 1",
                (t["teacher_id"],)
            )
            self.assertIsNone(busy, f"Teacher {t['name']} was marked free but has a class!")

    def test_leave_management(self):
        # T001 (Mrs. Anu) takes leave on test_date
        success, msg, affected = leave.mark_teacher_leave("T001", self.test_date, "Medical Leave", "Fever")
        self.assertTrue(success)
        self.assertTrue(leave.is_teacher_on_leave("T001", self.test_date))

        # Check duplicate leave prevention
        dup_success, dup_msg, _ = leave.mark_teacher_leave("T001", self.test_date)
        self.assertFalse(dup_success)

        # Check affected periods
        self.assertIsInstance(affected, list)

        # Cancel leave
        leave_rec = database.fetch_one("SELECT leave_id FROM leave_records WHERE teacher_id = 'T001' AND leave_date = %s", (self.test_date,))
        self.assertIsNotNone(leave_rec)
        can_success, can_msg = leave.cancel_leave(leave_rec["leave_id"])
        self.assertTrue(can_success)
        self.assertFalse(leave.is_teacher_on_leave("T001", self.test_date))

    def test_substitution_candidate_ranking(self):
        # Mark T001 on leave on test_date
        leave.mark_teacher_leave("T001", self.test_date, "Casual Leave", "Personal")
        
        # Test candidate ranking for Monday Period 1 (Class 10-A, Maths)
        candidates = substitution.get_substitute_candidates(
            absent_teacher_id="T001",
            sub_date_str=self.test_date,
            period=1,
            class_name="10",
            division="A",
            subject="Maths"
        )
        self.assertIsInstance(candidates, list)
        self.assertGreater(len(candidates), 0)

        # Confirm scores are in descending order
        scores = [c["score"] for c in candidates]
        self.assertEqual(scores, sorted(scores, reverse=True))

        # Absent teacher must NEVER be in candidates
        for c in candidates:
            self.assertNotEqual(c["teacher_id"], "T001")

    def test_substitution_confirmation_and_conflict_prevention(self):
        # Mark T001 on leave
        leave.mark_teacher_leave("T001", self.test_date, "Casual Leave")
        candidates = substitution.get_substitute_candidates("T001", self.test_date, 1, "10", "A", "Maths")
        self.assertTrue(len(candidates) > 0)
        chosen_sub = candidates[0]["teacher_id"]

        # Confirm substitution
        success, msg = substitution.confirm_substitution(
            sub_date_str=self.test_date,
            period=1,
            class_name="10",
            division="A",
            subject="Maths",
            absent_teacher_id="T001",
            substitute_teacher_id=chosen_sub,
            reason_assigned="Test run"
        )
        self.assertTrue(success, f"Failed to confirm sub: {msg}")

        # Verification 1: Conflict check for already assigned teacher in same period
        has_conflict, cmsg = substitution.check_substitution_conflict(chosen_sub, self.test_date, 1)
        self.assertTrue(has_conflict)
        self.assertIn("already assigned", cmsg)

        # Verification 2: An absent teacher cannot be assigned substitution
        has_conflict, cmsg = substitution.check_substitution_conflict("T001", self.test_date, 1)
        self.assertTrue(has_conflict)
        self.assertIn("marked absent", cmsg)

        # Verification 3: RULE ENFORCEMENT - Once a class is substituted it cannot be substituted again!
        sub_again_success, sub_again_msg = substitution.confirm_substitution(
            sub_date_str=self.test_date,
            period=1,
            class_name="10",
            division="A",
            subject="Maths",
            absent_teacher_id="T001",
            substitute_teacher_id=chosen_sub,
            reason_assigned="Duplicate attempt"
        )
        self.assertFalse(sub_again_success)
        self.assertIn("already substituted", sub_again_msg)
        self.assertIn("Once a class is substituted, it cannot be substituted again", sub_again_msg)

    def test_auto_assign_engine(self):
        # Mark T001 on leave
        leave.mark_teacher_leave("T001", self.test_date, "Casual Leave")

        # Run 1-Click Auto Assign first time
        assigned, skipped, unassigned, details = substitution.auto_assign_all_substitutions_for_date(self.test_date)
        self.assertGreater(assigned, 0)
        self.assertEqual(unassigned, 0)

        # Check records in DB
        subs = substitution.get_substitutions_by_date(self.test_date)
        self.assertEqual(len(subs), assigned)

        # Run 1-Click Auto Assign a second time: All slots must be SKIPPED because once substituted, cannot be substituted again
        assigned2, skipped2, unassigned2, details2 = substitution.auto_assign_all_substitutions_for_date(self.test_date)
        self.assertEqual(assigned2, 0)
        self.assertEqual(skipped2, assigned)
        self.assertEqual(len(substitution.get_substitutions_by_date(self.test_date)), assigned)

    def test_reports_generation(self):
        # Mark leave and auto assign
        leave.mark_teacher_leave("T001", self.test_date, "Casual Leave")
        substitution.auto_assign_all_substitutions_for_date(self.test_date)

        # Generate text report
        txt_report = reports.generate_daily_substitution_report_text(self.test_date)
        self.assertIn("DAILY SUBSTITUTION REPORT", txt_report)
        self.assertIn(self.test_date, txt_report)

        # Export text report
        txt_path = f"report_test_{self.test_date}.txt"
        success, msg = reports.export_substitution_report_txt(self.test_date, txt_path)
        self.assertTrue(success)
        self.assertTrue(os.path.exists(txt_path))
        os.remove(txt_path)

        # Export CSV report
        csv_path = f"report_test_{self.test_date}.csv"
        success, msg = reports.export_substitution_report_csv(self.test_date, csv_path)
        self.assertTrue(success)
        self.assertTrue(os.path.exists(csv_path))
        os.remove(csv_path)

    def test_get_classes_taught_by_teacher(self):
        # T001 (Ms. Aagi) teaches Social Science in multiple classes including 6-A
        classes = substitution.get_classes_taught_by_teacher("T001")
        self.assertIsInstance(classes, list)
        self.assertGreater(len(classes), 0)
        self.assertTrue(any(c["class_name"] == "6" and c["division"] == "A" for c in classes))

    def test_set_and_get_teacher_priority_class(self):
        # Teacher T001 selects Class 6-A as priority class
        success, msg = substitution.set_teacher_priority_class("T001", "6", "A")
        self.assertTrue(success)

        # Retrieve priority class
        pri = substitution.get_teacher_priority_class("T001")
        self.assertIsNotNone(pri)
        self.assertEqual(pri["teacher_id"], "T001")
        self.assertEqual(pri["class_name"], "6")
        self.assertEqual(pri["division"], "A")

    def test_candidate_scoring_prioritizes_teacher_who_chose_class(self):
        # T001 designates Class 5-A as priority class (T001 is free in Period 1 on Monday)
        substitution.set_teacher_priority_class("T001", "5", "A")

        # Class 5-A is free in Period 1 because T005 (Malayalam) is absent
        candidates = substitution.get_substitute_candidates("T005", self.test_date, 1, "5", "A", "Malayalam")
        self.assertGreater(len(candidates), 0)

        # T001 must be candidate #1 with Priority Choice badge and priority request flag
        cand_t001 = next((c for c in candidates if c["teacher_id"] == "T001"), None)
        self.assertIsNotNone(cand_t001)
        self.assertTrue(cand_t001["is_priority_request"])
        self.assertEqual(cand_t001["priority"], "⭐ Priority Choice")
        self.assertIn("Priority Class Request", cand_t001["reason"])
        self.assertEqual(candidates[0]["teacher_id"], "T001")

    def test_auto_assign_picks_teacher_who_prioritized_free_class(self):
        # T001 designates Class 5-A as priority class
        substitution.set_teacher_priority_class("T001", "5", "A")

        # T005 (who teaches Class 5-A in Period 1) takes leave
        leave.mark_teacher_leave("T005", self.test_date, "Casual Leave")

        # Run 1-Click Auto Assign
        assigned, skipped, unassigned, details = substitution.auto_assign_all_substitutions_for_date(self.test_date)
        self.assertGreater(assigned, 0)

        # Verify Class 5-A Period 1 is assigned to T001
        subs = substitution.get_substitutions_by_date(self.test_date)
        sub_5a_p1 = next((s for s in subs if s["class_name"] == "5" and s["division"] == "A" and s["period"] == 1), None)
        self.assertIsNotNone(sub_5a_p1)
        self.assertEqual(sub_5a_p1["substitute_teacher_id"], "T001")
        self.assertIn("PRIORITY REQUEST", sub_5a_p1["reason_assigned"])

    def test_affected_periods_identifies_priority_class_requesters(self):
        # T001 designates Class 5-A as priority class
        substitution.set_teacher_priority_class("T001", "5", "A")

        # T005 takes leave
        affected = leave.get_affected_periods("T005", self.test_date)
        p1_slot = next((s for s in affected if s["period"] == 1 and s["class_name"] == "5" and s["division"] == "A"), None)
        self.assertIsNotNone(p1_slot)
        self.assertTrue(p1_slot["has_priority_request"])
        self.assertIn("T001", p1_slot["priority_requester_ids"])

    def test_clear_teacher_priority_class(self):
        # Set then clear
        substitution.set_teacher_priority_class("T001", "6", "A")
        clr_success, clr_msg = substitution.clear_teacher_priority_class("T001")
        self.assertTrue(clr_success)

        # Verify it's gone
        pri = substitution.get_teacher_priority_class("T001")
        self.assertIsNone(pri)

    def test_undo_leave_cleans_up_substitutions(self):
        # Mark T007 on leave
        leave.mark_teacher_leave("T007", self.test_date, "Sick Leave")
        self.assertTrue(leave.is_teacher_on_leave("T007", self.test_date))

        # Auto-assign substitutions for T007's absence
        assigned, _, _, _ = substitution.auto_assign_all_substitutions_for_date(self.test_date)
        self.assertGreater(assigned, 0)

        # Confirm substitutions exist
        assoc_subs = leave.get_associated_substitutions("T007", self.test_date)
        self.assertGreater(len(assoc_subs), 0)

        # Retrieve leave record and cancel/undo with substitution cleanup
        leave_rec = database.fetch_one("SELECT leave_id FROM leave_records WHERE teacher_id = 'T007' AND leave_date = %s", (self.test_date,))
        self.assertIsNotNone(leave_rec)

        can_ok, can_msg = leave.cancel_leave(leave_rec["leave_id"], cancel_associated_substitutions=True)
        self.assertTrue(can_ok)
        self.assertIn("revoked", can_msg.lower())

        # Verify teacher is no longer on leave
        self.assertFalse(leave.is_teacher_on_leave("T007", self.test_date))

        # Verify all substitutions for T007 on test date were cleanly removed
        remaining_subs = leave.get_associated_substitutions("T007", self.test_date)
        self.assertEqual(len(remaining_subs), 0)

    def test_get_leave_by_id(self):
        leave.mark_teacher_leave("T003", self.test_date, "Casual Leave", "Dentist appointment")
        leave_rec = database.fetch_one("SELECT leave_id FROM leave_records WHERE teacher_id = 'T003' AND leave_date = %s", (self.test_date,))
        self.assertIsNotNone(leave_rec)

        info = leave.get_leave_by_id(leave_rec["leave_id"])
        self.assertIsNotNone(info)
        self.assertEqual(info["teacher_id"], "T003")
        t_row = database.fetch_one("SELECT name FROM teachers WHERE teacher_id = 'T003'")
        self.assertEqual(info["teacher_name"], t_row["name"])
        self.assertEqual(info["leave_type"], "Casual Leave")

        # Cleanup
        leave.cancel_leave(leave_rec["leave_id"])

    def test_datepicker_entry_component(self):
        root = tk.Tk()
        root.withdraw()
        try:
            dp = config.DatePickerEntry(root, font=config.FONT_BODY)
            dp.set_date("2026-09-30")
            self.assertEqual(dp.get(), "2026-09-30")

            # Test insertion and deletion
            dp.delete(0, tk.END)
            dp.insert(0, "2026-10-15")
            self.assertEqual(dp.get(), "2026-10-15")
        finally:
            root.destroy()

    def test_delete_all_timetable_entries(self):
        # Insert test slots for a temporary teacher
        database.execute_query(
            "INSERT INTO teachers (teacher_id, name, username, password, subject) VALUES (%s, %s, %s, %s, %s) ON DUPLICATE KEY UPDATE name=name",
            ("TEST_T99", "Test Teacher 99", "test99", "pass", "Testing")
        )
        timetable.add_timetable_entry("TEST_T99", "Saturday", 1, "9", "C", "Testing", "Room 99")
        timetable.add_timetable_entry("TEST_T99", "Saturday", 2, "9", "C", "Testing", "Room 99")

        # Verify slots exist
        slots = timetable.get_teacher_timetable("TEST_T99")
        self.assertEqual(len(slots), 2)

        # Delete all slots for this teacher
        success, msg, count = timetable.delete_all_timetable_entries(teacher_id="TEST_T99")
        self.assertTrue(success)
        self.assertEqual(count, 2)

        # Verify slots are gone
        remaining = timetable.get_teacher_timetable("TEST_T99")
        self.assertEqual(len(remaining), 0)

        # Cleanup teacher
        database.execute_query("DELETE FROM teachers WHERE teacher_id = 'TEST_T99'")

    def test_subjects_list_includes_required_subjects(self):
        required = ["GK", "VE", "Art", "Malayalam", "Hindi", "Business", "Business Studies"]
        for subj in required:
            self.assertIn(subj, config.SUBJECTS)

    def test_teacher_add_update_without_department_or_phone(self):
        # Verify adding teacher without department or phone succeeds
        tid = "TEST_NO_DEPT"
        database.execute_query("DELETE FROM users WHERE teacher_id = %s", (tid,))
        database.execute_query("DELETE FROM teachers WHERE teacher_id = %s", (tid,))

        sql_add = "INSERT INTO teachers (teacher_id, name, username, password, subject, status) VALUES (%s, %s, %s, %s, %s, 'ACTIVE')"
        success, err = database.execute_query(sql_add, (tid, "No Dept Teacher", "nodept_user", "pass123", "Malayalam"))
        self.assertTrue(success, f"Failed to insert teacher without department/phone: {err}")

        # Check fetched teacher record
        teacher = database.fetch_one("SELECT * FROM teachers WHERE teacher_id = %s", (tid,))
        self.assertIsNotNone(teacher)
        self.assertEqual(teacher["name"], "No Dept Teacher")
        self.assertEqual(teacher["subject"], "Malayalam")

        # Test updating teacher without department or phone
        sql_up = "UPDATE teachers SET name=%s, username=%s, password=%s, subject=%s WHERE teacher_id=%s"
        success, err = database.execute_query(sql_up, ("Updated Teacher Name", "nodept_user", "newpass", "Hindi", tid))
        self.assertTrue(success, f"Failed to update teacher: {err}")

        updated = database.fetch_one("SELECT * FROM teachers WHERE teacher_id = %s", (tid,))
        self.assertEqual(updated["name"], "Updated Teacher Name")
        self.assertEqual(updated["subject"], "Hindi")

        # Cleanup
        database.execute_query("DELETE FROM teachers WHERE teacher_id = %s", (tid,))
    def test_maths_subject_in_dropdown_and_timetable(self):
        # 1. Verify Maths is present and Mathematics is removed from dropdown
        self.assertIn("Maths", config.SUBJECTS)
        self.assertNotIn("Mathematics", config.SUBJECTS)

        # 2. Timetable query for Maths returns math teachers
        math_teachers = timetable.get_teachers_by_subject("Maths")
        self.assertGreater(len(math_teachers), 0)

        # 3. Candidate scoring in substitution for Maths (Rule 2: Same Subject)
        cands = substitution.get_substitute_candidates("T001", self.test_date, 1, "9", "A", "Maths")
        math_cand = next((c for c in cands if c["subject"].lower() == "maths"), None)
        if math_cand:
            self.assertIn("Teaches", math_cand["reason"])

    def test_divisions_include_sci_and_com(self):
        # 1. Verify SCI and COM are present in config.DIVISIONS
        self.assertIn("SCI", config.DIVISIONS)
        self.assertIn("COM", config.DIVISIONS)
        self.assertIn("A", config.DIVISIONS)

        # 2. Verify adding and querying timetable slot with SCI division
        database.execute_query(
            "DELETE FROM timetable WHERE teacher_id = %s AND day = 'Saturday' AND period = 9",
            ("T001",)
        )
        success, msg = timetable.add_timetable_entry("T001", "Saturday", 9, "11", "SCI", "Maths", "Room 301")
        self.assertTrue(success, f"Failed to add 11-SCI slot: {msg}")

        # Query class timetable for 11-SCI
        slots = timetable.get_class_timetable("11", "SCI", "Saturday")
        self.assertEqual(len(slots), 1)
        self.assertEqual(slots[0]["division"], "SCI")
        self.assertEqual(slots[0]["class_name"], "11")

        # Cleanup
        database.execute_query(
            "DELETE FROM timetable WHERE teacher_id = %s AND day = 'Saturday' AND period = 9",
            ("T001",)
        )

    def test_parallel_elective_slots_scheduling(self):
        """
        Verify that Classes 11 & 12 can schedule concurrent elective slots
        (e.g., Physics and Computer in the same period) with distinct teachers and rooms.
        """
        # Cleanup any potential leftover slots
        database.execute_query(
            "DELETE FROM timetable WHERE class_name = '11' AND division = 'SCI' AND day = 'Monday' AND period = 8"
        )

        # 1. Schedule Teacher A (T007 - Physics) in Room 201
        ok1, msg1 = timetable.add_timetable_entry("T007", "Monday", 8, "11", "SCI", "Physics", "Room 201")
        self.assertTrue(ok1, f"Failed to add elective slot 1 (Physics): {msg1}")

        # 2. Schedule Teacher B (T009 - Computer) in Room 202 (same class, division, day, period)
        ok2, msg2 = timetable.add_timetable_entry("T009", "Monday", 8, "11", "SCI", "Computer", "Room 202")
        self.assertTrue(ok2, f"Failed to add elective slot 2 (Computer): {msg2}")

        # 3. Query class timetable for 11-SCI Monday: Both elective slots must be present
        class_slots = timetable.get_class_timetable("11", "SCI", "Monday")
        p8_slots = [s for s in class_slots if s["period"] == 8]
        self.assertEqual(len(p8_slots), 2)
        subjects = {s["subject"] for s in p8_slots}
        self.assertEqual(subjects, {"Physics", "Computer"})

        # 4. Duplicate subject check: Adding another Physics class for 11-SCI in Period 8 must be blocked
        dup_ok, dup_msg = timetable.add_timetable_entry("T031", "Monday", 8, "11", "SCI", "Physics", "Room 203")
        self.assertFalse(dup_ok)
        self.assertIn("already has Physics scheduled", dup_msg)

        # 5. Room collision check: Adding another class in Room 201 during Period 8 must be blocked
        room_ok, room_msg = timetable.add_timetable_entry("T010", "Monday", 8, "11", "SCI", "Accountancy", "Room 201")
        self.assertFalse(room_ok)
        self.assertIn("Room conflict", room_msg)

        # 6. Teacher busy check: Teacher T007 cannot be scheduled elsewhere in Period 8
        t_ok, t_msg = timetable.add_timetable_entry("T007", "Monday", 8, "12", "SCI", "Physics", "Room 305")
        self.assertFalse(t_ok)
        self.assertIn("already has a class", t_msg)

        # Cleanup
        database.execute_query(
            "DELETE FROM timetable WHERE class_name = '11' AND division = 'SCI' AND day = 'Monday' AND period = 8"
        )

    def test_parallel_elective_substitution_independence(self):
        """
        Verify that parallel elective slots track substitutions independently:
        If the Physics teacher takes leave, only the Physics elective slot is substituted.
        The parallel Computer teacher is busy teaching their own group and is not a candidate.
        If both teachers take leave, each elective group gets its own substitute independently.
        """
        # Cleanup
        database.execute_query(
            "DELETE FROM timetable WHERE class_name = '11' AND division = 'SCI' AND day = 'Monday' AND period = 8"
        )
        database.execute_query("DELETE FROM substitutions WHERE sub_date = %s", (self.test_date,))
        database.execute_query("DELETE FROM leave_records WHERE leave_date = %s", (self.test_date,))

        # Schedule parallel electives for 11-SCI Monday Period 8
        timetable.add_timetable_entry("T007", "Monday", 8, "11", "SCI", "Physics", "Room 201")
        timetable.add_timetable_entry("T009", "Monday", 8, "11", "SCI", "Computer", "Room 202")

        # Teacher A (T007 - Physics) takes leave on Monday test_date
        leave.mark_teacher_leave("T007", self.test_date, "Casual Leave", "Leave reason")
        affected_t007 = leave.get_affected_periods("T007", self.test_date)
        p8_affected = [s for s in affected_t007 if s["period"] == 8 and s["class_name"] == "11" and s["division"] == "SCI"]
        self.assertEqual(len(p8_affected), 1)
        self.assertEqual(p8_affected[0]["subject"], "Physics")

        # Candidates for T007: T009 is busy teaching Computer in Period 8, so T009 must NOT be a candidate
        cands_t007 = substitution.get_substitute_candidates("T007", self.test_date, 8, "11", "SCI", "Physics")
        cand_t009 = next((c for c in cands_t007 if c["teacher_id"] == "T009"), None)
        self.assertIsNone(cand_t009, "Teacher T009 is teaching Computer and must NOT be eligible as substitute!")

        # Confirm substitution for T007 (Physics)
        sub_teacher_1 = cands_t007[0]["teacher_id"]
        sub1_ok, sub1_msg = substitution.confirm_substitution(
            sub_date_str=self.test_date,
            period=8,
            class_name="11",
            division="SCI",
            subject="Physics",
            absent_teacher_id="T007",
            substitute_teacher_id=sub_teacher_1,
            reason_assigned="Elective Physics sub"
        )
        self.assertTrue(sub1_ok, f"Failed to confirm Physics substitution: {sub1_msg}")

        # T007's slot is substituted, but T009's slot is still active / un-substituted
        sub_t007 = substitution.is_class_slot_substituted(self.test_date, 8, "11", "SCI", absent_teacher_id="T007")
        self.assertIsNotNone(sub_t007)
        self.assertEqual(sub_t007["subject"], "Physics")

        sub_t009_check = substitution.is_class_slot_substituted(self.test_date, 8, "11", "SCI", absent_teacher_id="T009")
        self.assertIsNone(sub_t009_check)

        # Now Teacher B (T009 - Computer) also takes leave on test_date
        leave.mark_teacher_leave("T009", self.test_date, "Medical Leave", "Sick")
        cands_t009 = substitution.get_substitute_candidates("T009", self.test_date, 8, "11", "SCI", "Computer")
        # sub_teacher_1 is already substituted in Period 8, so cannot substitute T009
        cand_sub1 = next((c for c in cands_t009 if c["teacher_id"] == sub_teacher_1), None)
        self.assertIsNone(cand_sub1, "Substitute 1 is already assigned in Period 8 and must NOT be available!")

        # Confirm substitution for T009 (Computer)
        sub_teacher_2 = cands_t009[0]["teacher_id"]
        sub2_ok, sub2_msg = substitution.confirm_substitution(
            sub_date_str=self.test_date,
            period=8,
            class_name="11",
            division="SCI",
            subject="Computer",
            absent_teacher_id="T009",
            substitute_teacher_id=sub_teacher_2,
            reason_assigned="Elective Computer sub"
        )
        self.assertTrue(sub2_ok, f"Failed to confirm Computer substitution: {sub2_msg}")

        # Both substitutions exist simultaneously in the database for 11-SCI Period 8
        all_subs = substitution.get_substitutions_by_date(self.test_date)
        p8_subs = [s for s in all_subs if s["class_name"] == "11" and s["division"] == "SCI" and s["period"] == 8]
        self.assertEqual(len(p8_subs), 2)
        sub_subjects = {s["subject"] for s in p8_subs}
        self.assertEqual(sub_subjects, {"Physics", "Computer"})

        # Duplicate substitution prevention for the same absent teacher
        dup_sub_ok, dup_sub_msg = substitution.confirm_substitution(
            sub_date_str=self.test_date,
            period=8,
            class_name="11",
            division="SCI",
            subject="Physics",
            absent_teacher_id="T007",
            substitute_teacher_id=sub_teacher_2,
            reason_assigned="Duplicate sub attempt"
        )
        self.assertFalse(dup_sub_ok)
        self.assertIn("already substituted", dup_sub_msg)

        # Cleanup
        database.execute_query(
            "DELETE FROM timetable WHERE class_name = '11' AND division = 'SCI' AND day = 'Monday' AND period = 8"
        )
        database.execute_query("DELETE FROM substitutions WHERE sub_date = %s", (self.test_date,))
        database.execute_query("DELETE FROM leave_records WHERE leave_date = %s", (self.test_date,))

if __name__ == "__main__":
    unittest.main()
