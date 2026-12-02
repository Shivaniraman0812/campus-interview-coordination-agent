
import unittest
from invite import generate_calendar_invite


class TestCalendarInvite(unittest.TestCase):

    def test_invite_generation(self):
        result = generate_calendar_invite(
            candidate_name="Test Candidate",
            interviewer_name="Rahul Sharma",
            candidate_email="candidate@example.com",
            interviewer_email="rahul@example.com",
            start="2026-12-05T09:00:00+05:30",
            end="2026-12-05T09:45:00+05:30"
        )

        self.assertIsInstance(result, dict)
        self.assertEqual(result["status"], "confirmed")
        self.assertEqual(
            result["attendees"][0]["email"],
            "candidate@example.com"
        )

    def test_invite_contains_interviewer(self):
        result = generate_calendar_invite(
            candidate_name="Test Candidate",
            interviewer_name="Rahul Sharma",
            candidate_email="candidate@example.com",
            interviewer_email="rahul@example.com",
            start="2026-12-05T09:00:00+05:30",
            end="2026-12-05T09:45:00+05:30"
        )

        self.assertEqual(
            result["attendees"][1]["email"],
            "rahul@example.com"
        )


if __name__ == "__main__":
    unittest.main()
