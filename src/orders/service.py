"""Order service module with various operations."""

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


def validate_order_items(items: list) -> list:
    """Validate order items."""
    errors = []
    if not items or not isinstance(items, list):
        errors.append("Order must contain at least one item")
        return errors

    for i, item in enumerate(items):
        if not item.get("product_id"):
            errors.append(f"Item {i+1}: product_id is required")
        if not item.get("quantity") or item["quantity"] < 1:
            errors.append(f"Item {i+1}: quantity must be at least 1")
        if not item.get("price") or item["price"] <= 0:
            errors.append(f"Item {i+1}: price must be positive")

    return errors


def calculate_order_total(items: list) -> dict:
    """Calculate order totals."""
    subtotal = sum(item["price"] * item["quantity"] for item in items)
    tax_rate = 0.08
    tax = round(subtotal * tax_rate, 2)
    total = round(subtotal + tax, 2)

    return {
        "subtotal": subtotal,
        "tax": tax,
        "tax_rate": tax_rate,
        "total": total,
    }


def create_order(customer_email: str, items: list, shipping_address: str) -> dict:
    """Create a new order."""
    logger.info(f"Creating order for {customer_email}")

    errors = []
    if not validate_email(customer_email):
        errors.append("Invalid customer email format")
    if not shipping_address or len(shipping_address.strip()) < 10:
        errors.append("Shipping address must be at least 10 characters")

    item_errors = validate_order_items(items)
    errors.extend(item_errors)

    if errors:
        return format_api_error("Validation failed", 422, errors)

    totals = calculate_order_total(items)

    order_data = {
        "id": "ord_" + datetime.now(timezone.utc).strftime("%Y%m%d%H%M%S"),
        "customer_email": customer_email.lower().strip(),
        "items": items,
        "shipping_address": sanitize_string(shipping_address),
        "totals": totals,
        "status": "pending",
        "created_at": datetime.now(timezone.utc).isoformat(),
    }

    return format_api_response(order_data, 201, "Order created successfully")


def get_order(order_id: str) -> dict:
    """Get order by ID."""
    logger.info(f"Fetching order {order_id}")

    if not order_id or not isinstance(order_id, str):
        return format_api_error("Invalid order ID", 400)

    # Simulated DB lookup
    order_data = {
        "id": order_id,
        "customer_email": "john@example.com",
        "status": "pending",
        "created_at": datetime.now(timezone.utc).isoformat(),
    }

    return format_api_response(order_data, 200, "Order retrieved successfully")


def list_orders(page: int = 1, page_size: int = 20, status: str = None) -> dict:
    """List orders with pagination."""
    logger.info(f"Listing orders page={page} page_size={page_size} status={status}")

    # Simulated order list
    orders = [
        {"id": f"ord_{i}", "status": "pending", "total": 100.0 + i}
        for i in range(75)
    ]

    if status:
        orders = [o for o in orders if o["status"] == status]

    paginated = paginate_results(orders, page, page_size)
    return format_api_response(paginated, 200, "Orders retrieved successfully")
