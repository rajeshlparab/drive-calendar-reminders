"""
Google OAuth 2.0 for Drive and Calendar.
Stores token in token.json for reuse.
"""
import sys
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from google.auth.transport.requests import Request

import config

SCOPES = [
    "https://www.googleapis.com/auth/drive.readonly",
    "https://www.googleapis.com/auth/calendar.events",
]


def get_creds():
    """Load or refresh credentials; run browser flow if needed."""
    creds = None
    if config.TOKEN_PATH.exists():
        creds = Credentials.from_authorized_user_file(str(config.TOKEN_PATH), SCOPES)

    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            client_config = {
                "installed": {
                    "client_id": config.get_credentials()["client_id"],
                    "client_secret": config.get_credentials()["client_secret"],
                    "auth_uri": "https://accounts.google.com/o/oauth2/auth",
                    "token_uri": "https://oauth2.googleapis.com/token",
                    "redirect_uris": ["http://localhost"],
                }
            }
            flow = InstalledAppFlow.from_client_config(client_config, SCOPES)
            # On WSL/Linux the default "open browser" often fails (gio: Operation not supported).
            # Don't open automatically; user can copy the URL into a browser.
            open_browser = sys.platform == "win32"
            creds = flow.run_local_server(port=0, open_browser=open_browser)
            if not open_browser:
                print("\nIf the browser did not open: copy the URL from above and open it in a browser (e.g. Chrome on Windows).", file=sys.stderr)
        with open(config.TOKEN_PATH, "w") as f:
            f.write(creds.to_json())
    return creds
