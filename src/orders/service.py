"""Order service module with various operations."""

import logging
from datetime import datetime, timezone

from src.shared.pagination import paginate_results
from src.shared.responses import format_api_error, format_api_response
from src.shared.sanitization import sanitize_string
from src.shared.validators import validate_email

logger = logging.getLogger(__name__)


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
