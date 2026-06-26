"""Shared string sanitization utilities."""

import logging
import re

logger = logging.getLogger(__name__)


def sanitize_string(value: str) -> str:
    """Sanitize a string by removing HTML tags and escaping dangerous characters.

    Strips leading/trailing whitespace, removes HTML tags, and escapes
    ampersands, double quotes, and single quotes.

    Args:
        value: The string to sanitize.

    Returns:
        The sanitized string, or empty string if input is empty.

    Raises:
        TypeError: If value is not a string or None.
    """
    if value is None:
        return ""
    if not isinstance(value, str):
        raise TypeError(
            f"sanitize_string expects a string, got {type(value).__name__}"
        )
    if not value:
        return ""
    value = value.strip()
    value = re.sub(r'<[^>]*>', '', value)
    value = value.replace('&', '&amp;')
    value = value.replace('<', '&lt;')
    value = value.replace('>', '&gt;')
    value = value.replace('"', '&quot;')
    value = value.replace("'", '&#x27;')
    return value
