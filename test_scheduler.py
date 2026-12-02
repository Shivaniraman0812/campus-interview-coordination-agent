
import json
import os
import tempfile
import unittest

from scheduler import reserve_slot


class TestInterviewScheduler(unittest.TestCase):

    def setUp(self):
        self.temp_file = tempfile.NamedTemporaryFile(
            mode="w",
            suffix=".json",
            delete=False,
            encoding="utf-8"
        )

        self.calendar_path = self.temp_file.name

        calendar_data = {
            "timezone": "Asia/Kolkata",
            "interviewers": [
                {
                    "id": "INT001",
                    "name": "Rahul Sharma",
                    "busy_slots": []
                }
            ]
        }

        json.dump(calendar_data, self.temp_file, indent=4)
        self.temp_file.close()

    def tearDown(self):
        if os.path.exists(self.calendar_path):
            os.remove(self.calendar_path)

    def test_successful_booking(self):
        result = reserve_slot(
            interviewer_id="INT001",
            start="2026-12-03T09:00:00+05:30",
            end="2026-12-03T09:45:00+05:30",
            candidate_name="Test Candidate",
            calendar_path=self.calendar_path
        )

        self.assertTrue(result["success"])

    def test_duplicate_booking_rejected(self):
        reserve_slot(
            interviewer_id="INT001",
            start="2026-12-03T09:00:00+05:30",
            end="2026-12-03T09:45:00+05:30",
            candidate_name="Test Candidate",
            calendar_path=self.calendar_path
        )

        result = reserve_slot(
            interviewer_id="INT001",
            start="2026-12-03T09:00:00+05:30",
            end="2026-12-03T09:45:00+05:30",
            candidate_name="Another Candidate",
            calendar_path=self.calendar_path
        )

        self.assertFalse(result["success"])


if __name__ == "__main__":
    unittest.main()
