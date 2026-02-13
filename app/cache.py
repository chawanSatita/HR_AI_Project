import redis
import json
from typing import Any, Optional
from app.config import get_settings

settings = get_settings()


class RedisCache:
    def __init__(self):
        self.client = redis.from_url(
            settings.redis_url,
            decode_responses=True
        )

    def get(self, key: str) -> Optional[Any]:
        """Get value from cache"""
        value = self.client.get(key)
        if value:
            try:
                return json.loads(value)
            except json.JSONDecodeError:
                return value
        return None

    def set(self, key: str, value: Any, ttl: int = None) -> bool:
        """Set value in cache with optional TTL"""
        if ttl is None:
            ttl = settings.cache_ttl

        try:
            serialized = json.dumps(value)
            return self.client.setex(key, ttl, serialized)
        except (TypeError, json.JSONDecodeError):
            return self.client.setex(key, ttl, str(value))

    def delete(self, key: str) -> bool:
        """Delete key from cache"""
        return self.client.delete(key) > 0

    def exists(self, key: str) -> bool:
        """Check if key exists in cache"""
        return self.client.exists(key) > 0

    def get_many(self, keys: list) -> dict:
        """Get multiple values at once"""
        values = self.client.mget(keys)
        result = {}
        for key, value in zip(keys, values):
            if value:
                try:
                    result[key] = json.loads(value)
                except json.JSONDecodeError:
                    result[key] = value
        return result

    def set_many(self, mapping: dict, ttl: int = None) -> bool:
        """Set multiple values at once"""
        if ttl is None:
            ttl = settings.cache_ttl

        pipe = self.client.pipeline()
        for key, value in mapping.items():
            try:
                serialized = json.dumps(value)
                pipe.setex(key, ttl, serialized)
            except (TypeError, json.JSONDecodeError):
                pipe.setex(key, ttl, str(value))
        pipe.execute()
        return True

    def check_idempotency(self, idempotency_key: str) -> Optional[str]:
        """Check if request with this idempotency key was already processed"""
        return self.get(f"idempotency:{idempotency_key}")

    def set_idempotency(self, idempotency_key: str, result_id: str, ttl: int = 86400) -> bool:
        """Store idempotency key with result ID (default 24 hours)"""
        return self.set(f"idempotency:{idempotency_key}", result_id, ttl)

    def acquire_lock(self, lock_key: str, timeout: int = 10) -> bool:
        """Acquire distributed lock"""
        return self.client.set(lock_key, "1", ex=timeout, nx=True)

    def release_lock(self, lock_key: str) -> bool:
        """Release distributed lock"""
        return self.delete(lock_key)

    def increment(self, key: str, amount: int = 1) -> int:
        """Increment counter"""
        return self.client.incrby(key, amount)

    def get_or_set(self, key: str, factory_func, ttl: int = None) -> Any:
        """Get from cache or compute and store"""
        cached = self.get(key)
        if cached is not None:
            return cached

        value = factory_func()
        self.set(key, value, ttl)
        return value


# Singleton instance
_cache = None


def get_cache() -> RedisCache:
    """Get or create cache instance"""
    global _cache
    if _cache is None:
        _cache = RedisCache()
    return _cache
