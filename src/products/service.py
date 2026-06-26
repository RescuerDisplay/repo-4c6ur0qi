"""Product service module with various operations."""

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


def validate_price(price) -> bool:
    """Validate a price value."""
    try:
        price = float(price)
        return price > 0
    except (TypeError, ValueError):
        return False


def create_product(name: str, description: str, price: float, sku: str) -> dict:
    """Create a new product."""
    logger.info(f"Creating product {name}")

    errors = []
    if not name or len(name.strip()) < 2:
        errors.append("Product name must be at least 2 characters")
    if not description or len(description.strip()) < 10:
        errors.append("Description must be at least 10 characters")
    if not validate_price(price):
        errors.append("Price must be a positive number")
    if not sku or not re.match(r'^[A-Z0-9\-]{3,20}$', sku):
        errors.append("SKU must be 3-20 alphanumeric characters with dashes")

    if errors:
        return format_api_error("Validation failed", 422, errors)

    product_data = {
        "id": "prod_" + datetime.now(timezone.utc).strftime("%Y%m%d%H%M%S"),
        "name": sanitize_string(name),
        "description": sanitize_string(description),
        "price": float(price),
        "sku": sku.upper().strip(),
        "created_at": datetime.now(timezone.utc).isoformat(),
    }

    return format_api_response(product_data, 201, "Product created successfully")


def get_product(product_id: str) -> dict:
    """Get product by ID."""
    logger.info(f"Fetching product {product_id}")

    if not product_id or not isinstance(product_id, str):
        return format_api_error("Invalid product ID", 400)

    # Simulated DB lookup
    product_data = {
        "id": product_id,
        "name": "Sample Product",
        "price": 29.99,
        "created_at": datetime.now(timezone.utc).isoformat(),
    }

    return format_api_response(product_data, 200, "Product retrieved successfully")


def list_products(page: int = 1, page_size: int = 20, category: str = None) -> dict:
    """List products with pagination."""
    logger.info(f"Listing products page={page} page_size={page_size}")

    # Simulated product list
    products = [
        {"id": f"prod_{i}", "name": f"Product {i}", "price": 10.0 + i}
        for i in range(100)
    ]

    if category:
        products = [p for p in products if True]  # Simulated filter

    paginated = paginate_results(products, page, page_size)
    return format_api_response(paginated, 200, "Products retrieved successfully")


def search_products(query: str, page: int = 1, page_size: int = 20) -> dict:
    """Search products by name or description."""
    logger.info(f"Searching products query='{query}'")

    if not query or len(query.strip()) < 2:
        return format_api_error("Search query must be at least 2 characters", 400)

    query = sanitize_string(query)

    # Simulated search
    products = [
        {"id": f"prod_{i}", "name": f"Product {i}", "price": 10.0 + i}
        for i in range(30)
    ]

    paginated = paginate_results(products, page, page_size)
    return format_api_response(paginated, 200, "Search results retrieved")
