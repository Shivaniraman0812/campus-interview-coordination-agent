
import json
from invite import generate_calendar_invite

invite = generate_calendar_invite(
    candidate_name="Shivani Raman",
    candidate_email="shivani@example.com",
    interviewer_name="Rahul Sharma",
    interviewer_email="rahul@example.com",
    start="2026-12-03T11:00:00+05:30",
    end="2026-12-03T11:45:00+05:30"
)

print("\nCALENDAR INVITATION")
print("-------------------")

print(json.dumps(invite, indent=4))
