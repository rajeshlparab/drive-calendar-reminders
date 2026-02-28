"""
Download an Excel file from Google Drive by file ID.
"""
from googleapiclient.discovery import build
from googleapiclient.http import MediaIoBaseDownload
import io

import auth


def get_drive_service():
    creds = auth.get_creds()
    return build("drive", "v3", credentials=creds)


# Google Sheets native mime type — must be exported to xlsx, not downloaded directly
GOOGLE_SHEETS_MIME = "application/vnd.google-apps.spreadsheet"
EXPORT_AS_XLSX = "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"


def download_file(file_id: str) -> bytes:
    """Download a file from Drive by ID; returns file bytes. Supports uploaded .xlsx and Google Sheets (exported as xlsx)."""
    service = get_drive_service()
    # Check if it's a native Google Sheet (must use Export) or binary file (use get_media)
    meta = service.files().get(fileId=file_id, fields="mimeType", supportsAllDrives=True).execute()
    mime = meta.get("mimeType") or ""
    if mime == GOOGLE_SHEETS_MIME:
        request = service.files().export_media(fileId=file_id, mimeType=EXPORT_AS_XLSX)
    else:
        request = service.files().get_media(fileId=file_id, supportsAllDrives=True)
    buf = io.BytesIO()
    downloader = MediaIoBaseDownload(buf, request)
    done = False
    while not done:
        _, done = downloader.next_chunk()
    buf.seek(0)
    return buf.read()


def _escape_name(s: str) -> str:
    """Escape single quotes for Drive query."""
    return s.replace("'", "\\'").replace("\\", "\\\\")


def find_file_by_name(name: str) -> str | None:
    """Search for a file by name (My Drive + Shared drives). Exact match first, then name contains."""
    service = get_drive_service()
    escaped = _escape_name(name)
    # Search My Drive and Shared drives
    list_kw = {"fields": "files(id, name)", "pageSize": 10, "supportsAllDrives": True, "includeItemsFromAllDrives": True}
    # 1. Exact name match
    q = f"name = '{escaped}' and trashed = false"
    results = service.files().list(q=q, **list_kw).execute()
    files = results.get("files", [])
    if files:
        return files[0]["id"]
    # 2. Flexible: name contains the given string (matches .xlsx, .xls, or Google Sheets)
    base = name.rsplit(".", 1)[0] if "." in name else name
    q = f"name contains '{_escape_name(base)}' and trashed = false and (mimeType = 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet' or mimeType = 'application/vnd.ms-excel' or mimeType = 'application/vnd.google-apps.spreadsheet')"
    results = service.files().list(q=q, **list_kw).execute()
    files = results.get("files", [])
    return files[0]["id"] if files else None
