"""Clock for the application's UTC timestamp columns."""

from datetime import UTC, datetime


def utc_now_naive() -> datetime:
    """Return UTC without tzinfo for PostgreSQL TIMESTAMP WITHOUT TIME ZONE."""
    return datetime.now(UTC).replace(tzinfo=None)
