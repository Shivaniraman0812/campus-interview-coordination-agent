
import json
from pathlib import Path
from scheduler import find_available_slots, parse_datetime


def reschedule_interview(
    interviewer_id,
    candidate_name,
    new_availability_start,
    new_availability_end,
    calendar_path="data/calendar.json",
    duration_minutes=45
):
    """Reschedule an existing interview to the earliest available slot."""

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

        busy_slots = interviewer["busy_slots"]

        # Find the existing booking and its index
        booking_index = next(
            (
                index for index, event in enumerate(busy_slots)
                if event.get("candidate") == candidate_name
            ),
            None
        )

        if booking_index is None:
            return {
                "success": False,
                "message": "Existing interview booking not found."
            }

        # Preserve a separate copy of the original booking
        original_booking = busy_slots[booking_index].copy()

        # Validate the new availability
        start_time = parse_datetime(new_availability_start)
        end_time = parse_datetime(new_availability_end)

        if start_time.tzinfo is None or end_time.tzinfo is None:
            return {
                "success": False,
                "message": "Availability must include timezone information."
            }

        if end_time <= start_time:
            return {
                "success": False,
                "message": "Availability end time must be after start time."
            }

        # Exclude the old booking while checking conflicts
        other_events = [
            event for index, event in enumerate(busy_slots)
            if index != booking_index
        ]

        available_slots = find_available_slots(
            new_availability_start,
            new_availability_end,
            other_events,
            duration_minutes=duration_minutes
        )

        if not available_slots:
            return {
                "success": False,
                "message": "No alternative interview slots available."
            }

        # Select the earliest available slot
        new_slot = available_slots[0]

        updated_booking = {
            **original_booking,
            "start": new_slot["start"],
            "end": new_slot["end"]
        }

        # Update the calendar
        busy_slots[booking_index] = updated_booking

        with path.open("w", encoding="utf-8") as file:
            json.dump(calendar, file, indent=4)

        return {
            "success": True,
            "message": "Interview successfully rescheduled.",
            "old_booking": original_booking,
            "new_booking": updated_booking
        }

    except (
        ValueError,
        OSError,
        json.JSONDecodeError,
        KeyError,
        TypeError
    ) as error:

        return {
            "success": False,
            "message": f"Rescheduling failed: {error}"
        }
