
import json
import re
from datetime import date, datetime, time
from pathlib import Path
from zoneinfo import ZoneInfo

import streamlit as st

from scheduler import find_available_slots, reserve_slot
from briefing import generate_briefing, format_briefing
from rescheduler import reschedule_interview
from invite import generate_calendar_invite
from email_parser import parse_reschedule_email


# ==================================================
# 1. CONFIGURATION
# ==================================================

st.set_page_config(
    page_title="Campus Interview Coordination Agent",
    page_icon="📅",
    layout="wide"
)

CALENDAR_PATH = Path("data/calendar.json")
INVITE_PATH = Path("data/invites.json")
TIMEZONE = ZoneInfo("Asia/Kolkata")
INTERVIEW_DURATION = 45

st.title("🎓 Campus Interview Coordination Agent")
st.caption(
    "Interview scheduling, candidate briefing, "
    "calendar invitations and email-based rescheduling."
)


# ==================================================
# 2. SESSION STATE
# ==================================================

DEFAULT_STATE = {
    "available_slots": [],
    "schedule_details": None,
    "generated_briefing": None
}

for key, value in DEFAULT_STATE.items():
    if key not in st.session_state:
        st.session_state[key] = value


# ==================================================
# 3. CALENDAR FUNCTIONS
# ==================================================

def load_calendar():

    if not CALENDAR_PATH.exists():
        raise FileNotFoundError("Calendar file not found.")

    with CALENDAR_PATH.open("r", encoding="utf-8") as file:
        calendar = json.load(file)

    if not isinstance(calendar.get("interviewers"), list):
        raise ValueError("Invalid calendar structure.")

    return calendar


def get_interviewers():
    return load_calendar()["interviewers"]


def get_interviewer(interviewer_id):

    for person in get_interviewers():
        if person["id"] == interviewer_id:
            return person

    return None


def get_interviewer_options():

    return {
        f"{person['name']} ({person['id']})": person["id"]
        for person in get_interviewers()
    }


# ==================================================
# 4. PERSISTENT INVITATION STORAGE
# ==================================================

def load_invitations():

    if not INVITE_PATH.exists():
        INVITE_PATH.parent.mkdir(parents=True, exist_ok=True)

        with INVITE_PATH.open("w", encoding="utf-8") as file:
            json.dump({"invitations": []}, file, indent=4)

    with INVITE_PATH.open("r", encoding="utf-8") as file:
        data = json.load(file)

    if not isinstance(data.get("invitations"), list):
        raise ValueError("Invalid invitation storage structure.")

    return data


def save_invitations(data):

    INVITE_PATH.parent.mkdir(parents=True, exist_ok=True)

    temporary_path = INVITE_PATH.with_suffix(".tmp")

    with temporary_path.open("w", encoding="utf-8") as file:
        json.dump(data, file, indent=4)

    temporary_path.replace(INVITE_PATH)


def find_invitation(candidate_name, interviewer_name):

    data = load_invitations()

    for invitation in data["invitations"]:

        attendees = invitation.get("attendees", [])

        candidate_found = any(
            person.get("name", "").strip().lower()
            == candidate_name.strip().lower()
            and person.get("role") == "candidate"
            for person in attendees
        )

        interviewer_found = any(
            person.get("name", "").strip().lower()
            == interviewer_name.strip().lower()
            and person.get("role") == "interviewer"
            for person in attendees
        )

        if candidate_found and interviewer_found:
            return invitation

    return None


def save_new_invitation(invitation):

    data = load_invitations()

    attendees = invitation.get("attendees", [])

    candidate = next(
        (
            person for person in attendees
            if person.get("role") == "candidate"
        ),
        None
    )

    interviewer = next(
        (
            person for person in attendees
            if person.get("role") == "interviewer"
        ),
        None
    )

    if not candidate or not interviewer:
        raise ValueError("Invitation must contain both attendees.")

    # Avoid duplicate invitations for the same candidate/interviewer.
    existing_index = None

    for index, existing in enumerate(data["invitations"]):

        existing_attendees = existing.get("attendees", [])

        same_candidate = any(
            person.get("name", "").strip().lower()
            == candidate["name"].strip().lower()
            and person.get("role") == "candidate"
            for person in existing_attendees
        )

        same_interviewer = any(
            person.get("name", "").strip().lower()
            == interviewer["name"].strip().lower()
            and person.get("role") == "interviewer"
            for person in existing_attendees
        )

        if same_candidate and same_interviewer:
            existing_index = index
            break

    if existing_index is None:
        data["invitations"].append(invitation)
    else:
        data["invitations"][existing_index] = invitation

    save_invitations(data)


def update_saved_invitation(
    candidate_name,
    interviewer_name,
    new_booking
):

    data = load_invitations()

    for invitation in data["invitations"]:

        attendees = invitation.get("attendees", [])

        candidate_found = any(
            person.get("name", "").strip().lower()
            == candidate_name.strip().lower()
            and person.get("role") == "candidate"
            for person in attendees
        )

        interviewer_found = any(
            person.get("name", "").strip().lower()
            == interviewer_name.strip().lower()
            and person.get("role") == "interviewer"
            for person in attendees
        )

        if candidate_found and interviewer_found:

            invitation["start"] = {
                **invitation.get("start", {}),
                "dateTime": new_booking["start"],
                "timeZone": "Asia/Kolkata"
            }

            invitation["end"] = {
                **invitation.get("end", {}),
                "dateTime": new_booking["end"],
                "timeZone": "Asia/Kolkata"
            }

            invitation["status"] = "confirmed"

            save_invitations(data)

            return True

    return False


# ==================================================
# 5. GENERAL HELPERS
# ==================================================

def combine_date_time(selected_date, selected_time):

    return datetime.combine(
        selected_date,
        selected_time,
        tzinfo=TIMEZONE
    )


def display_slot(slot):

    start = datetime.fromisoformat(slot["start"])
    end = datetime.fromisoformat(slot["end"])

    return (
        f"{start.strftime('%d %b %Y, %I:%M %p')} - "
        f"{end.strftime('%I:%M %p')} IST"
    )


def valid_email(email):

    return bool(
        re.match(r"^[^@\s]+@[^@\s]+\.[^@\s]+$", email)
    )


# ==================================================
# 6. LOAD APPLICATION DATA
# ==================================================

try:

    interviewer_options = get_interviewer_options()

    load_invitations()

    if not interviewer_options:
        st.error("No interviewers found in the calendar.")
        st.stop()

except (
    FileNotFoundError,
    json.JSONDecodeError,
    KeyError,
    ValueError,
    OSError
) as error:

    st.error(f"Application setup error: {error}")
    st.stop()


# ==================================================
# 7. MAIN TABS
# ==================================================

schedule_tab, briefing_tab, reschedule_tab, invite_tab = st.tabs([
    "📅 Schedule Interview",
    "📄 Candidate Briefing",
    "🔄 Reschedule Interview",
    "✉️ Calendar Invite"
])


# ==================================================
# TAB 1: SCHEDULE INTERVIEW
# ==================================================

with schedule_tab:

    st.header("Schedule a Campus Interview")

    st.write(
        "Enter candidate availability and select an interviewer."
    )

    with st.form("schedule_form"):

        candidate_name = st.text_input("Candidate Name")

        candidate_email = st.text_input(
            "Candidate Email",
            placeholder="candidate@example.com"
        )

        selected_interviewer = st.selectbox(
            "Select Interviewer",
            list(interviewer_options.keys())
        )

        interviewer_email = st.text_input(
            "Interviewer Email",
            placeholder="interviewer@example.com"
        )

        col1, col2 = st.columns(2)

        with col1:

            start_date = st.date_input(
                "Availability Start Date",
                value=date.today(),
                key="schedule_start_date"
            )

            start_time = st.time_input(
                "Availability Start Time",
                value=time(9, 0),
                key="schedule_start_time"
            )

        with col2:

            end_date = st.date_input(
                "Availability End Date",
                value=date.today(),
                key="schedule_end_date"
            )

            end_time = st.time_input(
                "Availability End Time",
                value=time(17, 0),
                key="schedule_end_time"
            )

        submitted = st.form_submit_button(
            "Find Available Interview Slots",
            use_container_width=True
        )

    if submitted:

        st.session_state["available_slots"] = []
        st.session_state["schedule_details"] = None

        if not candidate_name.strip():

            st.error("Please enter the candidate name.")

        elif not valid_email(candidate_email):

            st.error("Please enter a valid candidate email.")

        elif not valid_email(interviewer_email):

            st.error("Please enter a valid interviewer email.")

        else:

            start = combine_date_time(start_date, start_time)
            end = combine_date_time(end_date, end_time)

            if end <= start:

                st.error("End time must be after start time.")

            else:

                try:

                    interviewer_id = interviewer_options[
                        selected_interviewer
                    ]

                    interviewer = get_interviewer(interviewer_id)

                    slots = find_available_slots(
                        start.isoformat(),
                        end.isoformat(),
                        interviewer["busy_slots"],
                        duration_minutes=INTERVIEW_DURATION,
                        step_minutes=15
                    )

                    st.session_state["available_slots"] = slots

                    st.session_state["schedule_details"] = {
                        "candidate_name": candidate_name.strip(),
                        "candidate_email": candidate_email.strip(),
                        "interviewer_id": interviewer_id,
                        "interviewer_name": interviewer["name"],
                        "interviewer_email": interviewer_email.strip()
                    }

                    if slots:
                        st.success(f"Found {len(slots)} available slots.")
                    else:
                        st.warning("No available slots found.")

                except Exception as error:
                    st.error(f"Scheduling search failed: {error}")

    slots = st.session_state["available_slots"]
    details = st.session_state["schedule_details"]

    if slots and details:

        st.subheader("Available Interview Slots")

        selected_index = st.selectbox(
            "Choose an interview slot",
            range(len(slots)),
            format_func=lambda index: display_slot(slots[index])
        )

        if st.button("Confirm and Reserve Interview", type="primary"):

            selected_slot = slots[selected_index]

            try:

                result = reserve_slot(
                    interviewer_id=details["interviewer_id"],
                    start=selected_slot["start"],
                    end=selected_slot["end"],
                    candidate_name=details["candidate_name"],
                    calendar_path=str(CALENDAR_PATH)
                )

                if result["success"]:

                    invitation = generate_calendar_invite(
                        candidate_name=details["candidate_name"],
                        candidate_email=details["candidate_email"],
                        interviewer_name=details["interviewer_name"],
                        interviewer_email=details["interviewer_email"],
                        start=selected_slot["start"],
                        end=selected_slot["end"],
                        timezone="Asia/Kolkata"
                    )

                    # Persist the invitation
                    save_new_invitation(invitation)

                    st.session_state["available_slots"] = []
                    st.session_state["schedule_details"] = None

                    st.success(result["message"])

                    st.success(
                        "Calendar invitation saved permanently to data/invites.json."
                    )

                else:

                    st.error(result["message"])
                    st.warning("Search again for the latest available slots.")

            except Exception as error:

                st.error(f"Reservation or invitation saving failed: {error}")


# ==================================================
# TAB 2: CANDIDATE BRIEFING
# ==================================================

with briefing_tab:

    st.header("Generate Interviewer Briefing")

    st.write(
        "Enter candidate resume information to generate "
        "a structured interviewer briefing."
    )

    with st.form("briefing_form"):

        briefing_name = st.text_input("Candidate Name")

        target_role = st.text_input(
            "Target Role",
            placeholder="AI Engineer"
        )

        experience = st.text_area(
            "Experience / Resume Summary"
        )

        skills_input = st.text_input(
            "Technical Skills",
            placeholder="Python, Machine Learning, Generative AI, RAG"
        )

        st.subheader("Project Details")

        project_name = st.text_input("Project Name")

        project_description = st.text_area("Project Description")

        technologies_input = st.text_input("Technologies Used")

        contribution = st.text_area("Candidate's Contribution")

        generate_button = st.form_submit_button(
            "Generate Briefing",
            use_container_width=True
        )

    if generate_button:

        if not briefing_name.strip():

            st.error("Please enter the candidate name.")

        else:

            skills = [
                item.strip()
                for item in skills_input.split(",")
                if item.strip()
            ]

            projects = []

            if project_name.strip():

                projects.append({
                    "name": project_name.strip(),
                    "description": project_description.strip(),
                    "technologies": [
                        item.strip()
                        for item in technologies_input.split(",")
                        if item.strip()
                    ],
                    "contribution": contribution.strip()
                })

            candidate = {
                "name": briefing_name.strip(),
                "role": target_role.strip() or "Not specified",
                "experience": experience.strip() or "Not provided",
                "skills": skills,
                "projects": projects
            }

            try:

                briefing = generate_briefing(candidate)

                st.session_state["generated_briefing"] = (
                    format_briefing(briefing)
                )

            except Exception as error:

                st.error(f"Briefing generation failed: {error}")

    if st.session_state["generated_briefing"]:

        st.subheader("Generated Interviewer Briefing")

        st.text_area(
            "Briefing Document",
            value=st.session_state["generated_briefing"],
            height=400
        )

        st.download_button(
            "Download Briefing",
            data=st.session_state["generated_briefing"],
            file_name="interviewer_briefing.txt",
            mime="text/plain"
        )


# ==================================================
# TAB 3: EMAIL-BASED RESCHEDULING
# ==================================================

with reschedule_tab:

    st.header("Reschedule Using an Email")

    st.write(
        "Paste a candidate's rescheduling email. "
        "The agent extracts availability and checks the calendar."
    )

    with st.form("email_reschedule_form"):

        reschedule_candidate = st.text_input(
            "Candidate Name",
            placeholder="Shivani Raman"
        )

        selected_reschedule_interviewer = st.selectbox(
            "Select Interviewer",
            list(interviewer_options.keys()),
            key="email_reschedule_interviewer"
        )

        email_text = st.text_area(
            "Paste Rescheduling Email",
            height=180,
            placeholder=(
                "Hi, I cannot attend my interview on 4th Dec 2026. "
                "I am available between 2 PM and 5 PM on 4th Dec 2026."
            )
        )

        submit_email = st.form_submit_button(
            "Interpret Email and Reschedule",
            use_container_width=True
        )

    if submit_email:

        if not reschedule_candidate.strip():

            st.error("Please enter the candidate name.")

        elif not email_text.strip():

            st.error("Please paste the email.")

        else:

            try:

                parsed = parse_reschedule_email(
                    email_text,
                    reference_year=datetime.now(TIMEZONE).year
                )

                if not parsed["success"]:

                    st.error(parsed["message"])

                else:

                    st.success("Rescheduling request interpreted.")

                    st.subheader("Extracted Email Information")

                    st.write("**Intent:** Reschedule Interview")
                    st.write(f"**Date:** {parsed['date']}")

                    start_dt = datetime.fromisoformat(
                        parsed["availability_start"]
                    )

                    end_dt = datetime.fromisoformat(
                        parsed["availability_end"]
                    )

                    st.write(
                        f"**New availability:** "
                        f"{start_dt.strftime('%I:%M %p')} – "
                        f"{end_dt.strftime('%I:%M %p')} IST"
                    )

                    interviewer_id = interviewer_options[
                        selected_reschedule_interviewer
                    ]

                    interviewer = get_interviewer(interviewer_id)

                    result = reschedule_interview(
                        interviewer_id=interviewer_id,
                        candidate_name=reschedule_candidate.strip(),
                        new_availability_start=parsed["availability_start"],
                        new_availability_end=parsed["availability_end"],
                        calendar_path=str(CALENDAR_PATH),
                        duration_minutes=INTERVIEW_DURATION
                    )

                    if result["success"]:

                        st.success(result["message"])

                        col1, col2 = st.columns(2)

                        with col1:
                            st.write("**Previous Booking**")
                            st.json(result["old_booking"])

                        with col2:
                            st.write("**New Booking**")
                            st.json(result["new_booking"])

                        # Update the persistent invitation
                        updated = update_saved_invitation(
                            candidate_name=reschedule_candidate.strip(),
                            interviewer_name=interviewer["name"],
                            new_booking=result["new_booking"]
                        )

                        if updated:

                            st.success(
                                "Saved calendar invitation updated successfully."
                            )

                        else:

                            st.warning(
                                "Interview was rescheduled, but no matching "
                                "saved invitation was found. The booking is "
                                "saved; an invitation cannot be reconstructed "
                                "without the original attendee email addresses."
                            )

                    else:

                        st.error(result["message"])

                        st.warning(
                            "The existing booking was not changed."
                        )

            except Exception as error:

                st.error(f"Rescheduling failed: {error}")


# ==================================================
# TAB 4: CALENDAR INVITE
# ==================================================

with invite_tab:

    st.header("Calendar Invitations")

    st.write(
        "View and download invitations saved in the persistent "
        "invitation file."
    )

    try:

        invitation_data = load_invitations()
        invitations = invitation_data["invitations"]

        if invitations:

            invitation_labels = []

            for index, invitation in enumerate(invitations):

                attendees = invitation.get("attendees", [])

                candidate = next(
                    (
                        person.get("name", "Unknown candidate")
                        for person in attendees
                        if person.get("role") == "candidate"
                    ),
                    "Unknown candidate"
                )

                start_value = invitation.get("start", {}).get(
                    "dateTime", ""
                )

                if start_value:
                    start_display = datetime.fromisoformat(
                        start_value
                    ).strftime("%d %b %Y, %I:%M %p")
                else:
                    start_display = "Time unavailable"

                invitation_labels.append(
                    f"{candidate} — {start_display}"
                )

            selected_invite_index = st.selectbox(
                "Select an invitation",
                range(len(invitations)),
                format_func=lambda index: invitation_labels[index]
            )

            selected_invite = invitations[selected_invite_index]

            st.success("Saved invitation found.")

            st.json(selected_invite)

            st.download_button(
                "Download Calendar Invite JSON",
                data=json.dumps(selected_invite, indent=4),
                file_name="calendar_invite.json",
                mime="application/json"
            )

        else:

            st.info(
                "No invitations saved yet. "
                "Reserve an interview to generate one."
            )

    except Exception as error:

        st.error(f"Could not load invitations: {error}")


# ==================================================
# FOOTER
# ==================================================

st.divider()

st.caption(
    "Campus Interview Coordination Agent | "
    "Python 3.11 | Streamlit | Persistent JSON Storage"
)
