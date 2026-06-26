"""Shared API response formatting utilities."""

from datetime import datetime, timezone


def format_api_response(data, status_code: int = 200, message: str = "Success") -> dict:
    """Format a standard API success response.

    Args:
        data: The response payload data.
        status_code: HTTP status code (default 200).
        message: Human-readable response message.

    Returns:
        Formatted response dictionary.
    """
    return {
        "status": "success" if status_code < 400 else "error",
        "status_code": status_code,
        "message": message,
        "data": data,
        "timestamp": datetime.now(timezone.utc).isoformat(),
    }


def format_api_error(error_message: str, status_code: int = 500, details=None) -> dict:
    """Format a standard API error response.

    Args:
        error_message: Human-readable error description.
        status_code: HTTP status code (default 500).
        details: Optional list of specific error details.

    Returns:
        Formatted error response dictionary.
    """
    return {
        "status": "error",
        "status_code": status_code,
        "message": error_message,
        "data": None,
        "errors": details or [],
        "timestamp": datetime.now(timezone.utc).isoformat(),
    }
