# Reminders — Drive Excel → Google Calendar (Python)

Read an Excel file from Google Drive and create **two** Google Calendar reminders per row: **Deadline - 2 days** and **Deadline - 1 day**. Subject: "Reminder for \<Name\>". Body: summary of all columns. Attendees come from `reminder_emails.txt`. **Re-running updates existing reminders** with the latest sheet data (no duplicates).

**→ New here? See [QUICKSTART.md](QUICKSTART.md) to get running in a few steps.**

## Setup

### 1. Google Cloud project

1. Go to [Google Cloud Console](https://console.cloud.google.com/).
2. Create a project (or select one).
3. **APIs & Services → Enable APIs**: enable **Google Drive API** and **Google Calendar API**.
4. **APIs & Services → Credentials → Create credentials → OAuth client ID**:
   - Application type: **Desktop app**.
   - Download JSON or copy **Client ID** and **Client secret**.

### 2. Local environment

```bash
cd Reminders
python3 -m venv .venv          # or python on Windows
source .venv/bin/activate      # Linux/macOS/WSL
# .venv\Scripts\activate       # Windows
pip install -r requirements.txt
```

Copy `.env.example` to `.env` and set:

- `GOOGLE_CLIENT_ID` = your OAuth client ID  
- `GOOGLE_CLIENT_SECRET` = your OAuth client secret  

Copy `reminder_emails.txt.example` to `reminder_emails.txt` and add one email per line (these get all reminder invites).

Optional: `CALENDAR_ID=primary` or a specific calendar ID.

### 3. Excel format

First row = headers. Expected columns (configurable in `config.py`):

| Column            | Purpose        |
|-------------------|----------------|
| Name              | Used in subject: "Reminder for \<Name\>" |
| Acceptance Rate   | Included in body |
| Tier              | Included in body |
| Duration          | Included in body |
| **Deadline**      | **Reminders at (Deadline - 2 days) and (Deadline - 1 day)** |
| Application Link | Included in body |
| Comment           | Included in body |
| Progress          | Included in body |
| References        | Included in body |

## Usage

**By Drive file ID:**

```bash
python3 main.py <drive_file_id>
```

**By file name (search in Drive):**

```bash
python3 main.py --file "MyReminders.xlsx"
```

**Dry run (parse only, no calendar writes):**

```bash
python3 main.py <file_id> --dry-run
```

**Specific sheet:**

```bash
python3 main.py <file_id> --sheet "Sheet2"
```

Use `python` instead of `python3` if that’s what your system provides (e.g. some Windows setups).

On first run you’ll be asked to sign in with Google in the browser; the token is saved in `token.json`.

## Project layout

- `main.py` — CLI entry
- `config.py` — Column names, calendar ID, reminder days (2 and 1), emails file path
- `auth.py` — OAuth and token storage
- `drive_client.py` — Download file from Drive
- `excel_parser.py` — Parse xlsx (Name, Deadline, full row summary)
- `calendar_client.py` — Create two events per row (Deadline - 2, Deadline - 1)
- `reminder_emails.txt` — Recipients (one email per line); copy from `reminder_emails.txt.example`
- `requirements.txt` — Dependencies
- `.env.example` — Template for Google credentials

## Customization

- **Column names**: Edit `config.COLUMNS` in `config.py` to match your Excel headers.
- **Reminder days**: Edit `config.REMINDER_DAYS_BEFORE` (default `[2, 1]`) to change offsets.
- **Calendar**: Set `CALENDAR_ID` in `config.py` or in `.env`.
- **Recipients**: Edit `reminder_emails.txt` (one email per line).
