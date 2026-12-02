
import json
import os
import tempfile
import unittest

from rescheduler import reschedule_interview


class TestInterviewRescheduler(unittest.TestCase):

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
                    "busy_slots": [
                        {
                            "start": "2026-12-03T09:00:00+05:30",
                            "end": "2026-12-03T09:45:00+05:30",
                            "title": "Interview - Test Candidate",
                            "candidate": "Test Candidate"
                        }
                    ]
                }
            ]
        }

        json.dump(calendar_data, self.temp_file, indent=4)
        self.temp_file.close()

    def tearDown(self):
        if os.path.exists(self.calendar_path):
            os.remove(self.calendar_path)

    def test_successful_rescheduling(self):
        result = reschedule_interview(
            candidate_name="Test Candidate",
            interviewer_id="INT001",
            new_availability_start="2026-12-03T11:00:00+05:30",
            new_availability_end="2026-12-03T15:00:00+05:30",
            calendar_path=self.calendar_path
        )

        self.assertTrue(result["success"])
        self.assertNotEqual(
            result["old_booking"]["start"],
            result["new_booking"]["start"]
        )


if __name__ == "__main__":
    unittest.main()
