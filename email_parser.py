
import re
from datetime import datetime, date
from zoneinfo import ZoneInfo

TIMEZONE = ZoneInfo("Asia/Kolkata")

MONTHS = {
    "jan": 1, "january": 1,
    "feb": 2, "february": 2,
    "mar": 3, "march": 3,
    "apr": 4, "april": 4,
    "may": 5,
    "jun": 6, "june": 6,
    "jul": 7, "july": 7,
    "aug": 8, "august": 8,
    "sep": 9, "sept": 9, "september": 9,
    "oct": 10, "october": 10,
    "nov": 11, "november": 11,
    "dec": 12, "december": 12
}

MONTH_PATTERN = "|".join(
    sorted(MONTHS.keys(), key=len, reverse=True)
)

TIME_PATTERN = (
    r"(?:"
    r"(?:0?[1-9]|1[0-2])(?::[0-5]\d)?\s*(?:am|pm)"
    r"|(?:[01]?\d|2[0-3]):[0-5]\d"
    r")"
)


def parse_time(time_text):
    cleaned = time_text.strip().upper()

    for fmt in ("%I:%M %p", "%I %p", "%H:%M", "%H"):
        try:
            return datetime.strptime(cleaned, fmt).time()
        except ValueError:
            continue

    raise ValueError(f"Could not understand time: {time_text}")


def parse_date(email_text, reference_year=None):

    year_default = (
        reference_year
        if reference_year is not None
        else datetime.now(TIMEZONE).year
    )

    # Format: 4th Dec 2026
    day_first = (
        rf"\b(\d{{1,2}})(?:st|nd|rd|th)?\s+"
        rf"({MONTH_PATTERN})\.?"
        rf"(?:,?\s+(\d{{4}}))?\b"
    )

    match = re.search(day_first, email_text, re.IGNORECASE)

    if match:
        day, month_name, found_year = match.groups()

        return date(
            int(found_year or year_default),
            MONTHS[month_name.lower()],
            int(day)
        )

    # Format: December 4th 2026
    month_first = (
        rf"\b({MONTH_PATTERN})\.?\s+"
        rf"(\d{{1,2}})(?:st|nd|rd|th)?"
        rf"(?:,?\s+(\d{{4}}))?\b"
    )

    match = re.search(month_first, email_text, re.IGNORECASE)

    if match:
        month_name, day, found_year = match.groups()

        return date(
            int(found_year or year_default),
            MONTHS[month_name.lower()],
            int(day)
        )

    raise ValueError(
        "Date not recognised. Try 4th Dec 2026 or December 4th 2026."
    )


def extract_new_availability(email_text):

    patterns = [
        rf"\bbetween\s+({TIME_PATTERN})\s+and\s+({TIME_PATTERN})",
        rf"\bfrom\s+({TIME_PATTERN})\s+to\s+({TIME_PATTERN})",
        rf"\bavailable\s+({TIME_PATTERN})\s+to\s+({TIME_PATTERN})"
    ]

    for pattern in patterns:

        match = re.search(
            pattern,
            email_text,
            re.IGNORECASE
        )

        if match:
            return (
                parse_time(match.group(1)),
                parse_time(match.group(2))
            )

    raise ValueError(
        "New availability not found. Please specify a range, "
        "such as between 2 PM and 5 PM."
    )


def parse_reschedule_email(email_text, reference_year=None):

    text = email_text.lower()

    keywords = [
        "reschedule",
        "rescheduling",
        "cannot attend",
        "can't attend",
        "unable to attend",
        "not be able to attend",
        "change my interview",
        "move my interview"
    ]

    if not any(keyword in text for keyword in keywords):

        return {
            "success": False,
            "message": "No rescheduling request detected."
        }

    try:

        requested_date = parse_date(
            email_text,
            reference_year
        )

        start_time, end_time = extract_new_availability(
            email_text
        )

        start_datetime = datetime.combine(
            requested_date,
            start_time,
            tzinfo=TIMEZONE
        )

        end_datetime = datetime.combine(
            requested_date,
            end_time,
            tzinfo=TIMEZONE
        )

        if end_datetime <= start_datetime:
            raise ValueError(
                "Availability end time must be after start time."
            )

        return {
            "success": True,
            "intent": "reschedule_interview",
            "date": requested_date.isoformat(),
            "availability_start": start_datetime.isoformat(),
            "availability_end": end_datetime.isoformat(),
            "message": "Rescheduling request successfully interpreted."
        }

    except (ValueError, TypeError) as error:

        return {
            "success": False,
            "message": str(error)
        }
