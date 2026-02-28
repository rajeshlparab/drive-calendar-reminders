"""
Create Google Calendar reminder events from parsed rows.
Two events per row: Deadline - 2 days and Deadline - 1 day.
Subject: "Reminder for <Name>". Body: summary of all columns. Attendees from reminder_emails.txt.
"""
from datetime import datetime, timedelta
from typing import Any

import auth
import config
from googleapiclient.discovery import build


def get_calendar_service():
    creds = auth.get_creds()
    return build("calendar", "v3", credentials=creds)


def _format_rfc3339(dt: datetime) -> str:
    return dt.strftime("%Y-%m-%dT%H:%M:%S")


def find_existing_event_id(service, summary: str, event_start: datetime) -> str | None:
    """Return event id if an event with this summary and start time already exists, else None."""
    time_min = _format_rfc3339(event_start) + "Z"
    time_max = _format_rfc3339(event_start + timedelta(minutes=1)) + "Z"
    events_result = (
        service.events()
        .list(
            calendarId=config.CALENDAR_ID,
            timeMin=time_min,
            timeMax=time_max,
            singleEvents=True,
            fields="items(id,summary)",
        )
        .execute()
    )
    for item in events_result.get("items", []):
        if item.get("summary") == summary:
            return item["id"]
    return None


def update_event(
    service,
    event_id: str,
    description: str,
    attendee_emails: list[str],
) -> dict:
    """Update an existing event's description, attendees, and email reminder (1 day before)."""
    event = service.events().get(calendarId=config.CALENDAR_ID, eventId=event_id).execute()
    event["description"] = description
    event["attendees"] = [{"email": e} for e in attendee_emails]
    mins = getattr(config, "EMAIL_REMINDER_MINUTES_BEFORE", 1440)
    event["reminders"] = {"useDefault": False, "overrides": [{"method": "email", "minutes": mins}]}
    return service.events().update(
        calendarId=config.CALENDAR_ID,
        eventId=event_id,
        body=event,
    ).execute()


def create_event(
    service,
    summary: str,
    event_start: datetime,
    description: str,
    attendee_emails: list[str],
) -> dict:
    """Create one calendar event (reminder). Event is 1 hour long; attendees get invite."""
    end = event_start + timedelta(hours=1)
    body = {
        "summary": summary,
        "description": description,
        "start": {"dateTime": _format_rfc3339(event_start), "timeZone": "UTC"},
        "end": {"dateTime": _format_rfc3339(end), "timeZone": "UTC"},
        "reminders": {
            "useDefault": False,
            "overrides": [{"method": "email", "minutes": getattr(config, "EMAIL_REMINDER_MINUTES_BEFORE", 1440)}],
        },
    }
    if attendee_emails:
        body["attendees"] = [{"email": e} for e in attendee_emails]
    return service.events().insert(calendarId=config.CALENDAR_ID, body=body).execute()


def create_events_from_rows(rows: list[dict], dry_run: bool = False) -> tuple[int, int, list[str]]:
    """
    For each row: create or update two events — (Deadline - 2 days) and (Deadline - 1 day).
    If an event with the same summary and start time exists, it is updated with new body/attendees (no duplicates).
    Subject: "Reminder for <Name>". Body: row["body"] (with icons). Attendees from config reminder_emails.txt.
    Returns (created_count, updated_count, errors).
    """
    if dry_run:
        return 0, 0, []

    try:
        attendee_emails = config.load_reminder_emails()
    except (FileNotFoundError, ValueError) as e:
        return 0, 0, [str(e)]

    service = get_calendar_service()
    created = 0
    updated = 0
    errors = []
    for i, row in enumerate(rows):
        name = row.get("name", "?")
        deadline = row["deadline"]
        summary = f"Reminder for {name}"
        body = row.get("body", "")
        for days_before in config.REMINDER_DAYS_BEFORE:
            event_start = deadline - timedelta(days=days_before)
            existing_id = find_existing_event_id(service, summary, event_start)
            try:
                if existing_id:
                    update_event(service, existing_id, body, attendee_emails)
                    updated += 1
                else:
                    create_event(service, summary, event_start, body, attendee_emails)
                    created += 1
            except Exception as e:
                errors.append(f"Row {i + 2} ({name}), Deadline - {days_before} day(s): {e}")
    return created, updated, errors
