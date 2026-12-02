
from rescheduler import reschedule_interview

result = reschedule_interview(
    interviewer_id="INT001",
    candidate_name="Shivani Raman",
    new_availability_start="2026-12-03T11:00:00+05:30",
    new_availability_end="2026-12-03T13:00:00+05:30"
)

print("\nRESCHEDULING RESULT")
print("-------------------")
print(result)
