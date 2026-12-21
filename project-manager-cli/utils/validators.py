"""Small input-validation helpers shared by the models and the CLI."""

import re
from datetime import date, datetime

DATE_FORMAT = "%Y-%m-%d"
EMAIL_PATTERN = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


def require_text(value, field_name):
    """Return `value` stripped of whitespace, or raise ValueError if it is empty."""
    cleaned = (value or "").strip()
    if not cleaned:
        raise ValueError(f"{field_name} cannot be empty.")
    return cleaned


def validate_email(value):
    """Return a lower-cased email address, or raise ValueError if it looks invalid."""
    email = require_text(value, "Email").lower()
    if not EMAIL_PATTERN.match(email):
        raise ValueError(f"'{email}' is not a valid email address.")
    return email


def parse_date(value):
    """Turn a 'YYYY-MM-DD' string (or a date/datetime) into a `date` object."""
    if isinstance(value, datetime):
        return value.date()
    if isinstance(value, date):
        return value
    try:
        return datetime.strptime(str(value).strip(), DATE_FORMAT).date()
    except ValueError:
        raise ValueError(
            f"Invalid date '{value}'. Use the format YYYY-MM-DD, e.g. 2026-12-31."
        ) from None
