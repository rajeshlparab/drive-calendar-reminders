"""
CLI: Read Excel from Google Drive and create Google Calendar reminders.

Excel columns: Name, Acceptance Rate, Tier, Duration, Deadline, Application Link, Comment, Progress, References.
For each row: two reminders — (Deadline - 2 days) and (Deadline - 1 day).
Subject: "Reminder for <Name>". Body: summary of all columns. Attendees from reminder_emails.txt.

Usage:
  python3 main.py <drive_file_id>              Create events from that file
  python3 main.py <drive_file_id> --dry-run   Parse only; do not create events
  python3 main.py --file "MySheet.xlsx"       Find file by name and use it
  (Use 'python' instead of 'python3' on Windows if needed.)
"""
import argparse
import sys

import config
from drive_client import download_file, find_file_by_name
from excel_parser import parse_sheet_from_bytes
from calendar_client import create_events_from_rows


def main():
    parser = argparse.ArgumentParser(
        description="Drive Excel → Google Calendar reminders (Deadline - 2 days & - 1 day, attendees from config)"
    )
    parser.add_argument("file_id", nargs="?", help="Google Drive file ID of the Excel file")
    parser.add_argument("--file", "-f", help="Find Drive file by name instead of ID")
    parser.add_argument("--dry-run", action="store_true", help="Parse only; do not create events")
    parser.add_argument("--sheet", "-s", default=None, help="Sheet name (default: first sheet)")
    args = parser.parse_args()

    file_id = args.file_id
    if args.file:
        # If it looks like a Drive file ID (long alphanumeric + - _), use it directly (works for shared files)
        s = args.file.strip()
        if len(s) >= 20 and all(c.isalnum() or c in "-_" for c in s):
            file_id = s
        else:
            file_id = find_file_by_name(args.file)
        if not file_id:
            print(f"File not found: {args.file}", file=sys.stderr)
            print("Tip: Use the file ID as first argument: python3 main.py <file_id> (ID is in the link between /d/ and /view)", file=sys.stderr)
            sys.exit(1)
    if not file_id:
        parser.print_help()
        sys.exit(1)

    try:
        config.get_credentials()
    except ValueError as e:
        print(e, file=sys.stderr)
        sys.exit(1)

    print("Downloading from Drive...")
    try:
        data = download_file(file_id)
    except Exception as e:
        print(f"Drive error: {e}", file=sys.stderr)
        sys.exit(1)

    print("Parsing Excel...")
    rows = parse_sheet_from_bytes(data, sheet_name=args.sheet)
    if not rows:
        print("No valid rows found. Ensure columns include Name and Deadline.")
        sys.exit(1)
    print(f"Found {len(rows)} row(s). Will create 2 reminders per row (Deadline - 2 days, Deadline - 1 day).")

    if args.dry_run:
        for i, r in enumerate(rows):
            print(f"  {i+1}. Reminder for {r['name']} | Deadline: {r['deadline']}")
        print("Dry run — no events created.")
        return

    print("Creating/updating calendar events...")
    created, updated, errors = create_events_from_rows(rows, dry_run=False)
    if errors:
        for msg in errors:
            print(f"  Error: {msg}", file=sys.stderr)
    print(f"Created {created} event(s). Updated {updated} existing.")


if __name__ == "__main__":
    main()
