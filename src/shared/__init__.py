"""Shared utilities package.

Provides common functionality used across all service modules:
- validators: Email, phone, and price validation
- responses: Standardized API response formatting
- pagination: List pagination with metadata
- sanitization: String sanitization and XSS prevention
- retry: Operation retry with exponential backoff
"""

from src.shared.pagination import paginate_results
from src.shared.responses import format_api_error, format_api_response
from src.shared.retry import retry_operation
from src.shared.sanitization import sanitize_string
from src.shared.validators import validate_email, validate_phone, validate_price

__all__ = [
    "validate_email",
    "validate_phone",
    "validate_price",
    "format_api_response",
    "format_api_error",
    "paginate_results",
    "sanitize_string",
    "retry_operation",
]
