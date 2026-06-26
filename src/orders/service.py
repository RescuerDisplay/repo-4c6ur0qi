"""Order service module with various operations."""

import logging
from datetime import datetime, timezone

from src.shared.pagination import paginate_results
from src.shared.responses import format_api_error, format_api_response
from src.shared.sanitization import sanitize_string
from src.shared.validators import validate_email

logger = logging.getLogger(__name__)


def validate_order_items(items: list) -> list:
    """Validate order items.

    Checks that items is a non-empty list and each item has valid
    product_id, quantity (integer >= 1), and price (positive number).

    Args:
        items: List of order item dictionaries.

    Returns:
        List of validation error strings (empty if valid).
    """
    errors = []
    if not items or not isinstance(items, list):
        errors.append("Order must contain at least one item")
        return errors

    for i, item in enumerate(items):
        if not isinstance(item, dict):
            errors.append(f"Item {i+1}: must be a dictionary")
            continue
        if not item.get("product_id"):
            errors.append(f"Item {i+1}: product_id is required")
        quantity = item.get("quantity")
        if quantity is None:
            errors.append(f"Item {i+1}: quantity is required")
        elif not isinstance(quantity, int) or isinstance(quantity, bool):
            errors.append(f"Item {i+1}: quantity must be an integer")
        elif quantity < 1:
            errors.append(f"Item {i+1}: quantity must be at least 1")
        price = item.get("price")
        if price is None:
            errors.append(f"Item {i+1}: price is required")
        elif not isinstance(price, (int, float)):
            errors.append(f"Item {i+1}: price must be a number")
        elif price <= 0:
            errors.append(f"Item {i+1}: price must be positive")

    return errors


def calculate_order_total(items: list) -> dict:
    """Calculate order totals.

    Args:
        items: List of validated order item dicts with 'price' and 'quantity' keys.

    Returns:
        Dictionary with subtotal, tax, tax_rate, and total.

    Raises:
        ValueError: If any item is missing required keys or has non-numeric values.
    """
    try:
        subtotal = sum(
            float(item["price"]) * int(item["quantity"]) for item in items
        )
    except (KeyError, TypeError, ValueError) as e:
        raise ValueError(
            f"Failed to calculate order total: items contain invalid data ({e})"
        ) from e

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
    logger.info("Creating new order")

    try:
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
    except Exception as e:
        logger.error(f"Unexpected error creating order: {e}", exc_info=True)
        return format_api_error("An internal error occurred", 500)


def get_order(order_id: str) -> dict:
    """Get order by ID."""
    logger.info(f"Fetching order {order_id}")

    try:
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
    except Exception as e:
        logger.error(f"Unexpected error fetching order {order_id}: {e}", exc_info=True)
        return format_api_error("An internal error occurred", 500)


def list_orders(page: int = 1, page_size: int = 20, status: str = None) -> dict:
    """List orders with pagination."""
    logger.info(f"Listing orders page={page} page_size={page_size} status={status}")

    try:
        # Simulated order list
        orders = [
            {"id": f"ord_{i}", "status": "pending", "total": 100.0 + i}
            for i in range(75)
        ]

        if status:
            orders = [o for o in orders if o["status"] == status]

        paginated = paginate_results(orders, page, page_size)
        return format_api_response(paginated, 200, "Orders retrieved successfully")
    except Exception as e:
        logger.error(f"Unexpected error listing orders: {e}", exc_info=True)
        return format_api_error("An internal error occurred", 500)
