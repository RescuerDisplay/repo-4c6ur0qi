"""Notification service module with various operations."""

import json
import logging
import re
from datetime import datetime, timezone

logger = logging.getLogger(__name__)


def validate_email(email: str) -> bool:
    """Validate an email address format."""
    if not email or not isinstance(email, str):
        return False
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return bool(re.match(pattern, email))


def validate_phone(phone: str) -> bool:
    """Validate a phone number format."""
    if not phone or not isinstance(phone, str):
        return False
    cleaned = re.sub(r'[\s\-\(\)]', '', phone)
    pattern = r'^\+?[0-9]{10,15}$'
    return bool(re.match(pattern, cleaned))


def format_api_response(data, status_code: int = 200, message: str = "Success"):
    """Format a standard API response."""
    response = {
        "status": "success" if status_code < 400 else "error",
        "status_code": status_code,
        "message": message,
        "data": data,
        "timestamp": datetime.now(timezone.utc).isoformat(),
    }
    return response


def format_api_error(error_message: str, status_code: int = 500, details=None):
    """Format a standard API error response."""
    response = {
        "status": "error",
        "status_code": status_code,
        "message": error_message,
        "data": None,
        "errors": details or [],
        "timestamp": datetime.now(timezone.utc).isoformat(),
    }
    return response


def sanitize_string(value: str) -> str:
    """Sanitize a string by removing dangerous characters."""
    if not value or not isinstance(value, str):
        return ""
    value = value.strip()
    value = re.sub(r'<[^>]*>', '', value)
    value = value.replace('&', '&amp;')
    value = value.replace('"', '&quot;')
    value = value.replace("'", '&#x27;')
    return value


def retry_operation(func, max_retries: int = 3, delay: float = 1.0):
    """Retry an operation with exponential backoff."""
    import time

    last_exception = None
    for attempt in range(max_retries):
        try:
            return func()
        except Exception as e:
            last_exception = e
            logger.warning(
                f"Attempt {attempt + 1}/{max_retries} failed: {e}"
            )
            if attempt < max_retries - 1:
                time.sleep(delay * (2 ** attempt))

    raise last_exception


def paginate_results(items: list, page: int = 1, page_size: int = 20) -> dict:
    """Paginate a list of results."""
    if page < 1:
        page = 1
    if page_size < 1:
        page_size = 20
    if page_size > 100:
        page_size = 100

    total_items = len(items)
    total_pages = (total_items + page_size - 1) // page_size
    start_idx = (page - 1) * page_size
    end_idx = start_idx + page_size

    return {
        "items": items[start_idx:end_idx],
        "pagination": {
            "page": page,
            "page_size": page_size,
            "total_items": total_items,
            "total_pages": total_pages,
            "has_next": page < total_pages,
            "has_previous": page > 1,
        },
    }


def send_email_notification(to_email: str, subject: str, body: str) -> dict:
    """Send an email notification."""
    logger.info(f"Sending email to {to_email}: {subject}")

    errors = []
    if not validate_email(to_email):
        errors.append("Invalid recipient email address")
    if not subject or len(subject.strip()) < 3:
        errors.append("Subject must be at least 3 characters")
    if not body or len(body.strip()) < 10:
        errors.append("Body must be at least 10 characters")

    if errors:
        return format_api_error("Validation failed", 422, errors)

    notification_data = {
        "id": "notif_" + datetime.now(timezone.utc).strftime("%Y%m%d%H%M%S"),
        "type": "email",
        "to": to_email.lower().strip(),
        "subject": sanitize_string(subject),
        "body": sanitize_string(body),
        "status": "sent",
        "sent_at": datetime.now(timezone.utc).isoformat(),
    }

    return format_api_response(notification_data, 201, "Notification sent")


def send_sms_notification(to_phone: str, message: str) -> dict:
    """Send an SMS notification."""
    logger.info(f"Sending SMS to {to_phone}")

    errors = []
    if not validate_phone(to_phone):
        errors.append("Invalid phone number")
    if not message or len(message.strip()) < 5:
        errors.append("Message must be at least 5 characters")
    if message and len(message) > 160:
        errors.append("SMS message must not exceed 160 characters")

    if errors:
        return format_api_error("Validation failed", 422, errors)

    notification_data = {
        "id": "notif_" + datetime.now(timezone.utc).strftime("%Y%m%d%H%M%S"),
        "type": "sms",
        "to": to_phone,
        "message": sanitize_string(message),
        "status": "sent",
        "sent_at": datetime.now(timezone.utc).isoformat(),
    }

    return format_api_response(notification_data, 201, "SMS sent")


def list_notifications(page: int = 1, page_size: int = 20, type_filter: str = None) -> dict:
    """List notifications with pagination."""
    logger.info(f"Listing notifications page={page}")

    # Simulated notification list
    notifications = [
        {"id": f"notif_{i}", "type": "email", "status": "sent"}
        for i in range(40)
    ]

    if type_filter:
        notifications = [n for n in notifications if n["type"] == type_filter]

    paginated = paginate_results(notifications, page, page_size)
    return format_api_response(paginated, 200, "Notifications retrieved")
