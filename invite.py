
from datetime import datetime


def generate_calendar_invite(
    candidate_name,
    candidate_email,
    interviewer_name,
    interviewer_email,
    start,
    end,
    timezone="Asia/Kolkata"
):
    """Generate a structured calendar invitation for both attendees."""

    start_time = datetime.fromisoformat(start)
    end_time = datetime.fromisoformat(end)

    if start_time.tzinfo is None or end_time.tzinfo is None:
        raise ValueError("Start and end times must include timezone information.")

    if end_time <= start_time:
        raise ValueError("Interview end time must be after start time.")

    if not candidate_email or not interviewer_email:
        raise ValueError("Both attendee email addresses are required.")

    invite = {
        "summary": f"Technical Interview - {candidate_name}",
        "description": (
            f"Technical interview for {candidate_name} "
            f"with {interviewer_name}."
        ),
        "start": {
            "dateTime": start_time.isoformat(),
            "timeZone": timezone
        },
        "end": {
            "dateTime": end_time.isoformat(),
            "timeZone": timezone
        },
        "attendees": [
            {
                "name": candidate_name,
                "email": candidate_email,
                "role": "candidate"
            },
            {
                "name": interviewer_name,
                "email": interviewer_email,
                "role": "interviewer"
            }
        ],
        "status": "confirmed"
    }

    return invite
