"""Notification service module with various operations."""

import logging
from datetime import datetime, timezone

from src.shared.pagination import paginate_results
from src.shared.responses import format_api_error, format_api_response
from src.shared.sanitization import sanitize_string
from src.shared.validators import validate_email, validate_phone

logger = logging.getLogger(__name__)


def send_email_notification(to_email: str, subject: str, body: str) -> dict:
    """Send an email notification."""
    logger.info("Sending email notification")

    try:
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
    except Exception as e:
        logger.error(f"Unexpected error sending email notification: {e}", exc_info=True)
        return format_api_error("An internal error occurred", 500)


def send_sms_notification(to_phone: str, message: str) -> dict:
    """Send an SMS notification."""
    logger.info("Sending SMS notification")

    try:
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
    except Exception as e:
        logger.error(f"Unexpected error sending SMS notification: {e}", exc_info=True)
        return format_api_error("An internal error occurred", 500)


def list_notifications(page: int = 1, page_size: int = 20, type_filter: str = None) -> dict:
    """List notifications with pagination."""
    logger.info(f"Listing notifications page={page}")

    try:
        # Simulated notification list
        notifications = [
            {"id": f"notif_{i}", "type": "email", "status": "sent"}
            for i in range(40)
        ]

        if type_filter:
            notifications = [n for n in notifications if n["type"] == type_filter]

        paginated = paginate_results(notifications, page, page_size)
        return format_api_response(paginated, 200, "Notifications retrieved")
    except Exception as e:
        logger.error(f"Unexpected error listing notifications: {e}", exc_info=True)
        return format_api_error("An internal error occurred", 500)
