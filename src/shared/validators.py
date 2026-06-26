"""Shared validation utilities used across all service modules."""

import re


def validate_email(email: str) -> bool:
    """Validate an email address format.

    Args:
        email: The email address string to validate.

    Returns:
        True if the email format is valid, False otherwise.
    """
    if not email or not isinstance(email, str):
        return False
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return bool(re.match(pattern, email))


def validate_phone(phone: str) -> bool:
    """Validate a phone number format.

    Accepts international formats with optional country code prefix.
    Strips spaces, dashes, and parentheses before validation.

    Args:
        phone: The phone number string to validate.

    Returns:
        True if the phone number format is valid, False otherwise.
    """
    if not phone or not isinstance(phone, str):
        return False
    cleaned = re.sub(r'[\s\-\(\)]', '', phone)
    pattern = r'^\+?[0-9]{10,15}$'
    return bool(re.match(pattern, cleaned))


def validate_price(price) -> bool:
    """Validate that a price value is a positive number.

    Args:
        price: The price value to validate.

    Returns:
        True if the price is a positive number, False otherwise.
    """
    try:
        price = float(price)
        return price > 0
    except (TypeError, ValueError):
        return False
