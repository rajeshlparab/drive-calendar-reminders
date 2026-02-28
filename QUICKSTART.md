# Quick start

Get from zero to creating calendar reminders from your Drive Excel in a few minutes.

---

## 1. Google credentials (one-time)

If you haven’t already:

- Create a project in [Google Cloud Console](https://console.cloud.google.com/).
- Enable **Google Drive API** and **Google Calendar API**.
- Create an **OAuth 2.0 Desktop** client and copy **Client ID** and **Client secret**.

**Detailed steps:** see [GOOGLE_SETUP.md](GOOGLE_SETUP.md).

---

## 2. Install and configure

**Linux / WSL / macOS** (use `python3` if `python` is not found):

```bash
cd Reminders
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

**Windows (PowerShell or Command Prompt):**

```bash
cd Reminders
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

**Add your credentials and recipients:**

- **Option A:** Copy `.env.example` to `.env` and set `GOOGLE_CLIENT_ID` and `GOOGLE_CLIENT_SECRET` to your **real** values from Google Cloud Console (not the placeholders).
- **Option B:** Put Google’s client secret JSON file (the one you download from Cloud Console) in the Reminders folder and name it `credentials.json` (or leave as `client_secret_*.json`). The app will use it automatically.
- Copy `reminder_emails.txt.example` to `reminder_emails.txt` and add one email per line.

Save your files.

---

## 3. Excel in Drive

Your Excel file should be in Google Drive with a **first row of headers**:

| Column            | Notes |
|-------------------|--------|
| Name              | Subject will be "Reminder for \<Name\>" |
| Acceptance Rate, Tier, Duration, **Deadline**, Application Link, Comment, Progress, References | All included in body; **Deadline** drives reminder dates |

For each row the app creates **two** reminders: **Deadline - 2 days** and **Deadline - 1 day**. Attendees come from `reminder_emails.txt`, not from the sheet.

---

## 4. Run

**By file name (app will search Drive):**

```bash
python3 main.py --file "YourFileName.xlsx"
```

**By Drive file ID** (from the file’s share link: the long ID between `/d/` and `/view`):

```bash
python3 main.py YOUR_FILE_ID_HERE
```

**Dry run (see what would be created, no calendar changes):**

```bash
python3 main.py --file "YourFileName.xlsx" --dry-run
```

Use `python` instead of `python3` if your system only has that (e.g. some Windows setups). The first time you run, you’ll see an authorization URL. **On WSL/Linux** the app won’t open a browser automatically — copy that URL and open it in a browser (e.g. Chrome on Windows), sign in with Google, allow access, and the app will complete once the redirect loads. After that, the app creates **two** calendar events per row (Deadline - 2 days and Deadline - 1 day), with subject "Reminder for \<Name\>" and body = summary of all columns; attendees are taken from `reminder_emails.txt`.

---

## Troubleshooting

| Issue | What to do |
|-------|------------|
| “Command 'python' not found” | Use `python3` instead of `python` (common on Linux/WSL/macOS). |
| “Set GOOGLE_CLIENT_ID…” or URL shows `your_client_id` | Put your **real** Client ID and Client secret in `.env`, or place Google’s `credentials.json` in the Reminders folder. |
| “File not found” with `--file` | Use the exact file name as in Drive, or use the file ID instead. |
| “No valid rows found” | Ensure the sheet has **Name** and **Deadline** columns; see `config.COLUMNS` in `config.py`. |
| “Reminder emails file not found” | Copy `reminder_emails.txt.example` to `reminder_emails.txt` and add at least one email. |
| Consent screen / OAuth errors | Finish the OAuth consent screen in Cloud Console and use a **Desktop** client. See [GOOGLE_SETUP.md](GOOGLE_SETUP.md). |

More detail: [README.md](README.md).
