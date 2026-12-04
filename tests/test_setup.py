import hashlib
import importlib.util
import os
from pathlib import Path
import sqlite3
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
APP_DIR = ROOT / "mydiary.net"
sys.path.insert(0, str(APP_DIR))


class SetupTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.env = patch.dict(os.environ, {"MYDIARY_DATA_DIR": self.temp.name})
        self.env.start()
        self.addCleanup(self.env.stop)
        self.old_hash = hashlib.sha256((APP_DIR / "diary.db").read_bytes()).hexdigest()
        spec = importlib.util.spec_from_file_location("diary_test_app", APP_DIR / "application.py")
        self.module = importlib.util.module_from_spec(spec)
        modules = patch.dict(sys.modules, {spec.name: self.module})
        modules.start()
        self.addCleanup(modules.stop)
        spec.loader.exec_module(self.module)
        self.module.app.config["TESTING"] = True
        self.client = self.module.app.test_client()
        self.addCleanup(self.module.db._engine.dispose)

    def tearDown(self):
        self.assertEqual(self.old_hash, hashlib.sha256((APP_DIR / "diary.db").read_bytes()).hexdigest())

    def register_and_login(self):
        response = self.client.post("/register", data={
            "username": "demo_user", "password": "test-only-password",
            "passwordagain": "test-only-password",
        })
        self.assertEqual(response.status_code, 200)
        response = self.client.post("/login", data={
            "username": "demo_user", "password": "test-only-password",
        }, follow_redirects=True)
        self.assertEqual(response.status_code, 200)

    def test_empty_database_and_anonymous_routes(self):
        with sqlite3.connect(self.module.DATABASE) as db:
            self.assertEqual(db.execute("SELECT COUNT(*) FROM users").fetchone()[0], 0)
            self.assertEqual(db.execute("SELECT COUNT(*) FROM diaries").fetchone()[0], 0)
        self.assertEqual(self.client.get("/").status_code, 302)
        self.assertEqual(self.client.get("/login").status_code, 200)
        self.assertEqual(self.client.get("/register").status_code, 200)

    def test_account_and_diary_workflow(self):
        self.register_and_login()
        for path in ("/create", "/mydiaries", "/settings", "/search", "/profile?id=1"):
            with self.subTest(path=path):
                self.assertEqual(self.client.get(path).status_code, 200)
        data = {"title": "Demo entry", "body1": "A" * 60,
                "body2": "B" * 60, "body3": "", "body4": "", "body5": ""}
        self.assertEqual(self.client.post("/create", data=data, follow_redirects=True).status_code, 200)
        self.assertEqual(self.client.get("/view?id=1").status_code, 200)
        self.assertEqual(self.client.get("/edit?id=1").status_code, 200)
        data["title"] = "Updated demo"
        self.assertEqual(self.client.post("/edit?id=1", data=data, follow_redirects=True).status_code, 200)
        self.assertIn(b"Updated demo", self.client.get("/view?id=1").data)
        self.assertEqual(self.client.get("/delete?id=1", follow_redirects=True).status_code, 200)
        self.assertEqual(self.client.get("/logout", follow_redirects=True).status_code, 200)

    def test_repeated_startup_preserves_local_data(self):
        self.register_and_login()
        result = subprocess.run(
            [sys.executable, "-m", "flask", "--app", "mydiary.net/application.py", "routes"],
            cwd=ROOT, capture_output=True, text=True, timeout=30,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("/login", result.stdout)
        with sqlite3.connect(self.module.DATABASE) as db:
            self.assertEqual(db.execute("SELECT COUNT(*) FROM users").fetchone()[0], 1)

    def test_invalid_login_and_missing_registration_fields(self):
        self.assertEqual(self.client.post("/register", data={}).status_code, 200)
        self.assertEqual(self.client.post("/login", data={
            "username": "missing", "password": "not-a-real-password",
        }).status_code, 200)
        self.assertEqual(self.client.get("/").status_code, 302)


if __name__ == "__main__":
    unittest.main()
