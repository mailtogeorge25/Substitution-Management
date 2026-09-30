import unittest
import json
import datetime
from web_app import app
import database

class TestTeacherWebPortal(unittest.TestCase):
    def setUp(self):
        app.config["TESTING"] = True
        app.config["WTF_CSRF_ENABLED"] = False
        self.client = app.test_client()
        self.test_teacher_id = "T001"
        self.test_username = "anu"
        self.test_password = "password123"

        # Check teacher credentials in DB
        t = database.fetch_one("SELECT * FROM teachers WHERE teacher_id = %s", (self.test_teacher_id,))
        if t:
            self.test_username = t["username"]
            self.test_password = t["password"]

    def test_login_page_renders(self):
        response = self.client.get("/login")
        self.assertEqual(response.status_code, 200)
        self.assertIn(b"Teacher Portal", response.data)
        self.assertIn(b"Good Shepherd", response.data)

    def test_login_failure_invalid_credentials(self):
        response = self.client.post("/login", data={
            "username": "non_existent_user_999",
            "password": "wrong_password"
        }, follow_redirects=True)
        self.assertEqual(response.status_code, 200)
        self.assertIn(b"Invalid Teacher ID/Username or Password", response.data)

    def test_login_success_and_dashboard_redirect(self):
        response = self.client.post("/login", data={
            "username": self.test_username,
            "password": self.test_password
        }, follow_redirects=False)
        self.assertEqual(response.status_code, 302)
        self.assertIn("/dashboard", response.headers["Location"])

    def test_admin_login_and_admin_dashboard_redirect(self):
        client = app.test_client()
        response = client.post("/login", data={
            "username": "admin",
            "password": "admin123",
            "role": "ADMIN"
        }, follow_redirects=False)
        self.assertEqual(response.status_code, 302)
        self.assertIn("/admin", response.headers["Location"])
        
        # Test admin dashboard renders 200
        dash_res = client.get("/admin_dashboard")
        self.assertEqual(dash_res.status_code, 200)

    def test_principal_login_redirect(self):
        client = app.test_client()
        response = client.post("/login", data={
            "username": "hod",
            "password": "hod123",
            "role": "HOD"
        }, follow_redirects=False)
        self.assertEqual(response.status_code, 302)
        self.assertIn("/admin", response.headers["Location"])

    def test_unauthenticated_dashboard_redirects_to_login(self):
        response = self.client.get("/dashboard")
        self.assertEqual(response.status_code, 302)
        self.assertIn("/login", response.headers["Location"])

    def test_authenticated_dashboard_renders_schedule(self):
        t = database.fetch_one("SELECT * FROM teachers WHERE teacher_id = %s", (self.test_teacher_id,))
        tname = t["name"].encode("utf-8") if t else b"Teacher"
        tsubj = t["subject"].encode("utf-8") if t else b"General"

        with self.client.session_transaction() as sess:
            sess["teacher_id"] = self.test_teacher_id
            sess["teacher_name"] = t["name"] if t else "Teacher"
            sess["teacher_subject"] = t["subject"] if t else "General"

        response = self.client.get("/dashboard")
        self.assertEqual(response.status_code, 200)
        self.assertIn(tname, response.data)
        self.assertIn(tsubj, response.data)
        self.assertIn(b"Daily Schedule (Periods 1 - 9)", response.data)
        self.assertIn(b'<span class="period-num">1</span>', response.data)
        self.assertIn(b'<span class="period-num">9</span>', response.data)

    def test_api_set_and_clear_priority_class(self):
        with self.client.session_transaction() as sess:
            sess["teacher_id"] = self.test_teacher_id

        # 1. Set Priority Class
        res = self.client.post("/api/priority-class", json={"class_selection": "10-A"})
        self.assertEqual(res.status_code, 200)
        data = json.loads(res.data)
        self.assertTrue(data["success"])

        # 2. Clear Priority Class
        res_clear = self.client.post("/api/priority-class", json={"class_selection": ""})
        self.assertEqual(res_clear.status_code, 200)
        data_clear = json.loads(res_clear.data)
        self.assertTrue(data_clear["success"])

    def test_apply_leave_is_removed_from_website(self):
        with self.client.session_transaction() as sess:
            sess["teacher_id"] = self.test_teacher_id

        # Verify Apply Leave button and modal are absent from dashboard
        res = self.client.get("/dashboard")
        self.assertEqual(res.status_code, 200)
        self.assertNotIn(b"Apply Leave", res.data)
        self.assertNotIn(b"leaveModal", res.data)

        # Verify /api/apply-leave endpoint is disabled (returns 404)
        post_res = self.client.post("/api/apply-leave", json={"leave_date": "2026-10-01"})
        self.assertEqual(post_res.status_code, 404)

    def test_pwa_manifest(self):
        res = self.client.get("/static/manifest.json")
        self.assertEqual(res.status_code, 200)
        data = res.get_json()
        self.assertEqual(data["display"], "standalone")
        self.assertIn("Teacher Portal", data["name"])
        res.close()

if __name__ == "__main__":
    unittest.main()
