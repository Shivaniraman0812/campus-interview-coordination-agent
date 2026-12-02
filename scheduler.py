
from datetime import datetime, timedelta
import json
from pathlib import Path


def parse_datetime(value):
    """Convert ISO datetime strings into datetime objects."""
    return datetime.fromisoformat(value)


def has_conflict(start, end, busy_slots):
    """Check whether a proposed interview overlaps an existing event."""

    for event in busy_slots:
        busy_start = parse_datetime(event["start"])
        busy_end = parse_datetime(event["end"])

        if start < busy_end and end > busy_start:
            return True

    return False


def find_available_slots(
    candidate_start,
    candidate_end,
    busy_slots,
    duration_minutes=45,
    step_minutes=15
):
    """Find available interview slots within the candidate's window."""

    start = parse_datetime(candidate_start)
    end = parse_datetime(candidate_end)

    if start.tzinfo is None or end.tzinfo is None:
        raise ValueError("Availability times must include a timezone.")

    if end <= start:
        raise ValueError("End time must be after start time.")

    if duration_minutes <= 0 or step_minutes <= 0:
        raise ValueError("Duration and step must be positive.")

    available_slots = []
    duration = timedelta(minutes=duration_minutes)
    step = timedelta(minutes=step_minutes)

    current = start

    while current + duration <= end:
        interview_end = current + duration

        if not has_conflict(current, interview_end, busy_slots):
            available_slots.append({
                "start": current.isoformat(),
                "end": interview_end.isoformat()
            })

        current += step

    return available_slots


def reserve_slot(
    interviewer_id,
    start,
    end,
    candidate_name,
    calendar_path="data/calendar.json"
):
    """Reserve an interview slot and save it to the calendar."""

    path = Path(calendar_path)

    try:
        with path.open("r", encoding="utf-8") as file:
            calendar = json.load(file)

        interviewer = next(
            (
                person for person in calendar["interviewers"]
                if person["id"] == interviewer_id
            ),
            None
        )

        if interviewer is None:
            return {
                "success": False,
                "message": "Interviewer not found."
            }

        start_time = parse_datetime(start)
        end_time = parse_datetime(end)

        if start_time.tzinfo is None or end_time.tzinfo is None:
            return {
                "success": False,
                "message": "Timezone information is required."
            }

        if end_time <= start_time:
            return {
                "success": False,
                "message": "Invalid interview duration."
            }

        if has_conflict(start_time, end_time, interviewer["busy_slots"]):
            return {
                "success": False,
                "message": "This slot is already booked. Choose another slot."
            }

        booking = {
            "start": start,
            "end": end,
            "title": f"Interview - {candidate_name}",
            "candidate": candidate_name
        }

        interviewer["busy_slots"].append(booking)

        with path.open("w", encoding="utf-8") as file:
            json.dump(calendar, file, indent=4)

        return {
            "success": True,
            "message": "Interview successfully reserved.",
            "booking": booking
        }

    except (ValueError, OSError, json.JSONDecodeError, KeyError) as error:
        return {
            "success": False,
            "message": f"Reservation failed: {error}"
        }
