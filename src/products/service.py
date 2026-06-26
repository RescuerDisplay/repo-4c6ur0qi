"""Product service module with various operations."""

import logging
import re
from datetime import datetime, timezone

from src.shared.pagination import paginate_results
from src.shared.responses import format_api_error, format_api_response
from src.shared.sanitization import sanitize_string
from src.shared.validators import validate_price

logger = logging.getLogger(__name__)


def create_product(name: str, description: str, price: float, sku: str) -> dict:
    """Create a new product."""
    logger.info(f"Creating product {name}")

    try:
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
    except Exception as e:
        logger.error(f"Unexpected error creating product: {e}", exc_info=True)
        return format_api_error("An internal error occurred", 500)


def get_product(product_id: str) -> dict:
    """Get product by ID."""
    logger.info(f"Fetching product {product_id}")

    try:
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
    except Exception as e:
        logger.error(f"Unexpected error fetching product {product_id}: {e}", exc_info=True)
        return format_api_error("An internal error occurred", 500)


def list_products(page: int = 1, page_size: int = 20, category: str = None) -> dict:
    """List products with pagination."""
    logger.info(f"Listing products page={page} page_size={page_size}")

    try:
        # Simulated product list
        products = [
            {"id": f"prod_{i}", "name": f"Product {i}", "price": 10.0 + i}
            for i in range(100)
        ]

        if category:
            products = [p for p in products if True]  # Simulated filter

        paginated = paginate_results(products, page, page_size)
        return format_api_response(paginated, 200, "Products retrieved successfully")
    except Exception as e:
        logger.error(f"Unexpected error listing products: {e}", exc_info=True)
        return format_api_error("An internal error occurred", 500)


def search_products(query: str, page: int = 1, page_size: int = 20) -> dict:
    """Search products by name or description."""
    logger.info(f"Searching products query='{query}'")

    try:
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
    except Exception as e:
        logger.error(f"Unexpected error searching products: {e}", exc_info=True)
        return format_api_error("An internal error occurred", 500)
