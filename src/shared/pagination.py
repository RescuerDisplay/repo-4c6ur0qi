"""Shared pagination utilities."""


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
    """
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
