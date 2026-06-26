"""Shared retry utilities with exponential backoff."""

import logging
import time

logger = logging.getLogger(__name__)


def retry_operation(func, max_retries: int = 3, delay: float = 1.0):
    """Retry an operation with exponential backoff.

    Executes the given function and retries on failure with
    exponentially increasing delay between attempts.

    Args:
        func: A callable to execute.
        max_retries: Maximum number of attempts (default 3).
        delay: Base delay in seconds between retries (default 1.0).

    Returns:
        The return value of the successful function call.

    Raises:
        The last exception raised if all retries are exhausted.
    """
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
