"""Regression tests for structured logging of exception details."""

import json
import logging
from io import StringIO

from app.logging_config import PIIFilter, StructuredFormatter


def test_exception_text_and_message_arguments_are_redacted():
    output = StringIO()
    handler = logging.StreamHandler(output)
    handler.setFormatter(StructuredFormatter())
    handler.addFilter(PIIFilter())
    logger = logging.getLogger(__name__)
    logger.addHandler(handler)

    email = "person@example.com"
    try:
        raise ValueError(email)
    except ValueError:
        logger.exception("Failed processing %(email)s", {"email": email})
    finally:
        logger.removeHandler(handler)

    assert email not in output.getvalue()
    event = json.loads(output.getvalue())
    assert event["message"] == "Failed processing [REDACTED]"
    assert "ValueError: [EMAIL_REDACTED]" in event["exc_info"]
