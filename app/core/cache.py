"""Redis-based caching service for the Finance Tracker API.

This module provides a centralized caching layer using Redis to improve
application performance by storing frequently accessed data.
"""

import json
import logging
from typing import Any, Optional

import redis

from app.core.config import settings

logger = logging.getLogger(__name__)


class CacheService:
    """Redis-based caching service with automatic connection management.

    Provides methods for storing, retrieving, and managing cached data
    with JSON serialization and automatic error handling.

    Attributes:
        _redis_client: Redis client instance
        _connected: Connection status flag
    """

    def __init__(self):
        """Initialize the cache service with connection parameters."""
        self._redis_client = None
        self._connected = False

    @property
    def redis_client(self) -> Optional[redis.Redis]:
        """Get Redis client with lazy connection initialization.

        Returns:
            Redis client instance if connection successful, None otherwise.
        """
        if not self._connected:
            try:
                self._redis_client = redis.Redis(
                    host=settings.REDIS_HOST,
                    port=settings.REDIS_PORT,
                    password=settings.REDIS_PASSWORD,
                    db=settings.REDIS_DB,
                    decode_responses=True,
                    socket_connect_timeout=5,
                    socket_timeout=5,
                )
                self._redis_client.ping()
                self._connected = True
                logger.info("Redis connection established")
            except Exception as e:
                logger.warning(f"Redis connection failed: {e}")
                self._redis_client = None
                self._connected = False

        return self._redis_client

    def get(self, key: str) -> Optional[Any]:
        """Retrieve and deserialize cached data.

        Args:
            key: Cache key to retrieve

        Returns:
            Deserialized cached data or None if not found/error
        """
        if not self.redis_client:
            return None

        try:
            value = self.redis_client.get(key)
            if value:
                return json.loads(str(value))
        except Exception as e:
            logger.warning(f"Cache get error for key {key}: {e}")

        return None

    def set(self, key: str, value: Any, ttl: int = 300) -> bool:
        """Store serialized data in cache with TTL.

        Args:
            key: Cache key to store under
            value: Data to cache (will be JSON serialized)
            ttl: Time to live in seconds (default: 300)

        Returns:
            True if successful, False otherwise
        """
        if not self.redis_client:
            return False

        try:
            serialized_value = json.dumps(value, default=str)
            result = self.redis_client.setex(key, ttl, serialized_value)
            return bool(result)
        except Exception as e:
            logger.warning(f"Cache set error for key {key}: {e}")
            return False

    def delete(self, key: str) -> bool:
        if not self.redis_client:
            return False

        try:
            return bool(self.redis_client.delete(key))
        except Exception as e:
            logger.warning(f"Cache delete error for key {key}: {e}")
            return False

    def clear_pattern(self, pattern: str) -> int:
        """Clear all cache entries matching a pattern.

        Args:
            pattern: Redis key pattern (supports wildcards like 'user:*')

        Returns:
            Number of keys deleted
        """
        if not self.redis_client:
            return 0

        try:
            keys = self.redis_client.keys(pattern)
            if keys:
                result = self.redis_client.delete(*keys)
                return int(result) if result else 0
            return 0
        except Exception as e:
            logger.warning(f"Cache clear pattern error for {pattern}: {e}")
            return 0

    def generate_key(self, prefix: str, user_id: int, **kwargs) -> str:
        """Generate consistent cache key from components.

        Args:
            prefix: Key prefix (e.g., 'insights', 'reports')
            user_id: User identifier for key isolation
            **kwargs: Additional key components

        Returns:
            Formatted cache key string
        """
        key_parts = [prefix, str(user_id)]

        for k, v in sorted(kwargs.items()):
            key_parts.append(f"{k}:{v}")

        return ":".join(key_parts)


cache = CacheService()
