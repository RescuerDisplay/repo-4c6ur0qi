"""User service module with various operations."""

import logging
from datetime import datetime, timezone

from src.shared.pagination import paginate_results
from src.shared.responses import format_api_error, format_api_response
from src.shared.sanitization import sanitize_string
from src.shared.validators import validate_email, validate_phone

logger = logging.getLogger(__name__)


def get_user(user_id: str) -> dict:
    """Get user by ID."""
    logger.info(f"Fetching user {user_id}")

    try:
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
    except Exception as e:
        logger.error(f"Unexpected error fetching user {user_id}: {e}", exc_info=True)
        return format_api_error("An internal error occurred", 500)


def create_user(name: str, email: str, phone: str = None) -> dict:
    """Create a new user."""
    logger.info("Creating new user")

    try:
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
    except Exception as e:
        logger.error(f"Unexpected error creating user: {e}", exc_info=True)
        return format_api_error("An internal error occurred", 500)


def list_users(page: int = 1, page_size: int = 20) -> dict:
    """List users with pagination."""
    logger.info(f"Listing users page={page} page_size={page_size}")

    try:
        # Simulated user list
        users = [{"id": f"usr_{i}", "name": f"User {i}"} for i in range(50)]

        paginated = paginate_results(users, page, page_size)
        return format_api_response(paginated, 200, "Users retrieved successfully")
    except Exception as e:
        logger.error(f"Unexpected error listing users: {e}", exc_info=True)
        return format_api_error("An internal error occurred", 500)
