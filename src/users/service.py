"""User service module with various operations."""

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


def get_user(user_id: str) -> dict:
    """Get user by ID."""
    logger.info(f"Fetching user {user_id}")

    if not user_id or not isinstance(user_id, str):
        return format_api_error("Invalid user ID", 400)

    # Simulated DB lookup
    user_data = {
        "id": user_id,
        "name": sanitize_string("John Doe"),
        "email": "john@example.com",
        "created_at": datetime.now(timezone.utc).isoformat(),
    }

    return format_api_response(user_data, 200, "User retrieved successfully")


def create_user(name: str, email: str, phone: str = None) -> dict:
    """Create a new user."""
    logger.info(f"Creating user with email {email}")

    errors = []
    if not name or len(name.strip()) < 2:
        errors.append("Name must be at least 2 characters")
    if not validate_email(email):
        errors.append("Invalid email format")
    if phone and not validate_phone(phone):
        errors.append("Invalid phone number format")

    if errors:
        return format_api_error("Validation failed", 422, errors)

    user_data = {
        "id": "usr_" + datetime.now(timezone.utc).strftime("%Y%m%d%H%M%S"),
        "name": sanitize_string(name),
        "email": email.lower().strip(),
        "phone": phone,
        "created_at": datetime.now(timezone.utc).isoformat(),
    }

    return format_api_response(user_data, 201, "User created successfully")


def list_users(page: int = 1, page_size: int = 20) -> dict:
    """List users with pagination."""
    logger.info(f"Listing users page={page} page_size={page_size}")

    # Simulated user list
    users = [{"id": f"usr_{i}", "name": f"User {i}"} for i in range(50)]

    paginated = paginate_results(users, page, page_size)
    return format_api_response(paginated, 200, "Users retrieved successfully")
