import redis.asyncio as redis

from app.core.config import REDIS_URL


# Create an asynchronous Redis client.
redis_client = redis.from_url(
    REDIS_URL,
    decode_responses=True
)

async def check_redis_connection() -> bool:
    """Check whether Redis is reachable."""
    try:
        return await redis_client.ping()
    except redis.RedisError:
        return False