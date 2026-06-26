"""Shared string sanitization utilities."""

import re


def sanitize_string(value: str) -> str:
    """Sanitize a string by removing HTML tags and escaping dangerous characters.

    Strips leading/trailing whitespace, removes HTML tags, and escapes
    ampersands, double quotes, and single quotes.

    Args:
        value: The string to sanitize.

    Returns:
        The sanitized string, or empty string if input is invalid.
    """
    if not value or not isinstance(value, str):
        return ""
    value = value.strip()
    value = re.sub(r'<[^>]*>', '', value)
    value = value.replace('&', '&amp;')
    value = value.replace('"', '&quot;')
    value = value.replace("'", '&#x27;')
    return value
