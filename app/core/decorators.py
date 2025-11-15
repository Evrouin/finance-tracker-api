"""Caching decorators for automatic function result caching.

This module provides decorators for transparent caching of function results
and cache invalidation patterns to improve API performance.
"""

import functools
import hashlib
import json
import logging
from typing import Any, Callable, Optional

from app.core.cache import cache
from app.core.config import settings

logger = logging.getLogger(__name__)


def cached_response(prefix: str, ttl: Optional[int] = None):
    """Decorator for caching function results with user isolation.

    Automatically caches function results based on user ID and parameters.
    Generates cache keys using MD5 hash of function signature.

    Args:
        prefix: Cache key prefix for categorization
        ttl: Time to live in seconds (uses default if None)

    Returns:
        Decorated function with caching behavior

    Example:
        @cached_response("insights", ttl=600)
        def get_monthly_insights(db, user_id, year, month):
            # Function implementation
            pass
    """

    def decorator(func: Callable) -> Callable:
        @functools.wraps(func)
        def wrapper(*args, **kwargs) -> Any:
            user_id = None

            start_idx = 1 if args and hasattr(args[0], "__class__") else 0

            if len(args) > start_idx + 1:  # db, user_id, ...
                user_id = args[start_idx + 1]
            elif "user_id" in kwargs:
                user_id = kwargs["user_id"]
            elif "current_user" in kwargs and hasattr(kwargs["current_user"], "id"):
                user_id = kwargs["current_user"].id

            if not user_id:
                return func(*args, **kwargs)

            cache_data = {
                "function": func.__name__,
                "user_id": user_id,
                "args": args[start_idx + 2 :] if len(args) > start_idx + 2 else [],
                "kwargs": {
                    k: v
                    for k, v in kwargs.items()
                    if k not in ["db", "current_user"]
                    and isinstance(v, (str, int, float, bool))
                },
            }

            cache_str = json.dumps(cache_data, sort_keys=True, default=str)
            cache_hash = hashlib.md5(cache_str.encode()).hexdigest()[:12]
            cache_key = f"{prefix}:{user_id}:{cache_hash}"

            cached_result = cache.get(cache_key)
            if cached_result is not None:
                logger.debug(f"Cache hit for key: {cache_key}")
                return cached_result

            result = func(*args, **kwargs)

            cache_ttl = ttl or settings.CACHE_TTL_INSIGHTS

            if cache.set(cache_key, result, cache_ttl):
                logger.debug(f"Cached result for key: {cache_key}")

            return result

        return wrapper

    return decorator


def invalidate_cache_pattern(pattern: str):
    """Decorator for automatic cache invalidation after function execution.

    Clears cache entries matching the specified pattern after the
    decorated function completes successfully.

    Args:
        pattern: Redis key pattern to clear (supports wildcards)

    Returns:
        Decorated function with cache invalidation behavior

    Example:
        @invalidate_cache_pattern("insights:*")
        def create_transaction(db, transaction_data):
            # Function implementation
            pass
    """

    def decorator(func: Callable) -> Callable:
        @functools.wraps(func)
        def wrapper(*args, **kwargs) -> Any:
            result = func(*args, **kwargs)

            cleared_count = cache.clear_pattern(pattern)
            if cleared_count > 0:
                logger.debug(
                    f"Invalidated {cleared_count} cache entries for pattern: {pattern}"
                )

            return result

        return wrapper

    return decorator
