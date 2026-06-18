"""Generate a sample meetings Excel file with random values."""
import random
from datetime import date, time, timedelta

from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter

OUTPUT_FILE = "meetings.xlsx"

PEOPLE = [
    "Alice Johnson", "Bob Smith", "Charlie Davis", "Diana Patel",
    "Ethan Wright", "Fiona Garcia", "George Liu", "Hannah Kim",
    "Ian Brown", "Julia Martinez", "Kevin Nguyen", "Laura Chen",
    "Michael O'Connor", "Nina Rodriguez", "Oliver Singh", "Priya Sharma",
]

TOPICS = [
    ("Project Kickoff", "Discuss goals, deliverables, and timelines for the new project."),
    ("Sprint Planning", "Plan tasks and story points for the upcoming sprint."),
    ("Design Review", "Review UI/UX mockups and finalize design decisions."),
    ("Code Review", "Walk through recent pull requests and discuss improvements."),
    ("Client Sync", "Update the client on progress and gather feedback."),
    ("Retrospective", "Reflect on what went well and what could be improved."),
    ("Architecture Discussion", "Evaluate system architecture options for scalability."),
    ("Budget Review", "Review quarterly spend and forecast next quarter."),
    ("Hiring Panel", "Conduct technical interview and discuss candidate fit."),
    ("Standup", "Daily status update on tasks, blockers, and next steps."),
    ("Product Demo", "Demonstrate latest features to stakeholders."),
    ("Training Session", "Hands-on training on new internal tools."),
    ("1:1 Check-in", "Discuss career goals, feedback, and ongoing work."),
    ("Bug Triage", "Prioritize open bugs and assign owners."),
    ("Roadmap Planning", "Align on the next six months of product priorities."),
]

LOCATIONS = [
    "Conference Room A", "Conference Room B", "Microsoft Teams",
    "Zoom", "Google Meet", "Cafeteria", "Boardroom",
    "Client Site - HQ", "Office - 4th Floor", "Webex",
]

STATUSES = ["Scheduled", "Completed", "Cancelled", "Rescheduled"]


def random_date(start: date, end: date) -> date:
    delta_days = (end - start).days
    return start + timedelta(days=random.randint(0, delta_days))


def random_meeting_times() -> tuple[time, time, int]:
    start_hour = random.randint(8, 16)
    start_minute = random.choice([0, 15, 30, 45])
    duration_minutes = random.choice([15, 30, 45, 60, 90, 120])
    start_total = start_hour * 60 + start_minute
    end_total = min(start_total + duration_minutes, 19 * 60)
    duration_minutes = end_total - start_total
    return (
        time(start_hour, start_minute),
        time(end_total // 60, end_total % 60),
        duration_minutes,
    )


def build_workbook(num_rows: int = 30) -> Workbook:
    wb = Workbook()
    ws = wb.active
    ws.title = "Meetings"

    headers = [
        "Meeting ID",
        "Meeting Date",
        "Start Time",
        "End Time",
        "Duration (min)",
        "Title",
        "Description",
        "Attendees",
        "Organizer",
        "Location",
        "Status",
    ]
    ws.append(headers)

    header_font = Font(bold=True, color="FFFFFF")
    header_fill = PatternFill("solid", fgColor="305496")
    center = Alignment(horizontal="center", vertical="center")
    wrap = Alignment(wrap_text=True, vertical="top")

    for col_idx, _ in enumerate(headers, start=1):
        cell = ws.cell(row=1, column=col_idx)
        cell.font = header_font
        cell.fill = header_fill
        cell.alignment = center

    start_window = date(2026, 1, 1)
    end_window = date(2026, 12, 31)

    for i in range(1, num_rows + 1):
        meeting_date = random_date(start_window, end_window)
        start, end, duration = random_meeting_times()
        title, description = random.choice(TOPICS)
        attendee_count = random.randint(2, 6)
        attendees = random.sample(PEOPLE, attendee_count)
        organizer = attendees[0]
        location = random.choice(LOCATIONS)
        status = random.choices(STATUSES, weights=[40, 40, 10, 10])[0]

        ws.append([
            f"MTG-{1000 + i}",
            meeting_date,
            start,
            end,
            duration,
            title,
            description,
            ", ".join(attendees),
            organizer,
            location,
            status,
        ])

    # Format columns
    ws.column_dimensions[get_column_letter(1)].width = 12   # ID
    ws.column_dimensions[get_column_letter(2)].width = 14   # Date
    ws.column_dimensions[get_column_letter(3)].width = 12   # Start
    ws.column_dimensions[get_column_letter(4)].width = 12   # End
    ws.column_dimensions[get_column_letter(5)].width = 14   # Duration
    ws.column_dimensions[get_column_letter(6)].width = 24   # Title
    ws.column_dimensions[get_column_letter(7)].width = 50   # Description
    ws.column_dimensions[get_column_letter(8)].width = 45   # Attendees
    ws.column_dimensions[get_column_letter(9)].width = 22   # Organizer
    ws.column_dimensions[get_column_letter(10)].width = 22  # Location
    ws.column_dimensions[get_column_letter(11)].width = 14  # Status

    for row in ws.iter_rows(min_row=2, max_row=ws.max_row):
        row[1].number_format = "yyyy-mm-dd"
        row[2].number_format = "hh:mm"
        row[3].number_format = "hh:mm"
        row[6].alignment = wrap
        row[7].alignment = wrap

    ws.freeze_panes = "A2"
    ws.auto_filter.ref = ws.dimensions
    return wb


def main() -> None:
    random.seed(42)
    wb = build_workbook(num_rows=30)
    wb.save(OUTPUT_FILE)
    print(f"Wrote {OUTPUT_FILE}")


if __name__ == "__main__":
    main()
