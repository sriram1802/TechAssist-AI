import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from database import db


class TestIncidentHistory(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.db_path = Path(self.temp.name) / "test.db"
        self.path_patch = patch.object(db, "DB_PATH", self.db_path)
        self.path_patch.start()
        db.init_db()

    def tearDown(self):
        self.path_patch.stop()
        self.temp.cleanup()

    def test_duplicate_incident_is_ignored_and_filters_work(self):
        args = ("ERROR database connection failed", "Error", "Database connection failure", "Unavailable", "Check service")
        db.save_incident(*args)
        db.save_incident(*args)
        db.save_incident("CRITICAL service down", "Critical", "Service unavailable", "Down", "Restart")

        self.assertEqual(len(db.get_incidents()), 2)
        self.assertEqual(len(db.get_incidents(search="database")), 1)
        self.assertEqual(db.get_incidents(severity="Critical")[0]["severity"], "Critical")


if __name__ == "__main__":
    unittest.main()
