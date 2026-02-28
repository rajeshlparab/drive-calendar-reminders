"""
Parse Excel (xlsx) with columns: Name, Acceptance Rate, Tier, Duration, Deadline,
'Application Link', Comment, Progress, References.
Returns one record per row with name, deadline, and a full summary for the body.
"""
import io
import random
from datetime import date, datetime
from typing import Any

import openpyxl

import config


def _norm_header(h: str) -> str:
    """Strip quotes and whitespace for matching (e.g. 'Application Link' -> Application Link)."""
    if h is None:
        return ""
    s = str(h).strip()
    if s.startswith("'") and s.endswith("'"):
        s = s[1:-1].strip()
    return s


def parse_deadline(value: Any) -> datetime | None:
    """Parse Deadline column into datetime (time set to 09:00 if missing)."""
    if value is None:
        return None
    try:
        if isinstance(value, datetime):
            return value
        if isinstance(value, date):
            return datetime.combine(value, datetime.min.time().replace(hour=9, minute=0))
        s = str(value).strip()
        if not s:
            return None
        # Try ISO or common formats
        for fmt in ("%Y-%m-%d", "%d-%b-%y", "%d/%m/%Y", "%m/%d/%Y"):
            try:
                d = datetime.strptime(s.split()[0] if s.split() else s, fmt)
                return d.replace(hour=9, minute=0, second=0, microsecond=0)
            except ValueError:
                continue
        dt = datetime.fromisoformat(s.replace("Z", "+00:00"))
        return dt.replace(hour=9, minute=0, second=0, microsecond=0) if dt.hour == 0 and dt.minute == 0 else dt
    except Exception:
        return None


def _format_cell(v: Any) -> str:
    if v is None:
        return ""
    s = str(v).strip()
    return s if s else ""


def parse_sheet_from_bytes(data: bytes, sheet_name: str | None = None) -> list[dict]:
    """
    Parse first (or named) sheet. First row = headers.
    Expected columns: Name, Acceptance Rate, Tier, Duration, Deadline, Application Link, Comment, Progress, References.
    Returns list of dicts: name, deadline (datetime), body (summary of all columns).
    Rows without Name or valid Deadline are skipped.
    """
    wb = openpyxl.load_workbook(io.BytesIO(data), read_only=True, data_only=True)
    ws = wb.active if sheet_name is None else wb[sheet_name]
    rows = list(ws.iter_rows(values_only=True))
    if not rows:
        return []

    raw_headers = list(rows[0])
    headers = [_norm_header(h) for h in raw_headers]
    col = config.COLUMNS

    def get_idx(key: str) -> int | None:
        want = col.get(key) or key
        for i, h in enumerate(headers):
            if _norm_header(h) == want or h == want:
                return i
        return None

    def get(row: tuple, key: str) -> Any:
        idx = get_idx(key)
        if idx is None or idx >= len(row):
            return None
        return row[idx]

    out = []
    for row in rows[1:]:
        if len(row) < 2:
            continue
        name_val = get(row, "name")
        name = _format_cell(name_val)
        if not name:
            continue
        deadline = parse_deadline(get(row, "deadline"))
        if deadline is None:
            continue
        # Build body: summary of all columns with icons; deadline bold/conspicuous; add motivational quote
        parts = []
        deadline_display = None
        icons = getattr(config, "COLUMN_ICONS", {})
        for key, label in col.items():
            idx = get_idx(key)
            if idx is not None and idx < len(row):
                val = _format_cell(row[idx])
                if val:
                    icon = icons.get(key, "•")
                    line = f"{icon} {label}: {val}"
                    parts.append((key, line))
                    if key == "deadline":
                        deadline_display = val
        # Format lines: make Deadline line bold and conspicuous
        if deadline_display is None and deadline:
            deadline_display = deadline.strftime("%A, %b %d, %Y")
        line_list = []
        for key, line in parts:
            if key == "deadline" and deadline_display:
                block = (
                    "\n⚠️  ═══════════════════════════════════\n"
                    f"   🗓️   D E A D L I N E :   {deadline_display}   ⚠️\n"
                    "   ═══════════════════════════════════\n"
                )
                line_list.append(block)
            else:
                line_list.append(line)
        body = "\n".join(line_list) if line_list else name
        # Append a random motivational quote
        quotes = getattr(config, "MOTIVATIONAL_QUOTES", [])
        if quotes:
            body = body + "\n\n✨ " + random.choice(quotes)

        out.append({
            "name": name,
            "deadline": deadline,
            "body": body,
        })
    return out
