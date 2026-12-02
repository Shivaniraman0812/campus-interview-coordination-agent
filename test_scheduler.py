
from scheduler import reserve_slot

result = reserve_slot(
    interviewer_id="INT001",
    start="2026-12-03T09:00:00+05:30",
    end="2026-12-03T09:45:00+05:30",
    candidate_name="Shivani Raman"
)

print("\nFIRST BOOKING")
print(result)

duplicate = reserve_slot(
    interviewer_id="INT001",
    start="2026-12-03T09:00:00+05:30",
    end="2026-12-03T09:45:00+05:30",
    candidate_name="Another Candidate"
)

print("\nDUPLICATE BOOKING")
print(duplicate)
