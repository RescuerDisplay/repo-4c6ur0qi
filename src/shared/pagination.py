"""Shared pagination utilities."""

import logging

logger = logging.getLogger(__name__)


def paginate_results(items: list, page: int = 1, page_size: int = 20) -> dict:
    """Paginate a list of results.

    Applies bounds checking on page and page_size parameters.
    Page size is clamped to a maximum of 100.

    Args:
        items: The full list of items to paginate.
        page: Current page number (1-based, minimum 1).
        page_size: Number of items per page (minimum 1, maximum 100).

    Returns:
        Dictionary containing paginated items and pagination metadata.

    Raises:
        TypeError: If items is not a list.
        TypeError: If page or page_size are not integers.
    """
    if items is None:
        raise TypeError("items must be a list, got None")
    if not isinstance(items, list):
        raise TypeError(f"items must be a list, got {type(items).__name__}")
    if not isinstance(page, int):
        raise TypeError(f"page must be an integer, got {type(page).__name__}")
    if not isinstance(page_size, int):
        raise TypeError(f"page_size must be an integer, got {type(page_size).__name__}")

    if page < 1:
        logger.warning(f"page={page} is out of bounds, defaulting to 1")
        page = 1
    if page_size < 1:
        logger.warning(f"page_size={page_size} is invalid, defaulting to 20")
        page_size = 20
    if page_size > 100:
        logger.warning(f"page_size={page_size} exceeds maximum, clamping to 100")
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
