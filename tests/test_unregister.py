import unittest
from unittest.mock import patch

from fastapi.testclient import TestClient

from src.app import activities, app


class UnregisterTests(unittest.TestCase):
    def setUp(self):
        self.activities = {
            "Chess Club": {
                "participants": ["student@example.com", "other@example.com", "student@example.com"]
            }
        }
        self.activities_patch = patch.dict(activities, self.activities, clear=True)
        self.activities_patch.start()
        self.addCleanup(self.activities_patch.stop)
        self.client = TestClient(app)
        self.addCleanup(self.client.close)

    def test_unregister_removes_student_and_preserves_others(self):
        response = self.client.delete(
            "/activities/Chess%20Club/signup", params={"email": "student@example.com"}
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(activities["Chess Club"]["participants"], ["other@example.com"])
        self.assertEqual(self.client.get("/activities").json()["Chess Club"]["participants"], ["other@example.com"])

    def test_unknown_activity_or_student_returns_not_found(self):
        missing_activity = self.client.delete(
            "/activities/Unknown/signup", params={"email": "student@example.com"}
        )
        missing_student = self.client.delete(
            "/activities/Chess%20Club/signup", params={"email": "missing@example.com"}
        )

        self.assertEqual(missing_activity.status_code, 404)
        self.assertEqual(missing_student.status_code, 404)
        self.assertEqual(
            activities["Chess Club"]["participants"],
            ["student@example.com", "other@example.com", "student@example.com"],
        )

    def test_unregister_requires_email(self):
        response = self.client.delete("/activities/Chess%20Club/signup")

        self.assertEqual(response.status_code, 422)
        self.assertEqual(response.json()["detail"][0]["loc"], ["query", "email"])
        self.assertEqual(
            activities["Chess Club"]["participants"],
            ["student@example.com", "other@example.com", "student@example.com"],
        )


if __name__ == "__main__":
    unittest.main()
