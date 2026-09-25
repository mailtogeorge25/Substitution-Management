import unittest
import os
import datetime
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

    def setUp(self):
        # We will use a dedicated test date far in future
        self.test_date = "2029-10-15" # Monday
        # Clean any existing test records on this date
        database.execute_query("DELETE FROM substitutions WHERE sub_date = %s", (self.test_date,))
        database.execute_query("DELETE FROM leave_records WHERE leave_date = %s", (self.test_date,))
        database.execute_query("DELETE FROM class_substitution_priorities WHERE teacher_id = 'T001' OR sub_date = %s", (self.test_date,))

    def tearDown(self):
        # Clean test records
        database.execute_query("DELETE FROM substitutions WHERE sub_date = %s", (self.test_date,))
        database.execute_query("DELETE FROM leave_records WHERE leave_date = %s", (self.test_date,))
        database.execute_query("DELETE FROM class_substitution_priorities WHERE teacher_id = 'T001' OR sub_date = %s", (self.test_date,))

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
        
        # Test candidate ranking for Monday Period 1 (Class 10-A, Mathematics)
        candidates = substitution.get_substitute_candidates(
            absent_teacher_id="T001",
            sub_date_str=self.test_date,
            period=1,
            class_name="10",
            division="A",
            subject="Mathematics"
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
        candidates = substitution.get_substitute_candidates("T001", self.test_date, 1, "10", "A", "Mathematics")
        self.assertTrue(len(candidates) > 0)
        chosen_sub = candidates[0]["teacher_id"]

        # Confirm substitution
        success, msg = substitution.confirm_substitution(
            sub_date_str=self.test_date,
            period=1,
            class_name="10",
            division="A",
            subject="Mathematics",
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
            subject="Mathematics",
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

    def test_set_and_get_class_substitution_priority(self):
        # Teacher T001 sets priority for Monday Period 1 (Class 10-A) to HIGH
        success, msg = substitution.set_class_substitution_priority(
            teacher_id="T001",
            day="Monday",
            period=1,
            class_name="10",
            division="A",
            priority_level="HIGH",
            instructions="Complete chapter 4 trigonometry exercises",
            sub_date=self.test_date
        )
        self.assertTrue(success, f"Failed to set priority: {msg}")

        # Retrieve priority specifically for that date
        pri = substitution.get_class_substitution_priority(
            teacher_id="T001",
            day="Monday",
            period=1,
            class_name="10",
            division="A",
            sub_date=self.test_date
        )
        self.assertIsNotNone(pri)
        self.assertEqual(pri["priority_level"], "HIGH")
        self.assertEqual(pri["instructions"], "Complete chapter 4 trigonometry exercises")

    def test_affected_periods_includes_priority(self):
        # Set recurring URGENT priority on Monday Period 4
        substitution.set_class_substitution_priority(
            teacher_id="T001",
            day="Monday",
            period=4,
            class_name="9",
            division="A",
            priority_level="URGENT",
            instructions="Pre-board examination invigilation",
            sub_date=None # Recurring
        )

        # Mark leave on test_date (which is Monday)
        leave.mark_teacher_leave("T001", self.test_date, "Casual Leave")
        affected = leave.get_affected_periods("T001", self.test_date)
        self.assertGreater(len(affected), 0)

        # Find period 4 in affected slots
        p4 = next((s for s in affected if s["period"] == 4), None)
        self.assertIsNotNone(p4)
        self.assertEqual(p4["priority_level"], "URGENT")
        self.assertEqual(p4["priority_weight"], 3)
        self.assertEqual(p4["instructions"], "Pre-board examination invigilation")

    def test_auto_assign_respects_priority_ordering(self):
        # Set URGENT priority on Period 4
        substitution.set_class_substitution_priority(
            teacher_id="T001",
            day="Monday",
            period=4,
            class_name="9",
            division="A",
            priority_level="URGENT",
            instructions="Crucial lab exam",
            sub_date=self.test_date
        )

        # Mark leave
        leave.mark_teacher_leave("T001", self.test_date, "Casual Leave")

        # Run 1-Click Auto Assign
        assigned, skipped, unassigned, details = substitution.auto_assign_all_substitutions_for_date(self.test_date)
        self.assertGreater(assigned, 0)

        # Verify Period 4 substitution record contains the priority and instructions in reason_assigned
        subs = substitution.get_substitutions_by_date(self.test_date)
        sub_p4 = next((s for s in subs if s["period"] == 4), None)
        self.assertIsNotNone(sub_p4)
        self.assertIn("URGENT PRIORITY", sub_p4["reason_assigned"])
        self.assertIn("Crucial lab exam", sub_p4["reason_assigned"])

    def test_clear_substitution_priority(self):
        # Set then clear
        substitution.set_class_substitution_priority(
            teacher_id="T001",
            day="Monday",
            period=1,
            class_name="10",
            division="A",
            priority_level="MEDIUM",
            instructions="Normal study",
            sub_date=self.test_date
        )
        # Clear
        clr_success, clr_msg = substitution.clear_class_substitution_priority(
            teacher_id="T001",
            day="Monday",
            period=1,
            sub_date=self.test_date
        )
        self.assertTrue(clr_success)

        # Verify it's gone
        pri = substitution.get_class_substitution_priority(
            teacher_id="T001",
            day="Monday",
            period=1,
            sub_date=self.test_date
        )
        self.assertIsNone(pri)

if __name__ == "__main__":
    unittest.main()
