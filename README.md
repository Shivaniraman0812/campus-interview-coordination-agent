# Campus Interview Coordination Agent

A Python-based application developed to simplify the campus interview coordination process. It helps manage interview scheduling, generate candidate briefings, create calendar invitations, and handle interview rescheduling requests through email.

## About the Project

Coordinating interviews involves several small but important tasks. Interviewers need to check their availability, candidates need suitable time slots, and interviewers need relevant information before each interview. Rescheduling requests can make this process even more time-consuming.

I built this project to bring these tasks together in one application. The goal was to make interview coordination simpler, reduce manual effort, and avoid scheduling conflicts.

## Features

### Interview Scheduling
- Takes the candidate's available time range as input.
- Checks the interviewer's existing calendar events.
- Finds available 45-minute interview slots.
- Prevents overlapping interview bookings.
- Saves confirmed bookings to the calendar data.

### Candidate Briefing
- Generates a structured briefing for the interviewer.
- Organizes the candidate's skills and project details.
- Provides suggested technical questions based on the candidate's profile.

### Email-Based Rescheduling
- Accepts a candidate's rescheduling email.
- Extracts the requested date and available time range.
- Checks the interviewer's calendar for another suitable slot.
- Updates the existing booking instead of creating a duplicate.

### Calendar Invitations
- Generates a structured calendar invitation in JSON format.
- Includes candidate and interviewer information.
- Saves invitations locally.
- Updates the saved invitation when an interview is rescheduled.

## Technologies Used

- Python 3.11
- Streamlit
- JSON for local data storage
- Python datetime and zoneinfo modules

## Project Structure

```text
campus-interview-coordination-agent/
│
├── app.py
├── scheduler.py
├── briefing.py
├── rescheduler.py
├── invite.py
├── email_parser.py
├── requirements.txt
│
├── test_scheduler.py
├── test_briefing.py
├── test_rescheduler.py
└── test_invite.py
```

The application uses a local `data` folder to store calendar information and generated invitations. These files are created and maintained locally rather than included in the public repository.

## How to Run the Project

**1. Clone the repository**

```bash
git clone https://github.com/Shivaniraman0812/campus-interview-coordination-agent.git
```

**2. Open the project directory**

```bash
cd campus-interview-coordination-agent
```

**3. Install the required dependencies**

```bash
pip install -r requirements.txt
```

**4. Prepare the local data files**

Create a `data` folder and configure the calendar information in `data/calendar.json`.

The application also uses `data/invites.json` to store generated invitations.

**5. Start the application**

```bash
python -m streamlit run app.py
```

The application will open in your browser.

## Testing

Separate test files are included for the main modules.

Run the tests using:

```bash
python -m unittest test_scheduler.py
python -m unittest test_briefing.py
python -m unittest test_rescheduler.py
python -m unittest test_invite.py
```

The main scenarios tested include slot availability, scheduling conflicts, booking updates, briefing generation, and calendar invitation generation.

One important failure scenario handled by the application is when an interviewer has no available slot during the candidate's requested time range. In that case, the application reports that no suitable slot is available instead of creating an overlapping booking.

## Current Limitations

- Calendar information is maintained using local JSON files.
- The application does not currently connect to external calendar platforms.
- Calendar invitations are generated and saved as JSON payloads; they are not sent automatically.
- Email availability extraction is handled using Python parsing logic.
- Candidate briefings are generated using a predefined structure.

## Future Improvements

Some improvements I would like to work on include:

- Connecting the application to Google Calendar or Microsoft Outlook.
- Improving email understanding using a language model.
- Adding automated email notifications.
- Extracting candidate information directly from uploaded resumes.
- Improving interviewer allocation and scheduling.

## Author

Shivani Raman G

GitHub: https://github.com/Shivaniraman0812

