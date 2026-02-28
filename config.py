"""
Configuration: column mapping, emails file, calendar.
Excel: Name, Acceptance Rate, Tier, Duration, Deadline, Application Link, Comment, Progress, References.
Reminders: two per row — (Deadline - 2 days) and (Deadline - 1 day). Attendees from reminder_emails.txt.
"""
import os
import re
from pathlib import Path

# Load .env if present (optional)
try:
    from dotenv import load_dotenv
    load_dotenv(Path(__file__).resolve().parent / ".env")
except ImportError:
    pass

# Directory for token and config (same folder as this file)
APP_DIR = Path(__file__).resolve().parent
TOKEN_PATH = APP_DIR / "token.json"

# File that lists reminder recipient emails (one per line). Created from .example if missing.
REMINDER_EMAILS_FILE = APP_DIR / "reminder_emails.txt"

# Excel column names (headers). Application Link may appear as 'Application Link' in Excel.
COLUMNS = {
    "name": "Name",
    "acceptance_rate": "Acceptance Rate",
    "tier": "Tier",
    "duration": "Duration",
    "deadline": "Deadline",
    "application_link": "Application Link",  # or 'Application Link'
    "comment": "Comment",
    "progress": "Progress",
    "references": "References",
}

# Icons for reminder body (one per column key)
COLUMN_ICONS = {
    "name": "📌",
    "acceptance_rate": "📊",
    "tier": "⭐",
    "duration": "⏱️",
    "deadline": "🗓️",
    "application_link": "🔗",
    "comment": "💬",
    "progress": "📈",
    "references": "📚",
}

# Calendar ID: "primary" for main calendar, or a specific calendar ID
CALENDAR_ID = os.environ.get("CALENDAR_ID", "primary")

# Reminder offsets: create two events per row — (Deadline - 2 days) and (Deadline - 1 day)
REMINDER_DAYS_BEFORE = [2, 1]

# Email reminder: send calendar email this many minutes before each event (1440 = 1 day)
EMAIL_REMINDER_MINUTES_BEFORE = 1440

# Short motivational quotes added to each reminder (one chosen per event)
MOTIVATIONAL_QUOTES = [
    "The secret of getting ahead is getting started. — Mark Twain",
    "It does not matter how slowly you go as long as you do not stop. — Confucius",
    "Everything you’ve ever wanted is on the other side of fear. — George Addair",
    "Believe you can and you’re halfway there. — Theodore Roosevelt",
    "Your limitation—it’s only your imagination.",
    "Great things never come from comfort zones.",
    "Dream it. Wish it. Do it.",
    "Success doesn’t just find you. You have to go out and get it.",
    "The harder you work for something, the greater you’ll feel when you achieve it.",
    "Dream bigger. Do more.",
    "Don’t stop when you’re tired. Stop when you’re done.",
    "Wake up with determination. Go to bed with satisfaction.",
    "Do something today that your future self will thank you for.",
    "Little things make big days.",
    "It’s going to be hard, but hard does not mean impossible.",
    "Allow yourself to be a beginner. No one starts off being excellent.",
    "You don’t have to be great to start, but you have to start to be great.",
    "The best time for new beginnings is now.",
    "Progress over perfection.",
    "Stay focused and never give up.",
]

EMAIL_RE = re.compile(r"[^@\s]+@[^@\s]+\.[^@\s]+")


def get_credentials():
    """Load client_id and client_secret from .env or from Google's client secret JSON file."""
    import json
    client_id = os.environ.get("GOOGLE_CLIENT_ID", "").strip()
    client_secret = os.environ.get("GOOGLE_CLIENT_SECRET", "").strip()
    # Reject placeholders
    if not client_id or client_id == "your_client_id.apps.googleusercontent.com":
        client_id = None
    if not client_secret or client_secret == "your_client_secret":
        client_secret = None
    if client_id and client_secret:
        return {"client_id": client_id, "client_secret": client_secret}
    # Try Google client secret JSON: env var, then Reminders folder, then parent folder
    json_path = os.environ.get("GOOGLE_CLIENT_SECRET_FILE")
    if not json_path:
        for folder in (APP_DIR, APP_DIR.parent):
            for name in ("credentials.json", "client_secret.json"):
                p = folder / name
                if p.exists():
                    json_path = str(p)
                    break
            if not json_path:
                for p in folder.glob("client_secret_*.json"):
                    json_path = str(p)
                    break
            if json_path:
                break
    if json_path and Path(json_path).exists():
        with open(json_path, encoding="utf-8") as f:
            data = json.load(f)
        # Support both {"installed": {...}} and {"web": {...}}
        inst = data.get("installed") or data.get("web") or data
        cid = (inst.get("client_id") or "").strip()
        cs = (inst.get("client_secret") or "").strip()
        if cid and cs:
            return {"client_id": cid, "client_secret": cs}
    raise ValueError(
        "Set GOOGLE_CLIENT_ID and GOOGLE_CLIENT_SECRET in .env, or place Google's client secret "
        "JSON file (e.g. credentials.json) in the Reminders folder. See .env.example and GOOGLE_SETUP.md."
    )


def load_reminder_emails() -> list[str]:
    """Load recipient emails from reminder_emails.txt (one email per line)."""
    path = REMINDER_EMAILS_FILE
    if not path.exists():
        raise FileNotFoundError(
            f"Reminder emails file not found: {path}. "
            "Copy reminder_emails.txt.example to reminder_emails.txt and add one email per line."
        )
    emails = []
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        if EMAIL_RE.fullmatch(line):
            emails.append(line)
    if not emails:
        raise ValueError(
            f"No valid emails in {path}. Add at least one email per line."
        )
    return emails
