import io
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import app as webapp
from database import db


class TestDashboardFlow(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        root = Path(self.temp.name)
        self.db_patch = patch.object(db, "DB_PATH", root / "test.db")
        self.db_patch.start()
        db.init_db()
        webapp.app.config.update(TESTING=True, UPLOAD_FOLDER=root / "uploads")
        webapp.app.config["UPLOAD_FOLDER"].mkdir()
        self.client = webapp.app.test_client()

    def tearDown(self):
        self.db_patch.stop()
        self.temp.cleanup()

    def test_upload_stats_history_filter_and_report(self):
        ai = {"status": "success", "message": "", "sections": {
            "Problem": "A failure occurred", "Root Cause": "Possible outage",
            "Suggested Solution": "Check service", "Prevention": "Add monitoring"}}
        with patch.object(webapp, "analyze_with_ai", return_value=ai):
            response = self.client.post("/", data={"logfile": (io.BytesIO(
                b"INFO service started\nWARNING disk high\nERROR database connection failed\nCRITICAL host down\n"), "sample.log")}, content_type="multipart/form-data")
        self.assertEqual(response.status_code, 200)
        page = response.get_data(as_text=True)
        for value in ("Total log entries", "Information", "Warnings", "Errors", "Critical", "Download report", "Possible outage", "severity-bar-chart", "severity-doughnut-chart", "incident-trend-chart", "chart.js@4.4.7"):
            self.assertIn(value, page)
        self.assertIn('"Information": 1', page)
        self.assertIn('"Warning": 1', page)
        self.assertIn('"Error": 1', page)
        self.assertIn('"Critical": 1', page)

        incidents = self.client.get("/?severity=Critical").get_data(as_text=True)
        self.assertIn("Critical", incidents)
        self.assertNotIn("Database connection failure", incidents)

        import re
        report_id = re.search(r"/report/([A-Za-z0-9_-]+)", page).group(1)
        report = self.client.get(f"/report/{report_id}")
        self.assertEqual(report.status_code, 200)
        report_text = report.get_data(as_text=True)
        self.assertIn("Root Cause: Possible outage", report_text)
        self.assertIn("[Information] INFO service started", report_text)

    def test_dashboard_renders_empty_chart_state_without_upload(self):
        response = self.client.get("/")
        self.assertEqual(response.status_code, 200)
        page = response.get_data(as_text=True)
        self.assertIn("severity-bar-chart", page)
        self.assertIn("severity-doughnut-chart", page)
        self.assertIn('"entries": []', page)


if __name__ == "__main__":
    unittest.main()
