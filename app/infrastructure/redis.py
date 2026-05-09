"""
Redis connection and caching management.
"""
import json
from typing import Any, Optional, Union
import redis.asyncio as redis
from redis.asyncio import ConnectionPool

from .config import settings
from .logging import get_logger

logger = get_logger()

# Redis connection pool
redis_pool = ConnectionPool.from_url(
    settings.redis_url,
    max_connections=settings.redis_pool_size,
    decode_responses=True,
)

# Redis client
redis_client = redis.Redis(connection_pool=redis_pool)


class TenantCache:
    """Redis cache manager with tenant isolation."""
    
    def __init__(self, tenant_id: str):
        self.tenant_id = tenant_id
        self.prefix = f"tenant:{tenant_id}:"
        self.logger = logger.bind(tenant_id=tenant_id)
    
    def _make_key(self, key: str) -> str:
        """Create tenant-scoped cache key."""
        return f"{self.prefix}{key}"
    
    async def get(self, key: str) -> Optional[Any]:
        """Get value from cache."""
        try:
            cache_key = self._make_key(key)
            value = await redis_client.get(cache_key)
            if value:
                return json.loads(value)
            return None
        except Exception as e:
            self.logger.error("Cache get error", key=key, error=str(e))
            return None
    
    async def set(
        self, 
        key: str, 
        value: Any, 
        expire_seconds: Optional[int] = None
    ) -> bool:
        """Set value in cache."""
        try:
            cache_key = self._make_key(key)
            serialized_value = json.dumps(value, default=str)
            result = await redis_client.set(
                cache_key, 
                serialized_value, 
                ex=expire_seconds
            )
            return bool(result)
        except Exception as e:
            self.logger.error("Cache set error", key=key, error=str(e))
            return False
    
    async def delete(self, key: str) -> bool:
        """Delete value from cache."""
        try:
            cache_key = self._make_key(key)
            result = await redis_client.delete(cache_key)
            return bool(result)
        except Exception as e:
            self.logger.error("Cache delete error", key=key, error=str(e))
            return False
    
    async def exists(self, key: str) -> bool:
        """Check if key exists in cache."""
        try:
            cache_key = self._make_key(key)
            result = await redis_client.exists(cache_key)
            return bool(result)
        except Exception as e:
            self.logger.error("Cache exists error", key=key, error=str(e))
            return False
    
    async def increment(self, key: str, amount: int = 1) -> Optional[int]:
        """Increment counter in cache."""
        try:
            cache_key = self._make_key(key)
            result = await redis_client.incrby(cache_key, amount)
            return result
        except Exception as e:
            self.logger.error("Cache increment error", key=key, error=str(e))
            return None
    
    async def get_ttl(self, key: str) -> Optional[int]:
        """Get time-to-live for key."""
        try:
            cache_key = self._make_key(key)
            ttl = await redis_client.ttl(cache_key)
            return ttl if ttl >= 0 else None
        except Exception as e:
            self.logger.error("Cache TTL error", key=key, error=str(e))
            return None


class EventStream:
    """Redis-based event streaming for real-time updates."""
    
    def __init__(self, tenant_id: str):
        self.tenant_id = tenant_id
        self.stream_key = f"events:tenant:{tenant_id}"
        self.logger = logger.bind(tenant_id=tenant_id)
    
    async def publish(self, event_type: str, data: dict) -> bool:
        """Publish event to stream."""
        try:
            event_data = {
                "event_type": event_type,
                "tenant_id": self.tenant_id,
                "data": data,
                "timestamp": str(redis_client.time())
            }
            result = await redis_client.xadd(
                self.stream_key,
                event_data,
                maxlen=10000  # Keep last 10k events
            )
            return bool(result)
        except Exception as e:
            self.logger.error("Event publish error", event_type=event_type, error=str(e))
            return False
    
    async def consume(
        self, 
        last_id: str = "$", 
        count: int = 100
    ) -> list:
        """Consume events from stream."""
        try:
            events = await redis_client.xread(
                {self.stream_key: last_id},
                count=count,
                block=1000
            )
            return events
        except Exception as e:
            self.logger.error("Event consume error", error=str(e))
            return []


async def init_redis() -> None:
    """Initialize Redis connection."""
    try:
        await redis_client.ping()
        logger.info("Redis connection established")
    except Exception as e:
        logger.error("Failed to connect to Redis", error=str(e))
        raise


def get_redis_client() -> redis.Redis:
    """Get Redis client instance."""
    return redis_client


async def close_redis() -> None:
    """Close Redis connections."""
    try:
        await redis_client.close()
        await redis_pool.disconnect()
        logger.info("Redis connections closed")
    except Exception as e:
        logger.error("Error closing Redis connections", error=str(e))
